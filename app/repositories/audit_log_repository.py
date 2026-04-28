from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


class AuditLogRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, *, entity_type: str, entity_id: str, action: str, metadata_json: dict) -> AuditLog:
        audit_log = AuditLog(
            entity_type=entity_type,
            entity_id=entity_id,
            action=action,
            metadata_json=metadata_json,
        )
        self.session.add(audit_log)
        self.session.flush()
        return audit_log
