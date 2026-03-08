from dataclasses import dataclass, field

from com.xebialabs.xlrelease.domain import Phase, Release, Task

from .client import ReleaseClient


@dataclass
class TemplateSummary:
    """Summary of a created template skeleton."""

    template_id: str
    title: str
    phases: list[str]
    task_counts: dict[str, int] = field(default_factory=dict)

    @property
    def total_tasks(self) -> int:
        return sum(self.task_counts.values())

    def __str__(self) -> str:
        lines = [f"Template '{self.title}' ({self.template_id})"]
        for phase_name in self.phases:
            count = self.task_counts.get(phase_name, 0)
            lines.append(f"  Phase '{phase_name}': {count} tasks")
        lines.append(f"  Total: {len(self.phases)} phases, {self.total_tasks} tasks")
        return "\n".join(lines)


def create_template_skeleton(
    client: ReleaseClient,
    title: str,
    phases: dict[str, list[str]],
    folder_id: str | None = None,
) -> TemplateSummary:
    """Create a release template with phases and tasks in one step.

    Args:
        client: Authenticated ReleaseClient
        title: Template title
        phases: Ordered dict mapping phase names to lists of task names
        folder_id: Optional folder ID to create the template in

    Returns:
        TemplateSummary with template ID and what was created
    """
    template = client.template_api.createTemplate(
        Release(title=title), folderId=folder_id
    )

    # New templates come with a default "New Phase" -- delete it
    _delete_default_phases(client, template)

    task_counts = {}
    for phase_name, task_names in phases.items():
        phase = client.phase_api.addPhase(template.id, Phase(title=phase_name))
        for task_name in task_names:
            client.phase_api.addTask(phase.id, Task(title=task_name))
        task_counts[phase_name] = len(task_names)

    return TemplateSummary(
        template_id=template.id,
        title=title,
        phases=list(phases.keys()),
        task_counts=task_counts,
    )


def _delete_default_phases(client: ReleaseClient, template: Release) -> None:
    """Delete the default phase(s) that come with a new template."""
    for phase in template.phases:
        client.phase_api.deletePhase(phase.id)
