"""Heston pricing interface for BTC-settled options."""

from dataclasses import dataclass


@dataclass(frozen=True)
class HestonParams:
    """Illustrative inputs only. No calibration has been performed."""

    v0: float = 0.36
    theta: float = 0.25
    kappa: float = 2.0
    xi: float = 0.80
    rho: float = -0.30


def heston(
    forward: float, strike: float, years: float, params: HestonParams
) -> tuple[float, float]:
    """Accept USD forward, USD strike and ACT/365 years. Return BTC call and put."""
    # TODO: Implement Heston pricing here. Both values are display placeholders.
    return 0.0, 0.0
