import os
import pytest
from pathlib import Path
from unittest.mock import patch

from release_client.config import ReleaseConfig


@pytest.mark.unit
class TestReleaseConfig:
    """Tests for config loading priority: env vars > config file > defaults."""

    def test_env_vars_with_token_auth(self):
        env = {
            "RELEASE_URL": "https://release.example.com",
            "RELEASE_TOKEN": "my-secret-token",
        }
        with patch.dict(os.environ, env, clear=False):
            config = ReleaseConfig.from_environment(
                config_file=Path("nonexistent.yaml")
            )

        assert config.url == "https://release.example.com"
        assert config.token == "my-secret-token"
        assert config.uses_token_auth is True
        assert config.username is None
        assert config.password is None

    def test_env_vars_with_basic_auth(self):
        env = {
            "RELEASE_URL": "https://release.example.com",
            "RELEASE_USERNAME": "deploy-user",
            "RELEASE_PASSWORD": "deploy-pass",
        }
        with patch.dict(os.environ, env, clear=False):
            # Remove RELEASE_TOKEN if set
            os.environ.pop("RELEASE_TOKEN", None)
            config = ReleaseConfig.from_environment(
                config_file=Path("nonexistent.yaml")
            )

        assert config.url == "https://release.example.com"
        assert config.username == "deploy-user"
        assert config.password == "deploy-pass"
        assert config.uses_token_auth is False

    def test_env_url_without_credentials_uses_admin_defaults(self):
        env = {"RELEASE_URL": "https://release.example.com"}
        with patch.dict(os.environ, env, clear=False):
            os.environ.pop("RELEASE_TOKEN", None)
            os.environ.pop("RELEASE_USERNAME", None)
            os.environ.pop("RELEASE_PASSWORD", None)
            config = ReleaseConfig.from_environment(
                config_file=Path("nonexistent.yaml")
            )

        assert config.url == "https://release.example.com"
        assert config.username == "admin"
        assert config.password == "admin"

    def test_config_file_fallback(self, tmp_path):
        config_file = tmp_path / "config.yaml"
        config_file.write_text(
            "xl-release:\n"
            "  url: http://my-server:5516\n"
            "  username: fileuser\n"
            "  password: filepass\n"
        )
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("RELEASE_URL", None)
            os.environ.pop("RELEASE_TOKEN", None)
            config = ReleaseConfig.from_environment(config_file=config_file)

        assert config.url == "http://my-server:5516"
        assert config.username == "fileuser"
        assert config.password == "filepass"
        assert config.uses_token_auth is False

    def test_env_vars_take_priority_over_config_file(self, tmp_path):
        config_file = tmp_path / "config.yaml"
        config_file.write_text(
            "xl-release:\n"
            "  url: http://file-server:5516\n"
            "  username: fileuser\n"
            "  password: filepass\n"
        )
        env = {
            "RELEASE_URL": "https://env-server.example.com",
            "RELEASE_TOKEN": "env-token",
        }
        with patch.dict(os.environ, env, clear=False):
            config = ReleaseConfig.from_environment(config_file=config_file)

        # Env vars should win over config file
        assert config.url == "https://env-server.example.com"
        assert config.token == "env-token"

    def test_defaults_when_no_env_no_file(self):
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("RELEASE_URL", None)
            os.environ.pop("RELEASE_TOKEN", None)
            config = ReleaseConfig.from_environment(
                config_file=Path("nonexistent.yaml")
            )

        assert config.url == "http://localhost:5516"
        assert config.username == "admin"
        assert config.password == "admin"
        assert config.uses_token_auth is False

    def test_config_file_with_partial_values(self, tmp_path):
        config_file = tmp_path / "config.yaml"
        config_file.write_text("xl-release:\n  url: http://custom:9999\n")
        with patch.dict(os.environ, {}, clear=False):
            os.environ.pop("RELEASE_URL", None)
            os.environ.pop("RELEASE_TOKEN", None)
            config = ReleaseConfig.from_environment(config_file=config_file)

        assert config.url == "http://custom:9999"
        # Missing fields should get defaults
        assert config.username == "admin"
        assert config.password == "admin"
