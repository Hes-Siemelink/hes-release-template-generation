import pytest

from release_client.client import ReleaseClient
from release_client.config import ReleaseConfig
from release_client.template_builder import create_template_skeleton


@pytest.fixture
def client():
    config = ReleaseConfig(
        url="http://localhost:5516", username="admin", password="admin"
    )
    return ReleaseClient(config)


@pytest.mark.integration
class TestCreateTemplateSkeleton:

    def test_create_and_verify_template(self, client):
        summary = create_template_skeleton(
            client,
            title="Integration Test Template",
            phases={
                "Build": ["Compile Code", "Run Unit Tests"],
                "Test": ["Integration Tests", "Performance Tests"],
                "Deploy": ["Deploy to Staging"],
            },
        )

        assert summary.title == "Integration Test Template"
        assert summary.phases == ["Build", "Test", "Deploy"]
        assert summary.task_counts == {"Build": 2, "Test": 2, "Deploy": 1}
        assert summary.total_tasks == 5

        # Verify by fetching the template back from the server
        template = client.template_api.getTemplate(summary.template_id)
        assert template.title == "Integration Test Template"
        assert len(template.phases) == 3
        assert template.phases[0].title == "Build"
        assert template.phases[1].title == "Test"
        assert template.phases[2].title == "Deploy"

        # Verify tasks within phases
        assert len(template.phases[0].tasks) == 2
        assert template.phases[0].tasks[0].title == "Compile Code"
        assert template.phases[0].tasks[1].title == "Run Unit Tests"
        assert len(template.phases[1].tasks) == 2
        assert len(template.phases[2].tasks) == 1
        assert template.phases[2].tasks[0].title == "Deploy to Staging"

        # Cleanup
        client.template_api.deleteTemplate(summary.template_id)
