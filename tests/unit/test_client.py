import pytest
from unittest.mock import MagicMock, patch

from release_client.client import ReleaseClient
from release_client.config import ReleaseConfig


@pytest.mark.unit
class TestReleaseClientPing:

    def test_ping_success(self):
        config = ReleaseConfig(
            url="http://localhost:5516", username="admin", password="admin"
        )

        mock_response = MagicMock()
        mock_response.status_code = 200

        with patch(
            "release_client.client.ReleaseAPIClient"
        ) as MockAPIClient:
            mock_client = MockAPIClient.return_value
            mock_client.get.return_value = mock_response

            client = ReleaseClient(config)
            result = client.ping()

        assert result["status"] == "ok"
        assert result["url"] == "http://localhost:5516"
        assert result["status_code"] == 200
        mock_client.get.assert_called_once_with("/api/v1/config/system-message")

    def test_ping_connection_error(self):
        import requests

        config = ReleaseConfig(
            url="http://unreachable:5516", username="admin", password="admin"
        )

        with patch(
            "release_client.client.ReleaseAPIClient"
        ) as MockAPIClient:
            mock_client = MockAPIClient.return_value
            mock_client.get.side_effect = requests.ConnectionError("refused")

            client = ReleaseClient(config)
            result = client.ping()

        assert result["status"] == "error"
        assert result["url"] == "http://unreachable:5516"
        assert "Cannot connect" in result["message"]

    def test_ping_other_error(self):
        config = ReleaseConfig(
            url="http://localhost:5516", username="admin", password="admin"
        )

        with patch(
            "release_client.client.ReleaseAPIClient"
        ) as MockAPIClient:
            mock_client = MockAPIClient.return_value
            mock_client.get.side_effect = RuntimeError("something broke")

            client = ReleaseClient(config)
            result = client.ping()

        assert result["status"] == "error"
        assert "something broke" in result["message"]


@pytest.mark.unit
class TestReleaseClientAuth:

    def test_basic_auth_creates_client_with_username_password(self):
        config = ReleaseConfig(
            url="http://localhost:5516", username="myuser", password="mypass"
        )

        with patch(
            "release_client.client.ReleaseAPIClient"
        ) as MockAPIClient:
            ReleaseClient(config)

        MockAPIClient.assert_called_once_with(
            "http://localhost:5516", "myuser", "mypass"
        )

    def test_token_auth_creates_client_with_empty_username(self):
        config = ReleaseConfig(
            url="http://localhost:5516", token="my-token"
        )

        with patch(
            "release_client.client.ReleaseAPIClient"
        ) as MockAPIClient:
            ReleaseClient(config)

        MockAPIClient.assert_called_once_with(
            "http://localhost:5516", "", "my-token"
        )

    def test_default_config_when_none_provided(self):
        mock_config = ReleaseConfig(
            url="http://localhost:5516", username="admin", password="admin"
        )

        with patch(
            "release_client.config.ReleaseConfig.from_environment",
            return_value=mock_config,
        ):
            with patch(
                "release_client.client.ReleaseAPIClient"
            ):
                client = ReleaseClient()

        assert client.config == mock_config
