from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base


class Profesor(Base):
    __tablename__ = "Profesores"

    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    last_name: Mapped[str] = mapped_column(String(100))


class FotoProfesor(Base):
    __tablename__ = "FotosProfesores"

    user_id: Mapped[str] = mapped_column(ForeignKey("Profesores.user_id"), primary_key=True)
    imagen_url: Mapped[str] = mapped_column(String(255))


class SuscripcionProyecto(Base):
    __tablename__ = "SuscripcionesProyecto"

    user_id: Mapped[str] = mapped_column(ForeignKey("Profesores.user_id"), primary_key=True)
    proyecto_id: Mapped[int] = mapped_column(ForeignKey("Proyectos.id"), primary_key=True)
