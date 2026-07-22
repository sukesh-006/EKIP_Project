from pydantic import BaseModel, EmailStr, Field, ConfigDict


class OrgRegister(BaseModel):
    org_name: str = Field(..., min_length=2, max_length=255)
    industry: str | None = None
    admin_email: EmailStr
    admin_full_name: str
    admin_password: str = Field(..., min_length=8)


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str = Field(..., min_length=8)
    role: str = Field(default="employee", pattern="^(admin|manager|employee)$")


class UserOut(BaseModel):
    id: str
    email: EmailStr
    full_name: str
    role: str
    org_id: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut
