# Toolshop QA Automation

The project demonstrates API and UI test automation for Practice Software Testing (Toolshop). See [README](README.md) for setup and test commands and [ROADMAP](docs/ROADMAP.md) for planned milestones.

## Architecture

- Keep reusable code under `src/toolshop_qa/` and pytest tests under `tests/`.
- Keep settings, HTTP transport, resource clients, Pydantic response models, and test-data factories separate. Add a factory when a scenario needs generated data.
- Inject a `requests.Session` into API clients through the transport. Give each test an isolated session and close it in fixture teardown.
- Use explicit connect and read timeouts. Return the original `Response` and assert the expected status before validating its body.

## Test quality and diagnostics

- Derive routes, status codes, and schemas from Toolshop's public API documentation. Choose existing IDs from documented read endpoints.
- Keep scenarios independent and avoid fixed IDs, prices, names, or counts from the shared catalog. Check relevant behavior as well as status and response shape.
- Use `pytest.skip` for explicitly optional data prerequisites. Fail when a required contract or a guaranteed fixture precondition is violated.
- Preserve test failure exit codes and document discrepancies against the contract. State what was verified on the live stand and what was checked offline.

## Environments and safety

- Keep runs against the public stand sequential, limited, and read-only. The public suite currently uses GET. Any other public method requires explicit agreement and must be read-only.
- Run mutation, destructive, load, and parallel verification only on an explicitly authorized isolated environment with controlled data. Use that environment for scenarios that need test accounts or privileged access.
- Keep TLS certificate verification enabled. Treat network and TLS errors as execution failures with their original cause.
- Keep credentials, cookies, tokens, full payloads, and response bodies out of logs and Allure. Use fixed step titles and ignore local artifacts and environment files.
- Keep secrets, personal data, and machine-specific absolute paths out of shared documentation and Git.

## Repository and Git

- Keep changes within this project.
- Preserve the original template's attribution. Inspect the diff and Git index before committing. Keep credentials, local tools, virtual environments, caches, and reports out of tracked files.
- Publish, push, or create a remote only after explicit approval.

## Milestone scope

- The current suites cover read-only API and UI scenarios. See README for the coverage and execution limits.
