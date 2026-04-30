import secrets
from datetime import datetime
from sqlalchemy.orm import Session

from . import models


def get_api_key(db: Session, key: str):
    return db.query(models.ApiKey).filter(models.ApiKey.key == key).first()


def get_api_key_by_id(db: Session, key_id: int):
    return db.query(models.ApiKey).filter(models.ApiKey.id == key_id).first()


def list_api_keys(db: Session):
    return db.query(models.ApiKey).order_by(models.ApiKey.created_at.desc()).all()


def update_api_key(db: Session, key_id: int, quota: int | None = None, enabled: bool | None = None):
    api_key = get_api_key_by_id(db, key_id)
    if not api_key:
        return None
    if quota is not None:
        api_key.quota = quota
    if enabled is not None:
        api_key.enabled = enabled
    db.add(api_key)
    db.commit()
    db.refresh(api_key)
    return api_key


def create_api_key(db: Session, owner: str | None = None, quota: int | None = None, default_quota: int = 5):
    token = secrets.token_urlsafe(32)
    key = models.ApiKey(
        key=token,
        owner=owner,
        quota=quota if quota is not None else default_quota,
        enabled=True,
        created_at=datetime.utcnow(),
    )
    db.add(key)
    db.commit()
    db.refresh(key)
    return key


def decrement_quota(db: Session, api_key: models.ApiKey, amount: int = 1):
    if api_key.quota < amount:
        return False
    api_key.quota -= amount
    db.add(api_key)
    db.commit()
    db.refresh(api_key)
    return True


def log_usage(db: Session, api_key_id: int, endpoint: str, success: bool = True, details: str | None = None):
    entry = models.UsageLog(
        api_key_id=api_key_id,
        endpoint=endpoint,
        success=success,
        details=details,
        created_at=datetime.utcnow(),
    )
    db.add(entry)
    db.commit()
    return entry
