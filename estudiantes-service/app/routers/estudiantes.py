from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import schemas
from app.database import get_db
from app.repository import EstudianteRepository

router = APIRouter(prefix="/estudiantes", tags=["Estudiantes"])


def _validar_duplicados(
    repository: EstudianteRepository,
    data: schemas.EstudianteCreate | schemas.EstudianteUpdate,
    estudiante_id: int | None = None,
) -> None:
    codigo = getattr(data, "codigo", None)
    if codigo is not None:
        existente = repository.obtener_por_codigo(codigo)
        if existente is not None and existente.id != estudiante_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya existe un estudiante con ese código.",
            )

    email = getattr(data, "email", None)
    if email is not None:
        existente = repository.obtener_por_email(str(email))
        if existente is not None and existente.id != estudiante_id:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya existe un estudiante con ese email.",
            )


@router.get("", response_model=list[schemas.EstudianteRead])
def listar_estudiantes(db: Session = Depends(get_db)):
    return EstudianteRepository(db).listar()


@router.get("/{estudiante_id}", response_model=schemas.EstudianteRead)
def obtener_estudiante(estudiante_id: int, db: Session = Depends(get_db)):
    estudiante = EstudianteRepository(db).obtener(estudiante_id)
    if estudiante is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Estudiante no encontrado.",
        )
    return estudiante


@router.post(
    "",
    response_model=schemas.EstudianteRead,
    status_code=status.HTTP_201_CREATED,
)
def crear_estudiante(
    data: schemas.EstudianteCreate,
    db: Session = Depends(get_db),
):
    repository = EstudianteRepository(db)
    _validar_duplicados(repository, data)
    return repository.crear(data)


@router.put("/{estudiante_id}", response_model=schemas.EstudianteRead)
def actualizar_estudiante(
    estudiante_id: int,
    data: schemas.EstudianteUpdate,
    db: Session = Depends(get_db),
):
    repository = EstudianteRepository(db)
    estudiante = repository.obtener(estudiante_id)
    if estudiante is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Estudiante no encontrado.",
        )
    _validar_duplicados(repository, data, estudiante_id)
    return repository.actualizar(estudiante, data)


@router.delete(
    "/{estudiante_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def eliminar_estudiante(
    estudiante_id: int,
    db: Session = Depends(get_db),
) -> None:
    repository = EstudianteRepository(db)
    estudiante = repository.obtener(estudiante_id)
    if estudiante is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Estudiante no encontrado.",
        )
    repository.eliminar(estudiante)
