from sqlalchemy import select

from app.models.audit_log import AuditLog


def test_create_project(client, admin_headers):
    response = client.post(
        "/admin/projects",
        json={"name": "Billing", "slug": "billing", "description": "Billing service"},
        headers=admin_headers,
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["slug"] == "billing"
    assert payload["name"] == "Billing"


def test_project_slug_must_be_unique(client, admin_headers):
    payload = {"name": "Billing", "slug": "billing", "description": "Billing service"}

    first = client.post("/admin/projects", json=payload, headers=admin_headers)
    second = client.post("/admin/projects", json=payload, headers=admin_headers)

    assert first.status_code == 201
    assert second.status_code == 409


def test_create_project_writes_audit_log(client, db_session, admin_headers):
    response = client.post(
        "/admin/projects",
        json={"name": "Billing", "slug": "billing", "description": "Billing service"},
        headers=admin_headers,
    )

    assert response.status_code == 201
    audit_logs = db_session.scalars(select(AuditLog)).all()
    assert len(audit_logs) == 1
    assert audit_logs[0].entity_type == "project"
    assert audit_logs[0].entity_id == "billing"
