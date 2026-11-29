from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class Curso(Base):
    __tablename__ = "cursos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    codigo: Mapped[str] = mapped_column(
        String(20), unique=True, index=True, nullable=False
    )
    nombre: Mapped[str] = mapped_column(String(120), nullable=False)
    creditos: Mapped[int] = mapped_column(Integer, nullable=False)
    docente: Mapped[str] = mapped_column(String(120), nullable=False)
