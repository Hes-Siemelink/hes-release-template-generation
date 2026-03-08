import pytest

from release_client.client import ReleaseClient
from release_client.config import ReleaseConfig


@pytest.mark.integration
class TestReleaseClientPingIntegration:

    def test_ping_against_running_server(self):
        config = ReleaseConfig(
            url="http://localhost:5516", username="admin", password="admin"
        )
        client = ReleaseClient(config)
        result = client.ping()

        assert result["status"] == "ok"
        assert result["url"] == "http://localhost:5516"
        assert result["status_code"] == 200

    def test_ping_against_unreachable_server(self):
        config = ReleaseConfig(
            url="http://localhost:19999", username="admin", password="admin"
        )
        client = ReleaseClient(config)
        result = client.ping()

        assert result["status"] == "error"
        assert "Cannot connect" in result["message"]
