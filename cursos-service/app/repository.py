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

    def existe_codigo(
        self, codigo: str, excluir_id: int | None = None
    ) -> bool:
        stmt = select(models.Curso.id).where(models.Curso.codigo == codigo)
        if excluir_id is not None:
            stmt = stmt.where(models.Curso.id != excluir_id)
        return self.db.scalar(stmt) is not None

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
