from pathlib import Path
import sys
import os

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ycp_client import YCPClient


def main() -> None:
    has_token = bool(os.getenv("YCP_API_TOKEN", "").strip())
    client = YCPClient(use_sandbox=not has_token)
    payload = client.get("auctions", params={"limit": 5})

    mode = "sandbox (no token detected)" if not has_token else "authenticated"
    print(f"Quickstart mode: {mode}")
    print("Response meta:")
    print(payload.get("meta", {}))
    print("Rate-limit:", payload.get("_rate_limit", {}))

    rows = payload.get("data", [])
    print(f"Rows returned: {len(rows)}")
    for row in rows[:3]:
        print(row)


if __name__ == "__main__":
    main()
