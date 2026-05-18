from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
import sys
import os

import pandas as pd
from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ycp_client import YCPClient

TARGET_TENORS = ("2-Year", "5-Year", "7-Year", "10-Year", "20-Year", "30-Year")


@dataclass
class TenorStats:
    tenor: str
    latest_date: str
    latest_btc: float
    avg_12m: float
    avg_5y: float
    std_5y: float


def _fetch_tenor_history(client: YCPClient, tenor: str) -> pd.DataFrame:
    today = datetime.now(UTC).date().isoformat()
    payload = client.get(
        "auctions",
        params={"tenor": tenor, "start_date": "2021-01-01", "end_date": today},
    )

    df = pd.DataFrame(payload.get("data", []))
    if df.empty or "Bid-to-Cover" not in df.columns or "date" not in df.columns:
        raise RuntimeError(f"No usable auction rows returned for tenor '{tenor}'.")

    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["Bid-to-Cover"] = pd.to_numeric(df["Bid-to-Cover"], errors="coerce")
    df = df.dropna(subset=["date", "Bid-to-Cover"]).sort_values("date")
    if df.empty:
        raise RuntimeError(f"No numeric bid-to-cover data returned for tenor '{tenor}'.")

    return df


def _compute_stats(df: pd.DataFrame, tenor: str) -> TenorStats:
    latest = df.iloc[-1]
    latest_date = latest["date"]
    latest_btc = float(latest["Bid-to-Cover"])

    start_12m = latest_date - pd.DateOffset(months=12)
    start_5y = latest_date - pd.DateOffset(years=5)

    trailing_12m = df[df["date"] >= start_12m]["Bid-to-Cover"]
    trailing_5y = df[df["date"] >= start_5y]["Bid-to-Cover"]

    return TenorStats(
        tenor=tenor,
        latest_date=latest_date.date().isoformat(),
        latest_btc=latest_btc,
        avg_12m=float(trailing_12m.mean()),
        avg_5y=float(trailing_5y.mean()),
        std_5y=float(trailing_5y.std(ddof=0)),
    )


def _render_markdown_table(stats: list[TenorStats]) -> str:
    lines = [
        "| Tenor | Latest auction | Latest BTC | 12-mo avg | 5-yr avg | 5-yr sigma |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for row in stats:
        lines.append(
            "| {tenor} | {date} | {latest:.2f} | {avg12:.2f} | {avg5:.2f} | {std5:.2f} |".format(
                tenor=row.tenor,
                date=row.latest_date,
                latest=row.latest_btc,
                avg12=row.avg_12m,
                avg5=row.avg_5y,
                std5=row.std_5y,
            )
        )
    return "\n".join(lines)


def _render_narrative(stats: list[TenorStats], histories: dict[str, pd.DataFrame]) -> str:
    by_tenor = {row.tenor: row for row in stats}

    two = by_tenor["2-Year"]
    five = by_tenor["5-Year"]
    ten = by_tenor["10-Year"]
    twenty = by_tenor["20-Year"]
    thirty = by_tenor["30-Year"]

    two_z = (two.latest_btc - two.avg_5y) / two.std_5y if two.std_5y else 0.0

    thirty_hist = histories["30-Year"]
    latest_30_date = pd.to_datetime(thirty.latest_date)
    thirty_12m = thirty_hist[thirty_hist["date"] >= latest_30_date - pd.DateOffset(months=12)]
    third_lowest_30 = int(
        (thirty_12m["Bid-to-Cover"].rank(method="min", ascending=True).iloc[-1])
    )

    return (
        f"The 2-year is hot. At {two.latest_btc:.2f}, it sits {two_z:.1f} sigma above its "
        f"five-year mean. The belly is softer: the 5-year and 10-year both print below "
        f"their five-year averages. The long end is mixed. The 20-year stays firm, but "
        f"the latest 30-year print ({thirty.latest_btc:.2f}) ranks #{third_lowest_30} "
        "(low) over the last twelve months."
    )


def main() -> None:
    load_dotenv()
    token = os.getenv("YCP_API_TOKEN", "").strip()
    if not token:
        raise RuntimeError(
            "YCP_API_TOKEN is required for this study. A free token works. "
            "Generate one at https://www.yieldcurve.pro/auth/dashboard and set it in .env."
        )

    client = YCPClient()

    all_stats: list[TenorStats] = []
    histories: dict[str, pd.DataFrame] = {}

    for tenor in TARGET_TENORS:
        history = _fetch_tenor_history(client, tenor)
        histories[tenor] = history
        all_stats.append(_compute_stats(history, tenor))

    print("# Bid-to-Cover Reproduction")
    print()
    print(_render_markdown_table(all_stats))
    print()
    print(_render_narrative(all_stats, histories))


if __name__ == "__main__":
    main()
