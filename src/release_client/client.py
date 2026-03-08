from typing import Optional

import requests
from digitalai.release.release_api_client import ReleaseAPIClient

from com.xebialabs.xlrelease.api.v1.phase_api import PhaseApi
from com.xebialabs.xlrelease.api.v1.task_api import TaskApi
from com.xebialabs.xlrelease.api.v1.template_api import TemplateApi
from com.xebialabs.xlrelease.api.v1.folder_api import FolderApi
from com.xebialabs.xlrelease.domain import Release

from .config import ReleaseConfig


class ReleaseClient:
    """Convenience wrapper that creates an authenticated API client from config."""

    def __init__(self, config: ReleaseConfig | None = None):
        if config is None:
            config = ReleaseConfig.from_environment()
        self.config = config
        self._api_client = self._create_api_client()

    def _create_api_client(self) -> ReleaseAPIClient:
        if self.config.uses_token_auth:
            # Token auth: pass token as password, empty username
            return ReleaseAPIClient(self.config.url, "", self.config.token)
        return ReleaseAPIClient(
            self.config.url, self.config.username, self.config.password
        )

    @property
    def template_api(self) -> TemplateApi:
        return TemplateApi(self._api_client)

    @property
    def phase_api(self) -> PhaseApi:
        return PhaseApi(self._api_client)

    @property
    def task_api(self) -> TaskApi:
        return TaskApi(self._api_client)

    @property
    def folder_api(self) -> FolderApi:
        return FolderApi(self._api_client)

    def create_template(
        self, title: str, folder_id: Optional[str] = None
    ) -> Release:
        """Create an empty release template via POST /api/v1/templates.

        This endpoint is not yet in the release-api-client-python library.
        """
        payload = {"title": title, "type": "xlrelease.Release"}
        params = {}
        if folder_id:
            params["folderId"] = folder_id
        response = self._api_client.post(
            "/api/v1/templates", json=payload, params=params
        )
        return Release.from_response(response)

    def delete_template(self, template_id: str) -> None:
        """Delete a template by ID."""
        self._api_client.delete(f"/api/v1/templates/{template_id}")

    def ping(self) -> dict:
        """Check if the Release server is reachable. Returns status dict."""
        try:
            response = self._api_client.get("/api/v1/config/system-message")
            return {
                "status": "ok",
                "url": self.config.url,
                "status_code": response.status_code,
            }
        except requests.ConnectionError:
            return {
                "status": "error",
                "url": self.config.url,
                "message": f"Cannot connect to Release server at {self.config.url}",
            }
        except Exception as e:
            return {
                "status": "error",
                "url": self.config.url,
                "message": str(e),
            }
