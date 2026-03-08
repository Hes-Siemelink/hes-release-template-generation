import os
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

import yaml


@dataclass
class ReleaseConfig:
    url: str
    username: Optional[str] = None
    password: Optional[str] = None
    token: Optional[str] = None

    @property
    def uses_token_auth(self) -> bool:
        return self.token is not None

    @staticmethod
    def from_environment(
        config_file: Path = Path(".xebialabs/config.yaml"),
    ) -> "ReleaseConfig":
        url = os.environ.get("RELEASE_URL")
        token = os.environ.get("RELEASE_TOKEN")

        if url and token:
            return ReleaseConfig(url=url, token=token)

        if url:
            username = os.environ.get("RELEASE_USERNAME", "admin")
            password = os.environ.get("RELEASE_PASSWORD", "admin")
            return ReleaseConfig(url=url, username=username, password=password)

        return ReleaseConfig._from_config_file(config_file)

    @staticmethod
    def _from_config_file(config_file: Path) -> "ReleaseConfig":
        if not config_file.exists():
            return ReleaseConfig(
                url="http://localhost:5516", username="admin", password="admin"
            )

        with open(config_file) as f:
            data = yaml.safe_load(f)

        release_config = data.get("xl-release", {})
        return ReleaseConfig(
            url=release_config.get("url", "http://localhost:5516"),
            username=release_config.get("username", "admin"),
            password=release_config.get("password", "admin"),
        )
