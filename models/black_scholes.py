import math
from statistics import NormalDist

normal = NormalDist()


def blackscholes(s, k, years, vol):
    width = vol * math.sqrt(years)
    d1 = math.log(s / k) / width + width / 2
    d2 = d1 - width
    return (normal.cdf(d1) - k / s * normal.cdf(d2), k / s * normal.cdf(-d2) - normal.cdf(-d1))
