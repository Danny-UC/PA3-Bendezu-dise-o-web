from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import schemas
from app.database import get_db
from app.repository import CursoRepository

router = APIRouter(prefix="/cursos", tags=["Cursos"])


def _validar_codigo_duplicado(
    repository: CursoRepository,
    data: schemas.CursoCreate | schemas.CursoUpdate,
    curso_id: int | None = None,
) -> None:
    codigo = getattr(data, "codigo", None)
    if codigo is None:
        return

    existente = repository.obtener_por_codigo(codigo)
    if existente is not None and existente.id != curso_id:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un curso con ese código.",
        )


@router.get("", response_model=list[schemas.CursoRead])
def listar_cursos(db: Session = Depends(get_db)):
    return CursoRepository(db).listar()


@router.get("/{curso_id}", response_model=schemas.CursoRead)
def obtener_curso(curso_id: int, db: Session = Depends(get_db)):
    curso = CursoRepository(db).obtener(curso_id)
    if curso is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Curso no encontrado.",
        )
    return curso


@router.post(
    "",
    response_model=schemas.CursoRead,
    status_code=status.HTTP_201_CREATED,
)
def crear_curso(
    data: schemas.CursoCreate,
    db: Session = Depends(get_db),
):
    repository = CursoRepository(db)
    _validar_codigo_duplicado(repository, data)
    return repository.crear(data)


@router.put("/{curso_id}", response_model=schemas.CursoRead)
def actualizar_curso(
    curso_id: int,
    data: schemas.CursoUpdate,
    db: Session = Depends(get_db),
):
    repository = CursoRepository(db)
    curso = repository.obtener(curso_id)
    if curso is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Curso no encontrado.",
        )
    _validar_codigo_duplicado(repository, data, curso_id)
    return repository.actualizar(curso, data)


@router.delete(
    "/{curso_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def eliminar_curso(
    curso_id: int,
    db: Session = Depends(get_db),
) -> None:
    repository = CursoRepository(db)
    curso = repository.obtener(curso_id)
    if curso is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Curso no encontrado.",
        )
    repository.eliminar(curso)
