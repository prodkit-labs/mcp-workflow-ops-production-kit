# Troubleshooting

## Missing Token

Create a token through `/demo/token` and send it as `Authorization: Bearer`.

## Missing Scope

Check `/workflows` and issue a token with every step scope required by the
workflow.

## Tool Budget Exceeded

Increase `MCP_WORKFLOW_BUDGET_LIMIT` for local testing or reduce replayed steps.

## Empty Incidents

Run a workflow with a missing scope to produce denied trace events.
