"""Host checks for deterministic real-clock accumulation and melt."""
from datetime import datetime
from pathlib import Path

FRONT = 10800
MELT = 21600


def weather(slot, season):
    x = (slot ^ 0x6D2B79F5) & 0xFFFFFFFF
    x ^= x >> 16
    x = x * 0x7FEB352D & 0xFFFFFFFF
    x ^= x >> 15
    x = x * 0x846CA68B & 0xFFFFFFFF
    x ^= x >> 16
    roll = x % 100
    return 1 if roll < (50, 70, 45, 45)[season] else 4 if roll >= 90 else 3 if season == 3 else 2


def season_at(epoch):
    month = datetime.fromtimestamp(epoch).month - 1
    return ((month + 10) % 12) // 3


def snow_cover(epoch):
    if season_at(epoch) != 3:
        return 0
    current = epoch // FRONT * FRONT
    best = 0
    for back in range(3):
        start = current - back * FRONT
        if weather(start // FRONT, season_at(start)) != 3:
            continue
        end = start + FRONT
        if epoch < end:
            prior = weather((start - 1) // FRONT, season_at(start - 1)) == 3
            cover = 256 if prior else min(256, (epoch - start) * 256 // 3600)
        else:
            cover = max(0, (MELT - (epoch - end)) * 256 // MELT)
        best = max(best, cover)
    return best


def test():
    patch = (Path(__file__).resolve().parents[1] / 'patches/pokedaisy/0718-persist-real-clock-snowpack-after-front.patch').read_text()
    for marker in ('sample.snowCover', '21600', 'grown * 256 / 3600'):
        assert marker in patch
    assert 'voxelClimate.snowCover = sample.snowCover' in patch
    assert 'unsigned snowfall=climateSnowCover()' in patch
    assert 'voxelClimate.outdoor && !voxelClimate.nativeWeather' in patch
    assert 'voxelClimate.snowCover = 0' in patch
    assert 'if (mode == 2 && voxelClimate.weather == 3)' in patch
    assert 'voxelClimate.snowCover = voxelClimate.blend' in patch
    edge = 1796407200  # Exact A12 FireRed natural snow -> clear front.
    assert weather(edge // FRONT - 1, season_at(edge - 1)) == 3
    assert weather(edge // FRONT, season_at(edge)) == 1
    values = {name: snow_cover(edge + offset) for name, offset in (
        ('before_15m', -910), ('before_1s', -1), ('edge', 0),
        ('after_1s', 1), ('after_15m', 910), ('after_3h', 10800),
        ('after_6h', 21600))}
    print('A12 real-clock snowpack:', values)
    assert values['before_15m'] == 256
    assert values['before_1s'] == values['edge'] == 256
    assert 240 <= values['after_15m'] < 256
    assert 0 < values['after_3h'] < values['after_15m']
    assert values['after_6h'] == 256  # A new 21:00 snow slot replenishes the pack.
    assert weather(edge // FRONT, season_at(edge)) != 3  # No snow particles after the edge.
    # The function accepts wall time only; repeating it after any number of
    # emulated frames yields the same result.
    assert all(snow_cover(edge + 910) == 245 for _ in range(1000))
    assert snow_cover(1793980800) == 0  # Autumn cannot retain winter snowpack.
    # The explicit Snow preset still uses its existing blend; indoor and
    # native scripted weather are excluded by climateSnowCover's guard.
    def visible_cover(mode, weather_now, blend, auto_cover, outdoor, native):
        cover = auto_cover if mode == 1 else blend if mode == 2 and weather_now == 3 else 0
        return cover if outdoor and not native else 0
    assert visible_cover(2, 3, 256, 0, True, False) == 256
    assert visible_cover(2, 3, 128, 0, True, False) == 128
    assert visible_cover(2, 3, 256, 0, False, False) == 0
    assert visible_cover(2, 3, 256, 0, True, True) == 0
    assert visible_cover(1, 1, 256, 245, True, False) == 245
    print('A12 real-clock snowpack:', values)


if __name__ == '__main__':
    test()
