from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class EstudianteBase(BaseModel):
    codigo: str = Field(
        ..., min_length=3, max_length=20, examples=["EST-001"]
    )
    nombres: str = Field(
        ..., min_length=2, max_length=100, examples=["Ana María"]
    )
    apellidos: str = Field(
        ..., min_length=2, max_length=100, examples=["Pérez López"]
    )
    email: EmailStr = Field(
        ..., examples=["ana.perez@universidad.edu.pe"]
    )
    carrera: str = Field(
        ..., min_length=3, max_length=100, examples=["Ingeniería de Sistemas"]
    )


class EstudianteCreate(EstudianteBase):
    pass


class EstudianteUpdate(BaseModel):
    codigo: str | None = Field(default=None, min_length=3, max_length=20)
    nombres: str | None = Field(default=None, min_length=2, max_length=100)
    apellidos: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    carrera: str | None = Field(default=None, min_length=3, max_length=100)


class EstudianteRead(EstudianteBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
