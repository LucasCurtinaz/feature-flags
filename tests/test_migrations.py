from sqlalchemy import inspect


def test_alembic_migrations_create_expected_tables():
    from app.db.session import engine

    inspector = inspect(engine)
    table_names = set(inspector.get_table_names())

    assert {"projects", "feature_flags", "audit_logs"}.issubset(table_names)
