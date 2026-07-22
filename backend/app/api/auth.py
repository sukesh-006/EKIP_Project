"""
Authentication APIs: org+admin registration, user login, current-user lookup.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    get_current_user,
    hash_password,
    require_roles,
    verify_password,
)
from app.db import models
from app.db.base import get_db
from app.schemas.auth import OrgRegister, Token, UserCreate, UserOut

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _issue_token(user: models.User) -> Token:
    token = create_access_token(subject=user.id, extra_claims={"org_id": user.org_id, "role": user.role})
    return Token(access_token=token, user=UserOut.model_validate(user))


@router.post("/register-organization", response_model=Token, status_code=status.HTTP_201_CREATED)
def register_organization(payload: OrgRegister, db: Session = Depends(get_db)):
    """Creates a new organization and its first admin user."""
    existing = db.query(models.User).filter(models.User.email == payload.admin_email).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    org = models.Organization(name=payload.org_name, industry=payload.industry)
    db.add(org)
    db.flush()

    admin = models.User(
        org_id=org.id,
        email=payload.admin_email,
        full_name=payload.admin_full_name,
        hashed_password=hash_password(payload.admin_password),
        role="admin",
    )
    db.add(admin)
    db.commit()
    db.refresh(admin)
    return _issue_token(admin)


@router.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(
    payload: UserCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(require_roles(["admin"])),
):
    """Admin-only: invite a new user into the current organization."""
    existing = db.query(models.User).filter(models.User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    user = models.User(
        org_id=current_user.org_id,
        email=payload.email,
        full_name=payload.full_name,
        hashed_password=hash_password(payload.password),
        role=payload.role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/login", response_model=Token)
def login(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not verify_password(form_data.password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Account is deactivated")
    return _issue_token(user)


@router.get("/me", response_model=UserOut)
def me(current_user: models.User = Depends(get_current_user)):
    return current_user
