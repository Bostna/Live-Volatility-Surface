import unittest
from unittest.mock import MagicMock, patch

import streamlit_app as app
from models.heston import HestonParams, heston


class HestonPlaceholderTests(unittest.TestCase):
    def test_zero_premiums(self):
        self.assertEqual(heston(100000, 95000, 30 / 365, HestonParams()), (0.0, 0.0))

    @patch.object(app, "st")
    @patch.object(app, "heston", wraps=heston)
    def test_quote_panel(self, price, ui):
        left, right = MagicMock(), MagicMock()
        ui.columns.return_value = left, right
        right.number_input.return_value = 60.0
        for selection, expected in [(None, 95000), (100000, 100000)]:
            left.selectbox.return_value = selection
            app.quote_panel([95000, 100000], 95000, {}, 96000, 98000, 30 / 365, 123)
            price.assert_called_with(98000, expected, 30 / 365, app.HESTON_PARAMS)
            self.assertIn(
                "<td>Heston (placeholder)</td><td>0.000000</td><td>0.000000</td>",
                ui.html.call_args.args[0],
            )
        price.reset_mock()
        app.quote_panel([95000], 95000, {}, 96000, None, 30 / 365, 123)
        price.assert_not_called()
        self.assertNotIn("Heston", ui.html.call_args.args[0])
