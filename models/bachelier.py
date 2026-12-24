import math
from statistics import NormalDist

normal = NormalDist()


def bachelier(f, k, years, vol):
    width = f * vol * math.sqrt(years)
    d = (f - k) / width
    common = width * normal.pdf(d)
    return (((f - k) * normal.cdf(d) + common) / f, ((k - f) * normal.cdf(-d) + common) / f)
