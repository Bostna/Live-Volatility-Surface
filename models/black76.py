import math
from statistics import NormalDist

normal = NormalDist()


def black76(f, k, years, vol):
    width = vol * math.sqrt(years)
    d1 = math.log(f / k) / width + width / 2
    d2 = d1 - width
    return (normal.cdf(d1) - k / f * normal.cdf(d2), k / f * normal.cdf(-d2) - normal.cdf(-d1))
