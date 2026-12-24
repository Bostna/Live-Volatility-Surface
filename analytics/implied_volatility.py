"""BTC premium inversion. Model IVs are annual decimals, displayed as percentages."""

from math import isfinite


def implied_vol_bs(price, spot, strike, years, option_type, method="brentq"):
    """TODO: invert models.black_scholes.blackscholes using the BTC index."""
    return 0.0


def implied_vol_black76(price, forward, strike, years, option_type, method="brentq"):
    """TODO: invert models.black76.black76 using the expiry forward."""
    return 0.0


def compare_iv(model_pct, mark_pct):
    """TODO: return model minus exchange IV in volatility points."""
    if model_pct is None or mark_pct is None:
        return None
    return 0.0


def positive(value):
    return value is not None and isfinite(value) and value > 0


def calculate_chain_iv(book, strikes, spot, forward, years):
    """Collect both sides of each strike. Missing inputs stay unavailable."""
    rows = {}
    for strike in strikes:
        for side in ("call", "put"):
            tick = book.get((strike, side), {})
            bid, ask = tick.get("best_bid_price"), tick.get("best_ask_price")
            paired = positive(bid) and positive(ask) and bid <= ask
            prices = {
                "Bid": bid,
                "Mid": (bid + ask) / 2 if paired else None,
                "Ask": ask,
                "Mark": tick.get("mark_price"),
            }
            row = {"Deribit": tick.get("mark_iv")}
            for name, solver, reference in (
                ("BS", implied_vol_bs, spot),
                ("B76", implied_vol_black76, forward),
            ):
                valid = positive(reference) and positive(years) and positive(strike)
                values = {}
                for label, price in prices.items():
                    iv = solver(price, reference, strike, years, side) if valid and positive(price) else None
                    values[label] = 100 * iv if iv is not None and isfinite(iv) else None
                values["Residual"] = compare_iv(values["Mark"], row["Deribit"])
                row[name] = values
            rows[strike, side] = row
    return rows
