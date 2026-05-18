from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from ycp_client import YCPClient


def main() -> None:
    client = YCPClient(use_sandbox=False)
    payload = client.get("auctions", params={"tenor": "10-Year", "limit": 20})
    print(payload.get("meta", {}))


if __name__ == "__main__":
    main()
