from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas


class EstudianteRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def listar(self) -> list[models.Estudiante]:
        stmt = select(models.Estudiante).order_by(models.Estudiante.id)
        return list(self.db.scalars(stmt).all())

    def obtener(self, estudiante_id: int) -> models.Estudiante | None:
        return self.db.get(models.Estudiante, estudiante_id)

    def obtener_por_codigo(self, codigo: str) -> models.Estudiante | None:
        stmt = select(models.Estudiante).where(models.Estudiante.codigo == codigo)
        return self.db.scalars(stmt).first()

    def obtener_por_email(self, email: str) -> models.Estudiante | None:
        stmt = select(models.Estudiante).where(models.Estudiante.email == email)
        return self.db.scalars(stmt).first()

    def crear(self, data: schemas.EstudianteCreate) -> models.Estudiante:
        estudiante = models.Estudiante(**data.model_dump())
        self.db.add(estudiante)
        self.db.commit()
        self.db.refresh(estudiante)
        return estudiante

    def actualizar(
        self,
        estudiante: models.Estudiante,
        data: schemas.EstudianteUpdate,
    ) -> models.Estudiante:
        cambios = data.model_dump(exclude_unset=True, exclude_none=True)
        for campo, valor in cambios.items():
            setattr(estudiante, campo, valor)
        self.db.commit()
        self.db.refresh(estudiante)
        return estudiante

    def eliminar(self, estudiante: models.Estudiante) -> None:
        self.db.delete(estudiante)
        self.db.commit()
