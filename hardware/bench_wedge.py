"""Generate a flat-bottom webcam wedge in millimeters as an ASCII STL."""
import argparse
from math import isfinite, radians, tan
from pathlib import Path


def mesh(width=72, depth=68, angle=12, front_height=5, lip_depth=4, lip_height=4):
    """The camera points toward y=0, where the raised lip stops its base."""
    values = (width, depth, angle, front_height, lip_depth, lip_height)
    if not all(isfinite(value) for value in values):
        raise ValueError("dimensions and angle must be finite")
    if min(width, depth, front_height, lip_height) <= 0 or not 0 < lip_depth < depth:
        raise ValueError("dimensions must be positive and the lip must be shorter than the base")
    if not 0 <= angle <= 30:
        raise ValueError("angle must be between 0 and 30 degrees")
    slope = tan(radians(angle))
    front_top = front_height + lip_depth * slope
    profile = (
        (0, 0),
        (depth, 0),
        (depth, front_height + depth * slope),
        (lip_depth, front_top),
        (lip_depth, front_top + lip_height),
        (0, front_height + lip_height),
    )
    left = [(0, y, z) for y, z in profile]
    right = [(width, y, z) for y, z in profile]

    # The profile is visible from its bottom-front vertex. A fan covers each end.
    triangles = []
    for index in range(1, len(profile) - 1):
        triangles.append((left[0], left[index + 1], left[index]))
        triangles.append((right[0], right[index], right[index + 1]))
    for index in range(len(profile)):
        following = (index + 1) % len(profile)
        triangles.append((left[index], left[following], right[following]))
        triangles.append((left[index], right[following], right[index]))
    return triangles


def normal(triangle):
    start, end, top = triangle
    ax, ay, az = (b - a for a, b in zip(start, end))
    bx, by, bz = (b - a for a, b in zip(start, top))
    vector = (ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx)
    length = sum(value * value for value in vector) ** 0.5
    return tuple(value / length for value in vector)


def stl(triangles):
    lines = ["solid insight_bench_wedge"]
    for triangle in triangles:
        lines.append("  facet normal " + " ".join(f"{n:.6f}" for n in normal(triangle)))
        lines.append("    outer loop")
        lines.extend("      vertex " + " ".join(f"{n:.6f}" for n in vertex) for vertex in triangle)
        lines.extend(("    endloop", "  endfacet"))
    return "\n".join([*lines, "endsolid insight_bench_wedge", ""])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="STL file to create; existing files are preserved")
    parser.add_argument("--width", type=float, default=72, help="base width in millimeters")
    parser.add_argument("--depth", type=float, default=68, help="base depth including the 4 mm front lip")
    parser.add_argument("--angle", type=float, default=12, help="downward angle toward front, 0–30 degrees")
    args = parser.parse_args()
    try:
        output = stl(mesh(width=args.width, depth=args.depth, angle=args.angle))
        with args.output.open("x", encoding="ascii", newline="\n") as file:
            file.write(output)
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
