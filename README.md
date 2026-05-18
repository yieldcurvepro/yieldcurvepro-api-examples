# yieldcurvepro-api-examples

Practical examples and studies for the YieldCurvePro API.

This repo is API-first and does not rely on the web playground.

## Quick start

1. Copy `.env.example` to `.env` and add a token from https://www.yieldcurve.pro/auth/dashboard.
2. Create and activate a virtual environment.
3. Install dependencies from `pyproject.toml`.
4. Run the quickstart script in `examples/00-quickstart/run.py`.
5. Explore study-grade reproductions under `studies/`.

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install pandas requests python-dotenv
python examples/00-quickstart/run.py
python studies/2026-05-17-bid-to-cover/reproduce.py
```

## Token and tier requirements

- A free API token is enough to run this repo end-to-end.
- The bid-to-cover study makes 6 authenticated `/api/v1/auctions` calls (one per tenor), which fits inside the free tier daily auctions limit (10/day).
- If you do not set `YCP_API_TOKEN`, quickstart falls back to sandbox mode automatically.

## Clone and run

```bash
git clone https://github.com/yieldcurvepro/yieldcurvepro-api-examples.git
cd yieldcurvepro-api-examples
cp .env.example .env
# add YCP_API_TOKEN in .env
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python examples/00-quickstart/run.py
python studies/2026-05-17-bid-to-cover/reproduce.py
```

## Layout

- `ycp_client/`: shared API client used by all scripts.
- `examples/`: short, endpoint-focused demos.
- `studies/`: longer analyses tied to blog posts.
- `tests/`: smoke tests.

Product surface: https://www.yieldcurve.pro/api
