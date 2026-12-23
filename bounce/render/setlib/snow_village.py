"""snow_village: the mountain village of hollow_village on Christmas Eve. Deep snow on the roofs, the ground, the fences and
every pine, icicles, wreaths, coloured lights along the eaves, snow falling. Look "film_snow". Built for "That's Not Santa"."""
import filmkit as K
from setlib import hollow_village as HV

ground = HV.ground


def build(rng, lk, **kw):
    lk = dict(lk, snow=True)
    HV.build(rng, lk, **kw)
    K.XMAS.clear()
    K.snow_cover(lk.get("snow_amount", 0.62))
    if kw.get("near", True) and lk.get("snowfall", 1):
        K.snowfall()
