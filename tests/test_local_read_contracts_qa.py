"""Read-side smoke checks for inspected local-only handlers.
These are HTTP response contract checks, not full CRUD or security proofs.
"""
import pytest

CASES = [
    ('infinity-core/goals', 'goals', list),
    ('infinity-core/decisions', 'events', list),
    ('infinity-core/macros', 'macros', list),
    ('infinity-core/skills', 'skills', list),
    ('infinity-core/privacy', 'events', list),
    ('prime/timeline', 'events', list),
    ('prime/policies', 'rules', list),
    ('prime/goals', 'items', list),
    ('prime/budgets', 'budgets', list),
    ('prime/integrations', 'items', list),
    ('prime/incidents', 'items', list),
    ('titan/profiles', 'items', list),
    ('titan/skills', 'items', list),
    ('titan/experiments', 'items', list),
    ('titan/sessions', 'items', list),
    ('titan/schemas', 'items', list),
    ('titan/widgets', 'items', list),
    ('titan/security/activity', 'items', list),
    ('titan/security/network-log', 'items', list),
    ('titan/wearables/notifications', 'items', list),
    ('horizon/notifications', 'items', list),
    ('horizon/learning', 'sessions', list),
    ('horizon/websites', 'items', list),
    ('horizon/performance', 'items', list),
    ('horizon/timeline', 'horizon_events', list),
    ('horizon/evaluation/history', 'items', list),
    ('nebula/activity', 'events', list),
    ('nebula/missions', 'missions', list),
    ('nebula/communication', 'channels', dict),
    ('cosmos/timeline', 'items', list),
    ('cosmos/approvals', 'items', list),
    ('cosmos/hub', 'tools', list),
    ('cosmos/watches', 'watches', list),
    ('cosmos/collaboration', 'requests', list),
    ('quantum/tasks', 'tasks', list),
    ('quantum/benchmarks', 'runs', list),
    ('quantum/tasks/auto-status', 'tasks', list),
    ('pro/permissions', 'tools', dict),
    ('pro/privacy/history', 'items', list),
    ('pro/sync/status', 'encrypted_snapshot', dict),
    ('pro/quality', 'items', list),
    ('eclipse/timeline', 'events', list),
    ('eclipse/security/lab', 'cases', list),
]

@pytest.mark.parametrize("path,key,kind", CASES, ids=[p for p, _, _ in CASES])
def test_local_read_response(client, path, key, kind):
    response = client.get("/nexus/" + path)
    assert response.status_code == 200, response.text[:300]
    body = response.json()
    assert body["ok"] is True
    assert isinstance(body[key], kind)
    # These handlers were reviewed for local metadata/SQLite access only.
    if path == "infinity-core/privacy":
        assert body["contains_contents"] is False
    elif path == "infinity-core/decisions":
        assert body["content_logged"] is False
    elif path == "pro/privacy/history":
        assert body["metadata_only"] is True
    elif path == "horizon/learning":
        assert body["minutes_total"] == sum(row["minutes"] for row in body["sessions"])
    elif path == "cosmos/collaboration":
        assert body["bridge_active"] is False
    elif path == "quantum/benchmarks":
        assert body["successful_runs"] == sum(row["ok"] for row in body["runs"])
    elif path == "nebula/communication":
        assert body["channels"]["auto_send"] == "not enabled"
