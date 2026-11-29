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

    def existe_codigo(
        self, codigo: str, excluir_id: int | None = None
    ) -> bool:
        stmt = select(models.Estudiante.id).where(
            models.Estudiante.codigo == codigo
        )
        if excluir_id is not None:
            stmt = stmt.where(models.Estudiante.id != excluir_id)
        return self.db.scalar(stmt) is not None

    def existe_correo(
        self, correo: str, excluir_id: int | None = None
    ) -> bool:
        stmt = select(models.Estudiante.id).where(
            models.Estudiante.correo == correo
        )
        if excluir_id is not None:
            stmt = stmt.where(models.Estudiante.id != excluir_id)
        return self.db.scalar(stmt) is not None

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
