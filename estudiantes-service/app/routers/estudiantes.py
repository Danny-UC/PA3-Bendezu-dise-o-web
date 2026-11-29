from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import schemas
from app.database import get_db
from app.repository import EstudianteRepository

router = APIRouter(prefix="/estudiantes", tags=["Estudiantes"])


def _validar_duplicados(
    repository: EstudianteRepository,
    codigo: str | None,
    correo: str | None,
    excluir_id: int | None = None,
) -> None:
    if codigo is not None and repository.existe_codigo(codigo, excluir_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un estudiante con ese código.",
        )

    if correo is not None and repository.existe_correo(correo, excluir_id):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya existe un estudiante con ese correo.",
        )


@router.post(
    "/",
    response_model=schemas.EstudianteResponse,
    status_code=status.HTTP_201_CREATED,
)
def crear_estudiante(
    data: schemas.EstudianteCreate,
    db: Session = Depends(get_db),
):
    repository = EstudianteRepository(db)
    _validar_duplicados(repository, data.codigo, str(data.correo))
    return repository.crear(data)


@router.get("/", response_model=list[schemas.EstudianteResponse])
def listar_estudiantes(db: Session = Depends(get_db)):
    return EstudianteRepository(db).listar()


@router.get("/{estudiante_id}", response_model=schemas.EstudianteResponse)
def obtener_estudiante(estudiante_id: int, db: Session = Depends(get_db)):
    estudiante = EstudianteRepository(db).obtener(estudiante_id)
    if estudiante is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Estudiante no encontrado.",
        )
    return estudiante


@router.put("/{estudiante_id}", response_model=schemas.EstudianteResponse)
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

    correo = str(data.correo) if data.correo is not None else None
    _validar_duplicados(repository, data.codigo, correo, estudiante_id)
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
