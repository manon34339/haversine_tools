# haversine_tools

Great-circle distance between two points on Earth, in kilometres, using the
haversine formula.

```python
from haversine_tools import haversine, EARTH_RADIUS_KM

d = haversine(51.4700, -0.4543, 40.6413, -73.7781)  # London Heathrow -> JFK
print(d)            # ~5555.0
print(EARTH_RADIUS_KM)  # 6371.0088
```

`haversine(lat1, lon1, lat2, lon2)` takes decimal degrees and returns a
non-negative float in kilometres. Identical points return `0.0`.

## Why this exists

The problem is small: one formula, one constant. Most implementations get it
wrong at the edges, not in the middle. This one is a single function with two
decisions made explicit.

**Trade-off: sphere, not ellipsoid.** The Earth is an oblate spheroid, and the
WGS-84 ellipsoid is more accurate. But a sphere with the IUGG mean radius is
within a few tenths of a percent for the distances this is meant for, needs no
tables, and stays a few lines long. If you need metre-level accuracy over long
baselines, use Vincenty or a geodesic library; this is not that.

**Trade-off: haversine, not the law of cosines.** The spherical law of cosines
is shorter, but for short distances it subtracts two nearly equal cosines and
loses precision. Haversine is stable all the way down to zero separation.

## The awkward edge

Latitude and longitude are treated differently, because they mean different
things. Latitude is clamped to `[-90, 90]`: `90.0000001` becomes `90.0`, since
anything past a pole has no meaning and wrapping it would place the point on
the far side of the planet. Longitude is wrapped into `[-180, 180)`: `181.0`
becomes `-179.0` and `-180.0` becomes `180.0`, because those are the same
meridian. So `haversine(0, -180, 0, 180)` is `0.0`, not a half-circumference.

Inputs are not validated for non-numeric types; passing a string raises
`TypeError` from `math.radians`, which is the expected Python behaviour.
