from sqlalchemy import select

from app.models.audit_log import AuditLog


def create_project(client, admin_headers, slug="billing"):
    response = client.post(
        "/admin/projects",
        json={"name": "Billing", "slug": slug, "description": "Billing service"},
        headers=admin_headers,
    )
    assert response.status_code == 201


def test_create_flag(client, admin_headers):
    create_project(client, admin_headers)

    response = client.post(
        "/admin/flags",
        json={
            "project": "billing",
            "key": "new_checkout",
            "name": "New checkout",
            "description": "Enables the new checkout flow",
            "states": {"dev": True, "staging": False, "prd": False},
        },
        headers=admin_headers,
    )

    assert response.status_code == 201
    payload = response.json()
    assert payload["key"] == "new_checkout"
    assert payload["states"] == {"dev": True, "staging": False, "prd": False}


def test_flag_key_must_be_unique_per_project(client, admin_headers):
    create_project(client, admin_headers)
    payload = {
        "project": "billing",
        "key": "new_checkout",
        "name": "New checkout",
        "description": "Enables the new checkout flow",
        "states": {"dev": True, "staging": False, "prd": False},
    }

    first = client.post("/admin/flags", json=payload, headers=admin_headers)
    second = client.post("/admin/flags", json=payload, headers=admin_headers)

    assert first.status_code == 201
    assert second.status_code == 409


def test_update_flag_changes_all_environment_states(client, admin_headers):
    create_project(client, admin_headers)
    create_response = client.post(
        "/admin/flags",
        json={
            "project": "billing",
            "key": "new_checkout",
            "name": "New checkout",
            "description": "Enables the new checkout flow",
            "states": {"dev": True, "staging": False, "prd": False},
        },
        headers=admin_headers,
    )
    assert create_response.status_code == 201

    update_response = client.put(
        "/admin/flags/new_checkout",
        params={"project": "billing"},
        json={
            "name": "New checkout v2",
            "description": "Updated",
            "states": {"dev": False, "staging": True, "prd": True},
            "is_archived": False,
        },
        headers=admin_headers,
    )

    assert update_response.status_code == 200
    payload = update_response.json()
    assert payload["name"] == "New checkout v2"
    assert payload["states"] == {"dev": False, "staging": True, "prd": True}


def test_public_flags_return_only_requested_project_and_environment(client, admin_headers):
    create_project(client, admin_headers, slug="billing")
    create_project(client, admin_headers, slug="catalog")

    client.post(
        "/admin/flags",
        json={
            "project": "billing",
            "key": "new_checkout",
            "name": "New checkout",
            "description": "Enables the new checkout flow",
            "states": {"dev": True, "staging": False, "prd": True},
        },
        headers=admin_headers,
    )
    client.post(
        "/admin/flags",
        json={
            "project": "catalog",
            "key": "new_search",
            "name": "New search",
            "description": "Enables the new search flow",
            "states": {"dev": False, "staging": True, "prd": False},
        },
        headers=admin_headers,
    )

    response = client.get("/flags", params={"project": "billing", "environment": "prd"})

    assert response.status_code == 200
    assert response.json() == {
        "project": "billing",
        "environment": "prd",
        "flags": {"new_checkout": True},
    }


def test_archived_flags_do_not_appear_in_public_endpoint(client, admin_headers):
    create_project(client, admin_headers)
    client.post(
        "/admin/flags",
        json={
            "project": "billing",
            "key": "new_checkout",
            "name": "New checkout",
            "description": "Enables the new checkout flow",
            "states": {"dev": True, "staging": True, "prd": True},
        },
        headers=admin_headers,
    )

    archive_response = client.put(
        "/admin/flags/new_checkout",
        params={"project": "billing"},
        json={
            "name": "New checkout",
            "description": "Enables the new checkout flow",
            "states": {"dev": True, "staging": True, "prd": True},
            "is_archived": True,
        },
        headers=admin_headers,
    )
    assert archive_response.status_code == 200

    response = client.get("/flags", params={"project": "billing", "environment": "prd"})

    assert response.status_code == 200
    assert response.json()["flags"] == {}


def test_admin_authentication_is_required(client):
    response = client.get("/admin/projects")

    assert response.status_code == 401


def test_flag_operations_write_audit_logs(client, db_session, admin_headers):
    create_project(client, admin_headers)

    create_response = client.post(
        "/admin/flags",
        json={
            "project": "billing",
            "key": "new_checkout",
            "name": "New checkout",
            "description": "Enables the new checkout flow",
            "states": {"dev": True, "staging": False, "prd": False},
        },
        headers=admin_headers,
    )
    assert create_response.status_code == 201

    update_response = client.put(
        "/admin/flags/new_checkout",
        params={"project": "billing"},
        json={
            "name": "New checkout v2",
            "description": "Updated",
            "states": {"dev": False, "staging": True, "prd": True},
            "is_archived": False,
        },
        headers=admin_headers,
    )
    assert update_response.status_code == 200

    audit_logs = db_session.scalars(
        select(AuditLog).where(AuditLog.entity_type == "feature_flag").order_by(AuditLog.id)
    ).all()
    assert len(audit_logs) == 2
    assert [log.action for log in audit_logs] == ["created", "updated"]
