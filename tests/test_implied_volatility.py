import unittest
from unittest.mock import patch

import streamlit_app as app
from analytics import implied_volatility as iv


class ImpliedVolatilityTests(unittest.TestCase):
    def setUp(self):
        self.tick = dict(best_bid_price=0.04, best_ask_price=0.06, mark_price=0.052, mark_iv=61.2)
        self.book = {(100, side): self.tick for side in ("call", "put")}

    def chain(self, forward=102, years=0.25):
        return iv.calculate_chain_iv(self.book, [100, 110], 99, forward, years)

    def test_placeholders(self):
        rows = self.chain()
        for side in ("call", "put"):
            row = rows[100, side]
            self.assertEqual(row["Deribit"], 61.2)
            for model in ("BS", "B76"):
                self.assertEqual(row[model], dict(Bid=0, Mid=0, Ask=0, Mark=0, Residual=0))
                self.assertIsNone(rows[110, side][model]["Mark"])

    @patch.object(iv, "implied_vol_black76", return_value=0.62)
    @patch.object(iv, "implied_vol_bs", return_value=0.59)
    def test_solver_inputs_and_units(self, bs, b76):
        rows = self.chain()
        for side in ("call", "put"):
            for price in (0.04, 0.05, 0.06, 0.052):
                bs.assert_any_call(price, 99, 100, 0.25, side)
                b76.assert_any_call(price, 102, 100, 0.25, side)
            self.assertEqual(rows[100, side]["BS"]["Mark"], 59)
            self.assertEqual(rows[100, side]["B76"]["Mark"], 62)

    def test_incomplete_quotes(self):
        self.tick.update(best_bid_price=0, mark_iv=None)
        row = self.chain(forward=None)[100, "call"]
        self.assertIsNone(row["B76"]["Ask"])
        self.assertEqual(row["BS"]["Ask"], 0)
        for label in ("Bid", "Mid", "Residual"):
            self.assertIsNone(row["BS"][label])
        self.tick["best_bid_price"] = 0.07
        self.assertIsNone(self.chain()[100, "put"]["BS"]["Mid"])
        self.assertIsNone(self.chain(years=0)[100, "put"]["BS"]["Mark"])

    @patch.object(app, "st")
    def test_dashboard(self, ui):
        rows = self.chain()
        app.iv_panel(100, rows)
        html = ui.html.call_args.args[0]
        self.assertEqual(html.count("<tr>"), 4)  # Header and three marks
        self.assertEqual(html.count("61.20%"), 2)
        self.assertEqual(html.count("0.00% (—)"), 4)
        self.assertIn("Black-Scholes", html)
        self.assertIn("Black-76", html)
        self.assertEqual(app.iv_cell(rows[110, "call"], "BS"), "—")
        with patch.object(app, "IV_PLACEHOLDER", False):
            for delta, color in [(1.2, "#52dec2"), (-1.2, "#ff91a1")]:
                cell = app.iv_cell({"BS": {"Mark": 60, "Residual": delta}}, "BS")
                self.assertIn(f"({delta:+.2f})", cell)
                self.assertIn(color, cell)
        for choice in ("Off", "BS", "B76"):
            ui.plotly_chart.reset_mock()
            ui.selectbox.return_value = choice
            app.smile([100, 110], self.book, 100, 123, rows)
            plots = ui.plotly_chart.call_args_list
            self.assertEqual(len(plots), 1 if choice == "Off" else 2)
            smile = plots[0].args[0]
            self.assertEqual(list(smile.data[0].y), [61.2, None])
            if choice != "Off":
                self.assertEqual(len(smile.data), 8)
                self.assertEqual(list(plots[1].args[0].data[0].y), [0, None])
                self.assertEqual(plots[1].args[0].layout.yaxis.title.text, "Vol points")
