"""Python 3 · Run python wind.py. Only the standard library is needed."""

from math import cos, pi, sin


def wind(f, N=12):
    sx = sy = 0.0
    points = []
    for k in range(N):
        t = k / N
        r = 1 + cos(2 * pi * 3 * t)
        a = 2 * pi * f * t
        x = r * cos(a)
        y = -r * sin(a)
        sx += x
        sy += y
        points.append((t, r, a, x, y, sx, sy))
    return points, sx / N, sy / N


if __name__ == "__main__":
    for frequency in (3, 2, 2.5):
        samples, mean_x, mean_y = wind(frequency)
        print(f"\nf = {frequency} Hz")
        print(" k       t       r    a(rad)       x       y      sx      sy")
        for index, row in enumerate(samples):
            print(f"{index:2d}", *(f"{value:7.3f}" for value in row))
        print(f"Mean = ({mean_x:.3f}, {mean_y:.3f})")
