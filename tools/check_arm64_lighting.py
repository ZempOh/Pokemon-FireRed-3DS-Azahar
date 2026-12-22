"""Compare packaged ARM64 lighting to a per-channel integer reference."""
import io
import json
import random
import struct
import sys
from pathlib import Path

from elftools.elf.elffile import ELFFile
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.arm64_const import UC_ARM64_REG_TPIDR_EL0
from check_arm64_profiles import load_library


def reference(pixels, depth, width, height, focus, sculpt, outdoor, weather, legacy=False):
    def contact(row, index):
        gap = (depth[index] >> 9) - row
        if 3 <= gap <= 24:
            return min(gap - 2, (26 - gap) // 3)
        return 0

    output = pixels.copy()
    for i, key in enumerate(depth):
        if weather or key in (0, 0xffffffff):
            continue
        y, x = divmod(i, width)
        row = key >> 9
        strength = 0
        for dx, dy, weight in ((-1, 0, 3), (0, -1, 3), (1, 0, 1)):
            if 0 <= x + dx < width and 0 <= y + dy < height:
                strength += weight * contact(row, i + dx + dy * width)
        near = contact(row, i - width - 1) if x and y else 0
        far = contact(row, i - 2 * width - 2) if x >= 2 and y >= 2 else 0
        strength += 2 * far if legacy else near + min(near, far)
        if sculpt:
            strength = (strength + 1) // 2
        haze = 0
        if outdoor and row < 1024:
            haze = min(24 if sculpt else 34, max(focus - row - 12, 0) * (32 if sculpt else 52) // height)
        value = pixels[i] & 0xff000000
        for shift in (0, 8, 16):
            color = (pixels[i] >> shift) & 255
            sky = (0xefdbc4 >> shift) & 255
            lit = color * (256 - strength) // 256
            value |= ((lit * (256 - haze) + sky * haze) // 256) << shift
        output[i] = value
    return output


def run(apk, debug, all_profiles=False, legacy=False):
    if not __debug__:
        raise RuntimeError("Assertions required")
    cpu, symbols, invoke, native = load_library(apk)
    with debug.open("rb") as f:
        original = ELFFile(f)
        packaged = ELFFile(io.BytesIO(native))
        for name in (".note.gnu.build-id", ".text"):
            assert original.get_section_by_name(name).data() == packaged.get_section_by_name(name).data()
        table = original.get_section_by_name(".symtab")
        climates = [s["st_value"] for s in table.get_symbol_by_name("voxelClimate")]
        lights = table.get_symbol_by_name("voxelFieldLighting")
        assert len(lights) == 1
        symbols["field"] = lights[0]["st_value"]
    base = 0x40000000
    cpu.mem_map(base, 0x400000)
    cpu.reg_write(UC_ARM64_REG_TPIDR_EL0, base)
    view, colors, depth = base + 1024, base + 0x100000, base + 0x200000
    written = 0

    def record_write(cpu, access, address, size, value, user_data):
        nonlocal written
        written += size

    cpu.hook_add(UC_HOOK_MEM_WRITE, record_write, begin=colors, end=depth-1)
    rng = random.Random(898)
    cases = total = 0
    sizes = ((1, 1), (1, 32), (32, 1), (17, 11), (160, 144), (384, 216))
    profiles = json.loads(Path(__file__).with_name("scenery-dashboard").joinpath("android.json").read_text("utf8"))["profiles"]
    jobs = [(0xdd88761c, w, h) for w, h in sizes]
    if all_profiles:
        jobs = [(int(crc, 16), 32, 24) for crc, name in profiles]
    for profile, width, height in jobs:
        n = width * height
        pixels = [rng.getrandbits(32) for _ in range(n)]
        keys = [rng.choice((0, 0xffffffff, (rng.randrange(1, 45) << 9) + rng.randrange(512),
                            (1024 << 9), (15 << 9) + rng.randrange(512))) for _ in range(n)]
        raw = struct.pack(f"<{n}I", *keys)
        cpu.mem_write(depth, raw)
        for sculpt in ((0, 1, 0) if all_profiles else (0, 1)):
            invoke("Java_com_pokedaisy_app_MgbaCore_pkSetSculptProfile", profile if sculpt else 0)
            assert invoke("pk_sculpt_enabled") == sculpt, hex(profile)
            for outdoor, weather, focus in ((0, 0, 20), (1, 0, 41), (1, 0, 1030), (1, 1, 41)):
                for climate in climates:
                    cpu.mem_write(climate + 32, struct.pack("<I", weather))
                    cpu.mem_write(climate + 48, struct.pack("<I", outdoor))
                cpu.mem_write(view, struct.pack("<QQQ6i", colors, depth, 0, width, height, 0, focus-1, 0, 0))
                cpu.mem_write(colors-4, b"PRE!" + struct.pack(f"<{n}I", *pixels) + b"END!")
                invoke("field", first=view, limit=50000000)
                expected = reference(pixels, keys, width, height, focus, sculpt, outdoor, weather, legacy)
                assert cpu.mem_read(colors-4, n*4+8) == b"PRE!" + struct.pack(f"<{n}I", *expected) + b"END!", (width, height, sculpt, outdoor, weather, focus)
                assert cpu.mem_read(depth, len(raw)) == raw
                total += n
                cases += 1
        if all_profiles:
            print(f"{profile:08x} synthetic 3D / 4D / 3D passed")
    print(cases, "lighting checks passed across", total, "pixels,", written, "output bytes written")


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]), "--all-profiles" in sys.argv[3:], "--legacy-0900" in sys.argv[3:])
