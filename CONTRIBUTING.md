# Contributing to Custom Jev UI

Custom Jev UI is an early-stage open-source project. Contributions that improve its service neutrality, component contracts, safety boundaries, accessibility, documentation, and automated coverage are welcome.

## Before starting

1. Read [CONTEXT.md](./CONTEXT.md) for the project's terminology.
2. Read [PRD.md](./PRD.md) and [TECHNICAL_DESIGN.md](./TECHNICAL_DESIGN.md) for intended behavior and trust boundaries.
3. Check [IMPLEMENTATION_LOG.md](./IMPLEMENTATION_LOG.md) to distinguish implemented behavior from planned work.
4. Open an issue before beginning a large architectural change.

## Development setup

```bash
cp .env.example .env
docker compose up -d --build
```

A TypeSafe API key is required for live Jev planning. Keep it in the ignored `.env` file.

Run the local checks before opening a pull request:

```bash
docker compose run --rm --no-deps planner poetry run pytest -q
docker compose run --rm --no-deps frontend npm run build
```

Changes to the planning or rendering path should also exercise the Playwright workflow described in [README.md](./README.md).

## Design principles

- Jev selects from explicit candidates; it does not generate executable UI code.
- Application code validates plans, operations, parameters, and side effects.
- A mutation requires an explicit user action.
- Unsupported requests remain unsupported; do not substitute related APIs or fabricate data.
- New components declare their accepted data shape, binding behavior, interactions, layout constraints, and accessibility behavior.
- Platform logic remains independent of the included finance demo.
- Secrets, real user data, and private service details do not belong in fixtures, logs, screenshots, or documentation.

## Pull requests

- Create a focused feature or fix branch.
- Keep changes concise and consistent with the existing code.
- Add targeted tests for changed behavior.
- Update `IMPLEMENTATION_LOG.md` when verified product behavior changes.
- Describe what changed, why it changed, how it was tested, and any remaining limitations.
- Do not add generated build output, screenshots containing personal information, or credentials.

By contributing, you agree that your contributions will be licensed under the project's MIT License.
