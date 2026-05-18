from ycp_client import YCPClient


def test_sandbox_auctions_returns_dict() -> None:
    client = YCPClient(use_sandbox=True)
    payload = client.get("auctions", params={"limit": 1})

    assert isinstance(payload, dict)
    assert "data" in payload
