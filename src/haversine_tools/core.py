"""Haversine great-circle distance.

The haversine formula is used instead of the spherical law of cosines because
it stays numerically well-conditioned for very short distances, where the law
of cosines loses precision through cancellation in ``cos``.
"""

from __future__ import annotations

import math

# Mean Earth radius as defined by the IUGG (arithmetic mean of the three
# semi-axes). A sphere is an approximation; for the distances this library
# targets the error is a few tenths of a percent versus an ellipsoidal model.
EARTH_RADIUS_KM = 6371.0088


def haversine(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Return the great-circle distance in kilometres between two points.

    Arguments are latitude and longitude in decimal degrees, in the order
    ``(lat1, lon1, lat2, lon2)``. Latitude is clamped to [-90, 90] so that a
    value like 90.0000001 (common after arithmetic on coordinates) is not
    silently projected into a bogus location. Longitude is wrapped into
    [-180, 180) rather than clamped, because -180 and 180 denote the same
    meridian.

    The result is a non-negative float. Two identical points return 0.0.
    """
    lat1 = _clamp_lat(lat1)
    lat2 = _clamp_lat(lat2)
    lon1 = _wrap_lon(lon1)
    lon2 = _wrap_lon(lon2)

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = phi2 - phi1
    dlambda = math.radians(lon2 - lon1)

    # Clamp the argument of sqrt to >= 0: floating point can push ``a`` a hair
    # above 1 for antipodal points, which would raise ValueError.
    a = (
        math.sin(dphi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    )
    a = min(1.0, max(0.0, a))

    c = 2.0 * math.asin(math.sqrt(a))
    return EARTH_RADIUS_KM * c


def _clamp_lat(lat: float) -> float:
    if lat > 90.0:
        return 90.0
    if lat < -90.0:
        return -90.0
    return lat


def _wrap_lon(lon: float) -> float:
    # math.fmod keeps the sign of the dividend, so shift into [0, 360) first
    # and then back into [-180, 180).
    wrapped = math.fmod(lon, 360.0)
    if wrapped < 0.0:
        wrapped += 360.0
    if wrapped >= 180.0:
        wrapped -= 360.0
    return wrapped
