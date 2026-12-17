from pydantic import BaseModel, EmailStr

from app.models.enums import Role


class UserOut(BaseModel):
    id: int
    email: EmailStr
    role: Role
    activo: bool

    class Config:
        from_attributes = True

