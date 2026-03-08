# PRD: Digital.ai Release Template Generation

## Overview

Enable AI agents to help consultants create release templates in Digital.ai Release. The workflow has two main steps: (1) gathering and managing input material (documents, URLs, summaries), and (2) sketching out a release process by creating and refining templates directly against the Release REST API.

The input material workflow is handled by the AI agent's native file capabilities -- no special tooling needed.

The template creation workflow needs a **Python client library and CLI** that wraps the Digital.ai Release REST API. This lives in this repo alongside the existing SDK plugin code and uses the `release-api-client-python` library as its foundation.

## Why

Consultants spend significant time manually translating process documentation into Digital.ai Release templates. An AI agent that can read source material and directly create/refine templates in Release would dramatically reduce this effort. The agent needs programmatic access to the Release API to do this.

## Goals

- Provide a Python client and CLI that allows an AI agent (or a human) to create and iteratively refine release templates (phases, tasks, task properties) in a running Digital.ai Release instance
- Build on the existing `release-api-client-python` library rather than reimplementing API wrappers
- Authenticate to Digital.ai Release via environment variables or config file fallback
- Fail fast with clear error messages when the Release server is unavailable

## Non-Goals (Out of Scope)

- MCP server -- we may add this later as a thin wrapper, but the core functionality is a library/CLI
- Document storage tools -- the AI agent can read/write files natively
- URL fetching tools -- the AI agent has web access natively
- Step 3 (Add stakeholders & sign-offs) and Step 4 (Automate using scripts and integrations) from the generate-template guide
- Gates, variables, and triggers on templates
- Jira or Confluence integration
- Custom Release plugin development

## Quality Gates

These commands must pass for every user story:
- `uv run pytest` - All tests pass

## Architecture Decision: CLI over MCP

The original PRD proposed an MCP server. After analysis, a CLI/library approach is better because:

1. **MCP adds indirection without value** for a specialized workflow where the agent knows exactly what tools it needs.
2. **A CLI is useful to humans and agents alike** -- no MCP client required.
3. **The `release-api-client-python` library already exists** with Pydantic models and API wrappers. A CLI layer on top is straightforward.
4. **Easier to test and iterate** -- invoke from the shell, no MCP client needed.
5. **Document management tools are redundant** -- AI agents can already read/write files.

MCP can be added later as a thin wrapper over the CLI/library if needed.

## User Stories

### US-001: Release Client Configuration

**Description:** As a developer, I want a configuration system that reads Release server connection details so that all tools share consistent authentication.

**Acceptance Criteria:**
- [ ] A configuration module reads `RELEASE_URL` and `RELEASE_TOKEN` from environment variables
- [ ] If env vars are not set, it falls back to reading `.xebialabs/config.yaml` for `url`, `username`, and `password`
- [ ] Default dev-environment credentials are `admin`/`admin` at `http://localhost:5516`
- [ ] A `ping` command verifies the Release server is reachable and returns connection status
- [ ] If the Release server is unreachable, a clear error message is returned (fail fast)
- [ ] A unit test verifies config loading priority (env vars over config file)

### US-002: Create Template Skeleton

**Description:** As a consultant, I want to create a new release template with phases and tasks from a structured plan so that the initial template structure is created in Digital.ai Release in one step.

**Acceptance Criteria:**
- [ ] A `create_template` function/command accepts a template title and a list of phases, where each phase has a name and a list of task names
- [ ] The function creates a new release template in Digital.ai Release via the REST API (`POST /api/v1/templates`)
- [ ] Each phase is created with the given name
- [ ] Each task is created as a manual task (`xlrelease.Task`) within its phase
- [ ] Returns the template ID and a summary of what was created
- [ ] An integration test verifies template creation against a running Release server (marked with `@pytest.mark.integration`)
- [ ] A unit test verifies the correct API payloads are constructed (using mocked HTTP)

### US-003: Template Overview

**Description:** As a consultant, I want to get a complete overview of a template so that I can review the full structure at any point during the refinement process.

**Acceptance Criteria:**
- [ ] A `get_template` function/command accepts a template ID and returns the full template structure: all phases with their tasks
- [ ] A `list_templates` function/command returns all templates with their IDs and titles
- [ ] Output is formatted as a readable hierarchy (phases -> tasks with properties)

### US-004: Refine Phases

**Description:** As a consultant, I want to add, rename, and delete phases in an existing template so that I can iteratively refine the release process structure.

**Acceptance Criteria:**
- [ ] `add_phase` accepts a template ID, phase name, and optional position
- [ ] `rename_phase` updates a phase name
- [ ] `delete_phase` removes a phase
- [ ] All operations return confirmation of what was done

### US-005: Refine Tasks

**Description:** As a consultant, I want to add, update, and delete tasks within phases so that I can iteratively refine the details of each phase.

**Acceptance Criteria:**
- [ ] `add_task` accepts a phase ID, task title, and optional description
- [ ] `update_task` accepts a task ID and updates title, description, or both
- [ ] `delete_task` removes a task
- [ ] All operations return confirmation of what was done

### US-006: Task Properties

**Description:** As a consultant, I want to set task properties like assignees and preconditions so that the template captures responsibilities and prerequisites.

**Acceptance Criteria:**
- [ ] `set_task_assignee` sets the task's owner
- [ ] `set_task_precondition` sets the task's precondition text
- [ ] `get_task_details` returns all task properties

## Release API Endpoints

Endpoints needed for this project, mapped to `release-api-client-python` coverage:

### Already implemented in client library:
| Operation | Endpoint | Client method |
|---|---|---|
| Get template | `GET /api/v1/templates/{id}` | `TemplateApi.getTemplate()` |
| Copy template | `POST /api/v1/templates/{id}/copy` | `TemplateApi.copyTemplate()` |
| Get phase | `GET /api/v1/phases/{id}` | `PhaseApi.getPhase()` |
| Update phase | `PUT /api/v1/phases/{id}` | `PhaseApi.updatePhase()` |
| Add phase | `POST /api/v1/phases/{releaseId}/phase` | `PhaseApi.addPhase()` |
| Delete phase | `DELETE /api/v1/phases/{id}` | `PhaseApi.deletePhase()` |
| Get task | `GET /api/v1/tasks/{id}` | `TaskApi.getTask()` |
| Add task to phase | `POST /api/v1/tasks/{containerId}/tasks` | `TaskApi.addTask()` |
| Delete task | `DELETE /api/v1/tasks/{id}` | `TaskApi.delete()` |

### Need to add to client library:
| Operation | Endpoint | Priority |
|---|---|---|
| Create template | `POST /api/v1/templates` | Must have |
| Update task | `PUT /api/v1/tasks/{id}` | Must have |
| List templates | `GET /api/v1/templates` | Should have |
| Delete template | `DELETE /api/v1/templates/{id}` | Should have |

## Technical Considerations

- **Foundation:** Build on `release-api-client-python` (git dependency already added to `pyproject.toml`)
- **HTTP Client:** Uses `digitalai-release-sdk`'s `ReleaseAPIClient` for authenticated HTTP calls
- **Config Fallback:** `.xebialabs/config.yaml` already exists with `xl-release.url`, `xl-release.username`, `xl-release.password`
- **Testing:** Unit tests mock HTTP calls; integration tests marked with `@pytest.mark.integration` require a running Release server via `dev-environment/docker-compose.yaml`
- **Dev server:** Release runs at `localhost:5516` with `admin/admin` credentials (port 5516, not 4516)
