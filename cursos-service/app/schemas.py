from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class CursoBase(BaseModel):
    codigo: str = Field(
        ..., min_length=3, max_length=20, examples=["CUR-001"]
    )
    nombre: str = Field(
        ..., min_length=3, max_length=120, examples=["Programación Web"]
    )
    creditos: int = Field(..., gt=0, le=20, examples=[4])
    docente: str = Field(
        ..., min_length=3, max_length=120, examples=["Ing. Carlos Ruiz"]
    )


class CursoCreate(CursoBase):
    pass


class CursoUpdate(BaseModel):
    codigo: str | None = Field(default=None, min_length=3, max_length=20)
    nombre: str | None = Field(default=None, min_length=3, max_length=120)
    creditos: int | None = Field(default=None, gt=0, le=20)
    docente: str | None = Field(default=None, min_length=3, max_length=120)


class CursoRead(CursoBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
