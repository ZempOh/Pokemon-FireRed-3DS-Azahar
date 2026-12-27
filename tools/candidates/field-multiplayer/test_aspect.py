"""Synthetic aspect controls. No device captures required."""
import unittest

from PIL import Image, ImageDraw

from check_aspect import measure


class AspectTests(unittest.TestCase):
    def setUp(self):
        self.expand = Image.new("RGB", (1920, 1080), "navy")
        draw = ImageDraw.Draw(self.expand)
        for x in range(0, 1920, 87):
            draw.rectangle((x, 0, x + 42, 1079), fill="ivory")
        self.original = Image.new("RGB", self.expand.size)
        field = self.expand.crop((150, 0, 1770, 1080))
        self.original.paste(field, (150, 0))
        self.stretch = field.resize(self.expand.size, Image.Resampling.BICUBIC)

    def test_center_and_edges(self):
        ImageDraw.Draw(self.expand).rectangle((900, 420, 955, 490), fill="green")
        data = measure(self.original, self.stretch, self.expand)
        self.assertEqual(data["stretch"]["meanAbsoluteError"], 0)
        self.assertLess(data["expand"]["meanAbsoluteError"], 1)

    def test_wrong_or_uninformative_captures(self):
        plain = Image.new("RGB", self.expand.size, "silver")
        bars = Image.new("RGB", self.expand.size)
        bars.paste(plain.crop((150, 0, 1770, 1080)), (150, 0))
        for args in [(self.original, self.expand, self.stretch),
                     (self.original, self.stretch, self.original),
                     (self.expand, self.stretch, self.expand),
                     (self.original, self.stretch, self.stretch),
                     (bars, plain, plain),
                     (self.original, self.stretch, self.expand.resize((960, 540)))]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                measure(*args)

    def test_reject_clamped_edge_on_either_side(self):
        for x in (0, 1770):
            edge = Image.new("RGB", (150, 1080), "silver")
            ImageDraw.Draw(edge).rectangle((0, 400, 149, 700), fill="navy")
            for index in (1, 2):
                frames = [self.original, self.stretch.copy(), self.expand.copy()]
                frames[index].paste(edge, (x, 0))
                with self.subTest(x=x, index=index), self.assertRaisesRegex(ValueError, "edge"):
                    measure(*frames)
