# BUS 310 RideShare Final Project

**Author:** James Labadorf

**Business question:** Which city or zone has the highest cancellation rate, and are rider or driver cancellations more common in those locations?
**Segment:** All recorded pickup locations and cancelled trips, measured at the pickup city and pickup-zone level.

## How to re-run this project

1. Create and activate a Python 3.12 virtual environment:
   ```bash
   python -m venv .venv
   # Windows PowerShell: .venv\Scripts\Activate.ps1
   # Mac / Linux:        source .venv/bin/activate
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the saved SQL queries in `queries/` against the course RideShare database (read-only).
4. Run `python analysis/run_analysis.py` to reproduce the tests, models, and `data/` outputs.
5. Launch the interactive Python dashboard locally:
   ```bash
   streamlit run app.py
   ```

## GitHub Pages dashboard

Live site: https://amcmu188.github.io/bju-bus-310-stats-project/

The static, self-contained dashboard is in `index.html` and can be hosted without Python or a build step. Its scenario lab lets visitors choose a city, cancellation source, and hypothetical reduction to estimate the change in cancellation counts and rates; these are illustrative estimates, not causal forecasts. The dashboard works on GitHub Pages and can also be opened locally as `index.html`. To configure Pages in a fork, open **Settings → Pages**, select **Deploy from a branch**, choose the `main` branch and `/ (root)` folder, then save.

## Verified findings

- Baseline: 16,827 payments; mean fare $35.93; sample SD $26.44.
- Houston has the highest city rate at 15.58%, compared with 15.41% in Los Angeles, 14.26% in New York, and 14.15% in Chicago.
- Welch t-test (zone rates): Houston mean 15.57% versus New York mean 14.26%; difference 1.31 percentage points; t = 2.3446; df = 17.9192; p = 0.0308; 95% CI for the difference 0.14 to 2.48 points.
- Simple linear regression (40 zones): cancellations = 6.5719 + 0.1352 * requests; r = 0.7212; R-squared = 0.5201; model p = 1.53e-7.
- Chi-square test: city and cancellation initiator, chi-square = 4.3120; df = 3; p = 0.2297.
- Top zone: Compton, 81 cancellations / 450 requests = 18.00%; Wilson 95% CI 14.73% to 21.82%.

The denominators include all trip records assigned to a pickup zone. A cancelled trip is counted only when `trips.status = 'cancelled'`.

## Project layout

- `queries/` — every SQL query you relied on (one `.sql` file each)
- `analysis/` — Python scripts for statistical tests and models
- `data/` — small result files read by the dashboard
- `app.py` — Streamlit dashboard
- `AGENTS.md` — standing instructions for your AI coding tool
- `AI_DISCLOSURE.md` — AI tool used, prompt summary, and AI-built parts