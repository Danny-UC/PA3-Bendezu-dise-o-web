from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas


class CursoRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def listar(self) -> list[models.Curso]:
        stmt = select(models.Curso).order_by(models.Curso.id)
        return list(self.db.scalars(stmt).all())

    def obtener(self, curso_id: int) -> models.Curso | None:
        return self.db.get(models.Curso, curso_id)

    def obtener_por_codigo(self, codigo: str) -> models.Curso | None:
        stmt = select(models.Curso).where(models.Curso.codigo == codigo)
        return self.db.scalars(stmt).first()

    def crear(self, data: schemas.CursoCreate) -> models.Curso:
        curso = models.Curso(**data.model_dump())
        self.db.add(curso)
        self.db.commit()
        self.db.refresh(curso)
        return curso

    def actualizar(
        self,
        curso: models.Curso,
        data: schemas.CursoUpdate,
    ) -> models.Curso:
        cambios = data.model_dump(exclude_unset=True, exclude_none=True)
        for campo, valor in cambios.items():
            setattr(curso, campo, valor)
        self.db.commit()
        self.db.refresh(curso)
        return curso

    def eliminar(self, curso: models.Curso) -> None:
        self.db.delete(curso)
        self.db.commit()
