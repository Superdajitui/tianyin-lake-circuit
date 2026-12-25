def audit(elevation, hits):
    """Probe imported Blender geometry in facade coordinates, in metres."""
    from math import hypot
    a, b = 90 / hypot(90, 134), 134 / hypot(90, 134)

    def xy(u, v):
        return -347 + a*u + b*v, -184 + b*u - a*v

    # One continuous roof from the court-facing elevation to the rear path.
    roof = 'CY_Business_roof'
    for u in (-6, -3, 0, 3, 6):
        for v in range(-59, -43):
            assert abs(elevation(roof, *xy(u, v)) - 17.02) < .004, (u, v)
    for z in (2.3, 6.5, 10.7, 14.8):
        for u, v, ray in ((0, -42, (-b, a, 0)), (0, -62, (b, -a, 0)),
                          (-8, -50, (a, b, 0))):
            assert 'CY_Business_Study' in hits('Business', (*xy(u, v), z), ray, 2), (u, v, z)
    for u, v in ((-11, -49), (-11, -44), (0, -40), (-5, -32), (4, -27)):
        assert not hits('Business', (*xy(u, v), 1), (0, 0, 1), 23)
    assert abs(elevation('CY_Business_clad', *xy(-4, -16.3)) - 14.02) < .01
    assert not hits('Business', (*xy(-4, -17.12), 1), (0, 0, 1), 7)
    print('Zhicheng rear wing: 80 roof points, 12 facade rays, passage and overhead gallery OK')
