# End-to-end tests

Run `sdk_scenario.py` separately against a trusted test deployment with a workspace
API key. Use matching engine image and fixture revisions. The scenarios cover

- extension discovery
- the Guardrail lifecycle, and attaching guardrails to Agents and Sessions
- Model Price reads
- Environment, Trigger, File and Session lifecycle calls
- deterministic execution with SSE replay
- rejection of hosted extension calls when the deployment does not serve that API group

The deployment stores files in RustFS, an S3-compatible object store deployed from
`object-store.yaml`.

Session cleanup uses `POST /v1/sessions/{id}/archive` and verifies the returned Session ID
and `archived_at`. It does not call DELETE.

Hosted extension APIs remain part of the SDK and are covered by mocked tests in
`tests/api_resources/cloud/`; this suite does not deploy a hosted service.

## Running locally

Set `ORCA_BASE_URL` and `ORCA_E2E_API_KEY` in your local environment. For a deployment
with the deterministic fixture, set `ORCA_E2E_EXPECT_EXECUTION=true`. From the repository
root, run `uv run python tests/e2e/sdk_scenario.py`. Keep credentials and logs private.
Public CI runs lint, unit tests and distribution checks without a live deployment.
