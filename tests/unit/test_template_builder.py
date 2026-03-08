import json
import pytest
from unittest.mock import MagicMock, call, patch

from com.xebialabs.xlrelease.domain import Phase, Release, Task

from release_client.client import ReleaseClient
from release_client.config import ReleaseConfig
from release_client.template_builder import create_template_skeleton


def _make_release_response(template_id="Applications/Release123", title="Test", phases=None):
    """Create a mock response that Release.from_response can parse."""
    data = {
        "id": template_id,
        "type": "xlrelease.Release",
        "title": title,
        "phases": phases or [],
        "status": "TEMPLATE",
    }
    response = MagicMock()
    response.status_code = 200
    response.json.return_value = data
    return response


def _make_phase_response(phase_id="Applications/Release123/Phase1", title="Phase"):
    data = {
        "id": phase_id,
        "type": "xlrelease.Phase",
        "title": title,
        "tasks": [],
    }
    response = MagicMock()
    response.status_code = 200
    response.json.return_value = data
    return response


def _make_task_response(task_id="Applications/Release123/Phase1/Task1", title="Task"):
    data = {
        "id": task_id,
        "type": "xlrelease.Task",
        "title": title,
    }
    response = MagicMock()
    response.status_code = 200
    response.json.return_value = data
    return response


@pytest.mark.unit
class TestCreateTemplate:

    def test_create_template_posts_correct_payload(self):
        config = ReleaseConfig(url="http://localhost:5516", username="admin", password="admin")

        with patch("release_client.client.ReleaseAPIClient") as MockAPI:
            mock_api = MockAPI.return_value
            mock_api.post.return_value = _make_release_response()

            client = ReleaseClient(config)
            client.create_template("My Template")

        mock_api.post.assert_called_once_with(
            "/api/v1/templates",
            json={"title": "My Template", "type": "xlrelease.Release"},
            params={},
        )

    def test_create_template_with_folder_id(self):
        config = ReleaseConfig(url="http://localhost:5516", username="admin", password="admin")

        with patch("release_client.client.ReleaseAPIClient") as MockAPI:
            mock_api = MockAPI.return_value
            mock_api.post.return_value = _make_release_response()

            client = ReleaseClient(config)
            client.create_template("My Template", folder_id="Applications/Folder123")

        mock_api.post.assert_called_once_with(
            "/api/v1/templates",
            json={"title": "My Template", "type": "xlrelease.Release"},
            params={"folderId": "Applications/Folder123"},
        )

    def test_create_template_returns_release(self):
        config = ReleaseConfig(url="http://localhost:5516", username="admin", password="admin")

        with patch("release_client.client.ReleaseAPIClient") as MockAPI:
            mock_api = MockAPI.return_value
            mock_api.post.return_value = _make_release_response(
                template_id="Applications/Release999", title="New Template"
            )

            client = ReleaseClient(config)
            result = client.create_template("New Template")

        assert result.id == "Applications/Release999"
        assert result.title == "New Template"


@pytest.mark.unit
class TestCreateTemplateSkeleton:

    def test_skeleton_creates_phases_and_tasks(self):
        config = ReleaseConfig(url="http://localhost:5516", username="admin", password="admin")

        with patch("release_client.client.ReleaseAPIClient") as MockAPI:
            mock_api = MockAPI.return_value

            # create_template returns a template with no default phases
            mock_api.post.return_value = _make_release_response(
                template_id="Applications/Release100", title="Deploy Pipeline"
            )

            # addPhase returns a phase
            phase_counter = [0]
            def mock_phase_post(url, json=None, params=None):
                phase_counter[0] += 1
                return _make_phase_response(
                    phase_id=f"Applications/Release100/Phase{phase_counter[0]}",
                    title=json.get("title", "Phase"),
                )
            # addTask returns a task
            task_counter = [0]
            def mock_task_post(url, json=None, params=None):
                task_counter[0] += 1
                return _make_task_response(
                    task_id=f"Applications/Release100/Phase1/Task{task_counter[0]}",
                    title=json.get("title", "Task"),
                )

            def route_post(url, json=None, params=None, **kwargs):
                if url == "/api/v1/templates":
                    return _make_release_response(
                        template_id="Applications/Release100", title="Deploy Pipeline"
                    )
                elif "/phase" in url:
                    return mock_phase_post(url, json=json, params=params)
                elif "/tasks" in url:
                    return mock_task_post(url, json=json, params=params)
                raise ValueError(f"Unexpected POST to {url}")

            mock_api.post.side_effect = route_post
            mock_api.delete = MagicMock()

            client = ReleaseClient(config)
            summary = create_template_skeleton(
                client,
                title="Deploy Pipeline",
                phases={
                    "Build": ["Compile", "Run Tests"],
                    "Deploy": ["Deploy to Staging", "Smoke Test"],
                },
            )

        assert summary.template_id == "Applications/Release100"
        assert summary.title == "Deploy Pipeline"
        assert summary.phases == ["Build", "Deploy"]
        assert summary.task_counts == {"Build": 2, "Deploy": 2}
        assert summary.total_tasks == 4

    def test_skeleton_deletes_default_phases(self):
        """When a new template has a default phase, it should be deleted."""
        config = ReleaseConfig(url="http://localhost:5516", username="admin", password="admin")

        default_phase = {
            "id": "Applications/Release100/Phase0",
            "type": "xlrelease.Phase",
            "title": "New Phase",
            "tasks": [],
        }

        with patch("release_client.client.ReleaseAPIClient") as MockAPI:
            mock_api = MockAPI.return_value

            def route_post(url, json=None, params=None, **kwargs):
                if url == "/api/v1/templates":
                    return _make_release_response(
                        template_id="Applications/Release100",
                        title="Test",
                        phases=[default_phase],
                    )
                elif "/phase" in url:
                    return _make_phase_response()
                elif "/tasks" in url:
                    return _make_task_response()
                raise ValueError(f"Unexpected POST to {url}")

            mock_api.post.side_effect = route_post
            mock_api.delete = MagicMock()

            client = ReleaseClient(config)
            create_template_skeleton(
                client,
                title="Test",
                phases={"Phase A": ["Task 1"]},
            )

        # Verify the default phase was deleted
        mock_api.delete.assert_any_call(
            "/api/v1/phases/Applications/Release100/Phase0"
        )

    def test_summary_string_representation(self):
        from release_client.template_builder import TemplateSummary

        summary = TemplateSummary(
            template_id="Applications/Release100",
            title="My Release",
            phases=["Build", "Deploy"],
            task_counts={"Build": 3, "Deploy": 2},
        )
        text = str(summary)
        assert "My Release" in text
        assert "Build" in text
        assert "3 tasks" in text
        assert "2 phases" in text
        assert "5 tasks" in text
