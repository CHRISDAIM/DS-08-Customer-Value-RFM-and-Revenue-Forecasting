# Customer Value & RFM Segmentation

Rank customers by short-horizon future value to plan account coverage and acquisition budget reviews.

**Status:** Reproducible portfolio demonstration with measured benchmark results; not a production system.

## What the evaluation showed

The run-rate baseline won on MAE (£293.08 vs £295.46), RMSE and aggregate bias. The 20% boosted queue captured 69.37% of gross sales vs 68.97% for run rate, but the benchmark does not establish a reliable lift. Keep the simpler baseline for monetary forecasts.


[Verified evaluation output](outputs/report.json) · [Interactive decision dashboard](site/index.html)

Compare gross revenue capture at equal customer capacity; check portfolio-level bias and tail-sensitive RMSE alongside MAE before using a ranking.

## Reproduce

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python cltv.py
python -m pytest -q
python refresh_dashboard.py
python -m http.server 8000 --directory site
```

Open http://localhost:8000. The first pipeline run downloads original data to an ignored local cache. Set `PORTFOLIO_DATA_DIR` to reuse a local source cache. The output records the archive hash and ingestion URL; data files and customer identifiers are not published. To deploy the report container, run `docker build -t ds-08 .` and `docker run --rm -p 127.0.0.1:8000:8000 ds-08`.

## Source and benchmark

- [Original data publisher and terms](https://archive.ics.uci.edu/dataset/352/online+retail). Data are independently governed by the publisher's terms; no raw source data are redistributed here.
- Compare Poisson boosted regression to 120-day run rate and training average. Select complexity in August 2011, evaluate independently in September 2011, and show rule-based RFM segments that depend only on historical activity.

## Limits and monitoring

The 30-day target is observed gross sales (GBP), not lifetime profit or margin. Returns, taxes and acquisition costs are not modelled. Country is not used by the forecast. A single historical merchant cannot establish current acquisition economics.

- calendar drift and new customer's coverage
- compare monthly gross revenue bias and 20% capacity capture with the run-rate baseline
- pause allocation if two sequential mature cohorts underperform baseline
