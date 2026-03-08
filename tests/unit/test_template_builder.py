import pytest

from release_client.template_builder import TemplateSummary


@pytest.mark.unit
class TestTemplateSummary:

    def test_summary_string_representation(self):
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
