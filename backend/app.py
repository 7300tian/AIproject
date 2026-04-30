from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import crud, models, ocr
from .config import settings
from .database import get_db, init_db
from .parse_resume import parse_resume_file
from .schemas import (
    ApiKeyCreateRequest,
    ApiKeyCreateResponse,
    ApiKeyItem,
    ApiKeyStatus,
    ApiKeyUpdateRequest,
    GenerateResumeRequest,
    ParseResumeResponse,
    ResumeResponse,
)
from .ai import generate_resume_text

app = FastAPI(
    title="AI Resume Generator API",
    description="后端 API，用于管理 API Key、配额以及生成定制简历。",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


def require_admin_token(x_admin_token: str = Header(...)):
    if x_admin_token != settings.admin_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid admin token")
    return True


def require_api_key(x_api_key: str = Header(...), db: Session = Depends(get_db)):
    api_key = crud.get_api_key(db, x_api_key)
    if not api_key or not api_key.enabled:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or disabled API key")
    if api_key.quota <= 0:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Quota exhausted")
    return api_key


@app.post("/admin/api-keys", response_model=ApiKeyCreateResponse, tags=["admin"])
def create_api_key(request: ApiKeyCreateRequest, authorized: bool = Depends(require_admin_token), db: Session = Depends(get_db)):
    quota = request.quota if request.quota is not None else settings.default_quota
    api_key = crud.create_api_key(db, owner=request.owner, quota=quota, default_quota=settings.default_quota)
    return ApiKeyCreateResponse(
        key=api_key.key,
        owner=api_key.owner,
        quota=api_key.quota,
        enabled=api_key.enabled,
        expires_at=api_key.expires_at,
    )


@app.get("/admin/api-keys", response_model=list[ApiKeyItem], tags=["admin"])
def list_api_keys(authorized: bool = Depends(require_admin_token), db: Session = Depends(get_db)):
    keys = crud.list_api_keys(db)
    return [
        ApiKeyItem(
            id=item.id,
            key=item.key,
            owner=item.owner,
            quota=item.quota,
            enabled=item.enabled,
            created_at=item.created_at,
            expires_at=item.expires_at,
        )
        for item in keys
    ]


@app.patch("/admin/api-keys/{key_id}", response_model=ApiKeyItem, tags=["admin"])
def patch_api_key(key_id: int, request: ApiKeyUpdateRequest, authorized: bool = Depends(require_admin_token), db: Session = Depends(get_db)):
    api_key = crud.update_api_key(db, key_id=key_id, quota=request.quota, enabled=request.enabled)
    if not api_key:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="API key not found")
    return ApiKeyItem(
        id=api_key.id,
        key=api_key.key,
        owner=api_key.owner,
        quota=api_key.quota,
        enabled=api_key.enabled,
        created_at=api_key.created_at,
        expires_at=api_key.expires_at,
    )


@app.get("/api/v1/quota", response_model=ApiKeyStatus, tags=["usage"])
def get_quota_status(api_key=Depends(require_api_key)):
    return ApiKeyStatus(owner=api_key.owner, quota=api_key.quota, enabled=api_key.enabled, expires_at=api_key.expires_at)


@app.post("/api/v1/generate-resume", response_model=ResumeResponse, tags=["resume"])
def generate_resume(request: GenerateResumeRequest, api_key=Depends(require_api_key), db: Session = Depends(get_db)):
    try:
        result = generate_resume_text(request)
        if not crud.decrement_quota(db, api_key, amount=1):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Quota exhausted")
        crud.log_usage(db, api_key.id, "/api/v1/generate-resume", success=True, details="Resume generated")
        return result
    except Exception as exc:
        crud.log_usage(db, api_key.id, "/api/v1/generate-resume", success=False, details=str(exc))
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc))


@app.post("/api/v1/ocr", tags=["ocr"])
def ocr_upload(file: UploadFile = File(...)):
    try:
        content = file.file.read()
        text = ocr.extract_text_from_image(content)
        return {"text": text}
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc))


@app.post("/api/v1/parse-resume", response_model=ParseResumeResponse, tags=["resume"])
def parse_resume(file: UploadFile = File(...)):
    try:
        content = file.file.read()
        result = parse_resume_file(content, file.filename)
        return result
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(exc))


@app.get("/health", tags=["health"])
def health_check():
    return {"status": "ok"}
