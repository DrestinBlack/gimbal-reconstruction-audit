"""Screen correction in radians. Left bank and downward depression are positive here."""
import numpy as np


def screen_turn(b, a, p, depression):
    """Return minus the signed-bank projected-up angle. Azimuth is right positive."""
    sb, cb = np.sin(b), np.cos(b)
    sa, ca = np.sin(a), np.cos(a)
    # Project aircraft up onto image right and up. Signed elevation is -depression.
    right = -sb * ca + cb * np.sin(p) * sa
    up = cb * np.cos(p) * np.cos(depression) - (
        sb * sa + cb * np.sin(p) * ca) * np.sin(depression)
    return np.arctan2(-right, up)


def check_projection():
    """Independent construction by rotating basis vectors in right/forward/up axes."""
    from itertools import product
    from math import sin, cos, atan2

    def rx(t):
        return np.array([[1, 0, 0], [0, cos(t), -sin(t)], [0, sin(t), cos(t)]])

    def ry(t):
        return np.array([[cos(t), 0, sin(t)], [0, 1, 0], [-sin(t), 0, cos(t)]])

    def rz(t):
        return np.array([[cos(t), -sin(t), 0], [sin(t), cos(t), 0], [0, 0, 1]])

    grid = product((-15, 0, 15, 30), (-60, -44, 0, 45), (0, 3.6, 5), (-10, 0, 2, 26, 35))
    for angles in grid:
        b, a, p, dep = np.deg2rad(angles)
        aircraft_up = (rx(p) @ ry(-b))[:, 2]
        camera = rz(-a) @ rx(-dep)
        x, _, z = camera.T @ aircraft_up
        np.testing.assert_allclose(screen_turn(b, a, p, dep), -atan2(x, z), atol=1e-13, rtol=0)


if __name__ == '__main__':
    check_projection()
    print('Projected up agrees with rotated basis vectors.')
