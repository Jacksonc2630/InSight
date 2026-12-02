from collections import Counter
from math import atan2, degrees, radians, tan
from pathlib import Path
import unittest

from hardware.bench_wedge import mesh, stl


class BenchWedgeTests(unittest.TestCase):
    def test_closed_outward_mesh(self):
        for angle in (0, 12, 30):
            with self.subTest(angle=angle):
                triangles = mesh(angle=angle)
                directed = Counter(
                    (triangle[index], triangle[(index + 1) % 3])
                    for triangle in triangles for index in range(3)
                )
                for (a, b), count in directed.items():
                    self.assertEqual(count, 1)
                    self.assertEqual(directed[(b, a)], 1)
                signed_volume = sum(
                    ax * (by * cz - bz * cy) + ay * (bz * cx - bx * cz) + az * (bx * cy - by * cx)
                    for (ax, ay, az), (bx, by, bz), (cx, cy, cz) in triangles
                ) / 6
                expected = 72 * (68 * 5 + 68 ** 2 * tan(radians(angle)) / 2 + 4 * 4)
                self.assertAlmostEqual(signed_volume, expected)

    def test_default_dimensions_and_tilt(self):
        vertices = {vertex for triangle in mesh() for vertex in triangle}
        self.assertEqual(min(z for _, _, z in vertices), 0)
        self.assertEqual(max(x for x, _, _ in vertices), 72)
        self.assertEqual(max(y for _, y, _ in vertices), 68)
        front = min(z for _, y, z in vertices if y == 4)
        back = max(z for _, y, z in vertices if y == 68)
        self.assertAlmostEqual(degrees(atan2(back - front, 64)), 12)
        self.assertAlmostEqual(max(z for _, y, z in vertices if y == 4) - front, 4)

    def test_invalid_dimensions(self):
        for args in ({"width": 0}, {"depth": 4}, {"angle": -1}, {"angle": 31}, {"angle": float("nan")}):
            with self.subTest(args=args), self.assertRaises(ValueError):
                mesh(**args)

    def test_committed_stl_matches_generator(self):
        artifact = Path(__file__).resolve().parents[1] / "hardware" / "bench-wedge.stl"
        self.assertEqual(artifact.read_text(encoding="ascii"), stl(mesh()))


if __name__ == "__main__":
    unittest.main()
