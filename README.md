# Live Volatility Surface

Explore BTC-settled options on Deribit. Compare calls and puts at the same strike, inspect the shape of implied volatility (IV), and see how a volatility assumption changes theoretical premiums.

**Current scope** — The live dashboard plots a **volatility smile for one expiry at a time**. The research notebook covers multiple expiries and links options to futures. Building a surface across strikes and maturities is on the roadmap.

[Installation](#installation) · [Pricing](#pricing-methodology) · [Roadmap](#roadmap)

## Dashboard preview

![Illustrative BTC chain with five strikes, a smile bottoming at 59% IV and model quotes at 60% volatility](docs/dashboard-preview.svg)

*Illustration using synthetic data and the project's pricing functions. The sample marks use Black-76 with the IV shown at each strike. At $50,000, compare the 59% mark IV with the 60% scenario. The live dashboard uses exchange marks.*

## Key features

| Task | What to use |
| --- | --- |
| Inspect a live expiry | Select a UTC expiry, adjust the strike range and toggle delta, gamma, vega, theta and rho. The chain shows bid, mark, ask, mark IV, 24-hour volume and open interest. |
| Explore the smile | Compare call and put mark IV across visible strikes. The gold marker identifies the strike nearest the BTC/USD **index**. |
| Compare model premiums | Choose a strike or follow ATM. Change annual volatility while keeping exchange marks visible. |
| Compare implied volatilities | Select a strike in Model quotes. Choose **BS** or **B76** in **IV overlay** to preview the smile, bid–ask band and residuals with zero placeholders. |
| Save a snapshot | Export every contract for the selected expiry, including hidden strikes and Greeks. |
| Study the futures curve | Compare futures marks with the index and inspect each option's pricing reference alongside any same-date future. |

## Project structure

```text
LVS_proj/
├── BTC_option_chain.ipynb        # Multi-expiry market data
├── BTC_options_dashboard.ipynb   # Dashboard source and launcher
├── BTC_heston_research.ipynb     # Example using the latest dashboard CSV
├── streamlit_app.py              # Generated Streamlit app
├── models/
│   ├── __init__.py
│   ├── black_scholes.py
│   ├── black76.py
│   ├── bachelier.py
│   └── heston.py
├── calibration/
│   ├── __init__.py
│   ├── filters.py
│   ├── heston_calibration.py
│   └── diagnostics.py
├── analytics/
│   ├── __init__.py
│   ├── implied_volatility.py
│   ├── volatility_surface.py
│   └── mispricing.py
├── tests/
│   ├── test_heston.py
│   ├── test_implied_volatility.py
│   └── test_calibration.py
└── snapshots/
```

Edit pricing functions in `models/`. Regenerating the dashboard leaves those modules intact. The dashboard imports the IV comparison functions from `analytics/implied_volatility.py`. The other analytics modules and calibration files are reserved for future work.

## Installation

Use Python 3.11+ from the repository root. The dashboard reads public data over HTTPS and WebSocket. No API key or trading account is required.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install "streamlit>=1.64,<2" "plotly>=6,<7" "requests>=2.31,<3" "websocket-client>=1.8,<2"
```

On Windows PowerShell, activate with `.venv\Scripts\Activate.ps1`. For notebook work, also install JupyterLab, pandas and Jinja2.

```bash
python -m pip install jupyterlab "pandas>=2.0" jinja2
```

## Usage

### Run the dashboard directly

```bash
python -m streamlit run streamlit_app.py --theme.base=dark
```

Open the local URL printed in the terminal. Select an expiry and wait for **Live**. Use **All strikes** to expand both the chain and the smile. Stop the server with Ctrl+C.

### Work in Jupyter

Run `python -m jupyterlab` and select the environment you just created. The chain and dashboard notebooks have **active package installation cells**. Skip those lines if you manage dependencies separately, keeping the rest of the setup code.

- [BTC_option_chain.ipynb](BTC_option_chain.ipynb) fetches three independent snapshots. Inspect `options`, `chain`, `futures` and `expiry_table`. Change `expiry` in the strike preview or uncomment the final two exports to write `btc_options.csv` and `btc_futures.csv`.
- [BTC_options_dashboard.ipynb](BTC_options_dashboard.ipynb) generates and launches the app. Run all cells from the project root, open the link in **Launch** and keep the kernel running. Call `stop_dashboard()` to stop the server.
- [BTC_heston_research.ipynb](BTC_heston_research.ipynb) loads one contract from the latest saved dashboard CSV and calls the same Heston placeholder. Run it from the repository root.

**Editing the dashboard** — Change the notebook's `%%app_section` cells. The generation step replaces [streamlit_app.py](streamlit_app.py) in the working directory. Direct edits to that file can be lost.

### Capture a CSV

**Save snapshot** requires a streaming connection, an unexpired contract set and a tick for every listed contract in the selected expiry. The oldest tick must be at most **30 seconds** old. An inactive strike outside the visible range can therefore block a save.

The app writes a UTC-stamped CSV to `snapshots/` beside the script and offers the latest file for download. Rows share a capture time but retain their individual exchange timestamps. Missing fields are blank in the CSV and shown as dashes in the chain.

## Pricing methodology

The dashboard uses the latest ticker's underlying price as the expiry forward $F$, strike $K$ in USD, and remaining time $T$ in ACT/365 years. Annual scenario volatility $\sigma$ defaults to 60% (0.60). Changing it affects only theoretical prices. The smile uses Deribit's mark IV.

The functions return BTC premiums per BTC of notional. Black-76 and Bachelier normalise by $F$, while Black-Scholes normalises by $S$. Let $\Phi$ and $\phi$ denote the standard normal CDF and density.

### Black-76

$$
d_1 = \frac{\ln(F/K)}{\sigma\sqrt{T}} + \frac{\sigma\sqrt{T}}{2},
\qquad d_2 = d_1 - \sigma\sqrt{T}
$$

$$
C = \Phi(d_1) - \frac{K}{F}\Phi(d_2),
\qquad P = \frac{K}{F}\Phi(-d_2) - \Phi(-d_1)
$$

### Bachelier

The dashboard converts percentage volatility to annual normal volatility using $F\sigma$ in USD. This illustrative conversion gives a standard deviation $w = F\sigma\sqrt{T}$ and $d = (F-K)/w$.

$$
C = \frac{(F-K)\Phi(d) + w\phi(d)}{F},
\qquad P = \frac{(K-F)\Phi(-d) + w\phi(d)}{F}
$$

### Black-Scholes

The app passes the Deribit BTC index (`index_price`) as spot $S$. The current formula assumes zero rates and carry and divides premiums by $S$. Black-76 uses the expiry forward, so the two models agree when spot and forward coincide for the same strike, maturity and volatility.

### Reverse Black-Scholes and Black-76 placeholders

**Deribit mark IV is live. All model IVs and residuals are zero placeholders.** The comparison below **Model quotes** follows the selected strike or ATM, even outside the visible chart range. The annual volatility scenario does not affect it.

The **IV overlay** selector defaults to **Off** to keep the market smile readable. Select **BS** or **B76** to add model mark IVs, bid–ask bands and a separate residual chart for visible strikes. Zero lines overlap and the bands have zero width until the solvers are implemented. Snapshots still contain only market data.

[analytics/implied_volatility.py](analytics/implied_volatility.py) prepares both calls and puts using the latest index and expiry forward from the same dashboard refresh as Model quotes.

| Input | Source |
| --- | --- |
| Spot for `implied_vol_bs` | `index_price` in USD |
| Forward for `implied_vol_black76` | `underlying_price` in USD |
| Strike, years, option type | USD strike, ACT/365 time remaining, `call` or `put` |
| BTC premium | `best_bid_price`, `best_ask_price`, their midpoint, or `mark_price` |
| Reference IV | `mark_iv` in percent, passed through unchanged |

The compact table shows only Deribit, Black-Scholes and Black-76 mark IVs. Bid, mid and ask IVs remain available in the backend. A standalone dash indicates missing inputs. Model cells show `0.00% (—)` until the mathematics is ready. Set `IV_PLACEHOLDER = False` in the notebook’s Smile section once the solvers and residuals are implemented. The parentheses then show signed differences in volatility points, green for positive and red for negative.

Midpoint IV requires two positive, uncrossed quotes. Each solver receives the midpoint premium directly. Missing forwards disable only B76. Residuals require both a model mark IV and exchange mark IV.

To finish the mathematics, implement the two solvers using the corresponding pricing functions in `models/`. The `brentq` argument reserves Brent’s method for future work. No root finder runs yet. Return annual decimal IV (0.60 for 60%) or `None` when unavailable. The chain converts decimals to percentages. Implement `compare_iv` as model mark IV minus Deribit mark IV in volatility points. Update the placeholder labels and tests when ready.

### Heston placeholder

[models/heston.py](models/heston.py) defines `heston(forward, strike, years, params)`. The **Heston (placeholder)** row shows **0.000000 BTC** for both call and put when the forward and time to expiry are positive. These zeros have no pricing meaning. The annual volatility control affects only the other models.

| Input | Source |
| --- | --- |
| `forward` | Latest Deribit ticker `underlying_price` for the selected expiry, in USD |
| `strike` | Selected instrument strike in USD, defaulting to the strike nearest the index |
| `years` | Remaining seconds until instrument expiry divided by 31,536,000 |
| `params` | Illustrative `HestonParams(v0, theta, kappa, xi, rho)` defaults, supplied locally |

Implement the pricing formula in `heston()` and return a pair of BTC premiums in call, put order. Update the placeholder label and tests when pricing is ready.

## Architecture

| Stage | Implementation |
| --- | --- |
| Instrument discovery | The dashboard caches the active BTC-settled option catalogue for 10 minutes and groups contracts by expiry. |
| Streaming | A background worker subscribes to 100 ms ticker channels for the selected expiry in batches of up to 100. It discards older ticks and clears quotes on reconnect. |
| Rendering | A Streamlit fragment reads a copy of the quote cache every second. The table and Plotly smile use the same copy. |
| Research notebook | Separate REST calls retrieve the index, options and futures. pandas pairs calls and puts by expiry and strike. The notebook runs independently of the dashboard. |

## Validation

The dashboard notebook's **Generate and check** cell compiles the script, checks missing-quote formatting and tests non-negative premiums and put-call parity for Black-76 and Bachelier at three strikes. It also checks Black-Scholes using spot in place of the forward.

$$
C-P = 1-\frac{K}{F}
$$

To reproduce the checks, run setup, the section cells and **Generate and check**. The launch cell is optional. Run `python -m unittest discover -s tests` to check Heston input selection and both zero premiums with a simulated dashboard. The suite also checks IV input routing, percentage conversion, missing quotes, the comparison table and both Plotly overlays. These checks run offline.

The chain notebook checks symbol uniqueness, positive strikes and strike-pair coverage. It reports one-sided listings and missing bids or asks separately.

## Limitations

- Quotes arrive asynchronously. A complete snapshot can contain different quote times. The REST notebook also samples the index and books at different times.
- ATM follows the index. Black-76 and Bachelier use the forward. The displayed ATM IV averages call and put mark IV when both are available.
- An option may use a synthetic reference without a matching listed future. The corresponding futures comparison stays blank.
- Model prices exclude fees and execution effects. The app sends no orders.

## Roadmap

- [ ] Construct a multi-expiry surface using consistent maturity and moneyness coordinates.
- [ ] Add explicit rates and carry to the spot-based Black-Scholes comparison.
- [ ] Implement Heston pricing and calibration.
- [x] Connect BS and B76 IV placeholders to premiums, comparison table, smile and residual chart.
- [ ] Implement numerical IV inversion and mark IV residuals.
- [ ] Fit SVI smiles and check butterfly and calendar arbitrage.
- [ ] Compare historical snapshots across maturities.

## Documentation

- Deribit market data — [instruments](https://docs.deribit.com/api-reference/market-data/public-get_instruments), [index](https://docs.deribit.com/api-reference/market-data/public-get_index_price) and [book summaries](https://docs.deribit.com/api-reference/market-data/public-get_book_summary_by_currency).
- [Deribit inverse options](https://support.deribit.com/hc/en-us/articles/31424939096093-Inverse-Options) — contract conventions.
