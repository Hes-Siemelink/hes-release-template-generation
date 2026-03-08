# Agent Instructions

## Project Overview

This is a Digital.ai Release container plugin template project with a Python client library for creating and refining release templates. The project has two parts:

1. **Container plugin** (`src/`) -- SDK-based container tasks that run inside Digital.ai Release
2. **Template generation** -- Python client/CLI that wraps the Release REST API to create and refine templates, building on the `release-api-client-python` library

## Build and Development Commands

```bash
uv run pytest                              # Run all tests
uv run pytest -m unit                      # Unit tests only
uv run pytest -m integration               # Integration tests (needs running Release server)
uv run pytest tests/unit/test_hello.py     # Single test file
```

### Dev environment

```bash
docker compose -f dev-environment/docker-compose.yaml up -d    # Start Release server
docker compose -f dev-environment/docker-compose.yaml down      # Stop Release server
```

Release server runs at `http://localhost:5516` with credentials `admin`/`admin`.

### Build and deploy plugin

```bash
./build.sh                    # Build plugin zip
./build.sh --upload           # Build and upload to Release server
```

## Architecture

### Container plugin (`src/`)

- `src/hello.py` -- Simple greeter task
- `src/sample_release_api_task.py` -- Example Release API task using SDK's `get_release_api_client()`
- `src/sample_server_task.py` -- Example third-party server task
- `src/test_connection.py` -- Connection test task

### Dependencies

- `digitalai-release-sdk` -- Official SDK for container task development
- `release-api-client-python` -- Python client library wrapping Release REST API (git dependency)
  - Provides: `ReleaseApi`, `PhaseApi`, `TaskApi`, `TemplateApi`, `FolderApi`
  - Domain models: `Release`, `Phase`, `Task`, `Folder` (Pydantic v2)
  - Package namespace: `com.xebialabs.xlrelease`

### Configuration

- `.xebialabs/config.yaml` -- Release server connection (url, username, password)
- `project.properties` -- Plugin name, version, registry config
- `dev-environment/.env` -- Docker compose environment

## Issue Tracking with bd (beads)

This project uses **bd** (beads) for ALL issue tracking. Run `bd onboard` to get started.

### Quick Reference

```bash
bd ready              # Find available work
bd show <id>          # View issue details
bd update <id> --claim  # Claim work atomically
bd close <id>         # Complete work
bd list               # List all issues
bd sync               # Sync with git
```

### Workflow for AI Agents

1. **Check ready work**: `bd ready` shows unblocked issues
2. **Claim your task**: `bd update <id> --claim`
3. **Work on it**: Implement, test, document
4. **Discover new work?** Create linked issue:
   - `bd create "Found bug" --description="Details" -p 1 --deps discovered-from:<parent-id>`
5. **Complete**: `bd close <id> --reason "Done"`

### Important Rules

- Use bd for ALL task tracking
- Always use `--json` flag for programmatic use
- Link discovered work with `discovered-from` dependencies
- Check `bd ready` before asking "what should I work on?"
- Do NOT create markdown TODO lists or use external issue trackers

## Non-Interactive Shell Commands

**ALWAYS use non-interactive flags** with file operations to avoid hanging on confirmation prompts.

```bash
cp -f source dest           # NOT: cp source dest
mv -f source dest           # NOT: mv source dest
rm -f file                  # NOT: rm file
rm -rf directory            # NOT: rm -r directory
```

## Git Commit Rules

When committing changes to the project, follow these rules:

- **Always ask for confirmation before committing.** Do not commit autonomously.
- Use: `git commit -m "Summary" -m "content"`
- Summary:
    - Must not exceed 70 characters.
    - Write the summary as a user-focused release note item, describing the functional change or improvement from the
      perspective of a non-developer stakeholder.
    - If a new feature is added, start the summary with the 💫 emoji. The 💫 entries tell the story at a glance.
    - Avoid technical or code-centric language in the summary; save those details for the content/body.
    - For non-functional updates (refactoring, documentation, etc.), do not use any emoji.
    - For bug fixes, use exactly: `Bug fix` as the summary.
    - For invasive code structure changes without functional updates, use exactly: `Refactoring` as the summary.
    - For documentation updates, use exactly: `Documentation` as the summary.
    - For code cleanups (removing unused code, imports, fixing linter warnings, etc. without invasive refactoring), use
      exactly: `Code Cleanup` as the summary.
    - For updates to AI agent context, project meta files (such as AGENTS.md or similar), use exactly: `AI Context` as
      the summary. Do not mix these with other changes.
- Content:
    - Each bullet or paragraph must be a separate `-m` argument.
    - Do not use backticks (`) in commit messages.
    - Do not mention test status unless there are failing tests requiring attention.
    - If the code was generated by LLM, you may add the name of the agent in the content.

## Landing the Plane (Session Completion)

**When ending a work session**, you MUST complete ALL steps below. Work is NOT complete until `git push` succeeds.

1. **File issues for remaining work** - Create issues in bd for anything that needs follow-up
2. **Run quality gates** (if code changed) - `uv run pytest`
3. **Update issue status** - Close finished work, update in-progress items
4. **PUSH TO REMOTE** - This is MANDATORY:
   ```bash
   git pull --rebase
   bd sync
   git push
   git status  # MUST show "up to date with origin"
   ```
5. **Verify** - All changes committed AND pushed

**CRITICAL RULES:**
- Work is NOT complete until `git push` succeeds
- NEVER stop before pushing - that leaves work stranded locally
- NEVER say "ready to push when you are" - YOU must push
- If push fails, resolve and retry until it succeeds

## Coding Conventions

- **Sparse commenting:** Most code should be self-explanatory. Use comments only for TODOs, non-obvious business logic, and API documentation when purpose is unclear.
- **Good encapsulation:** Encapsulate logic within appropriate classes and provide utility functions to reduce client code complexity.
- **Testing:** Unit tests mock HTTP calls; integration tests marked with `@pytest.mark.integration` require a running Release server.
