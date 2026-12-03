from uuid import uuid4

from sqlalchemy import select

from app.core.db import SessionLocal
from app.core.security import hash_password, verify_password
from app.models.Profesores import FotoProfesor, Profesor
from app.models.Users import UserORM
from app.api.v1.auth.schemas import RegisterIn, UserOut


class AuthRepository:
	def get_by_username(self, username: str) -> UserORM | None:
		with SessionLocal() as db:
			return db.execute(
				select(UserORM).where(UserORM.username == username)
			).scalars().first()

	def create_user(self, body: RegisterIn, imagen_url: str | None = None) -> UserOut:
		with SessionLocal() as db:
			user = UserORM(
				id=str(uuid4()),
				username=body.username,
				password_hash=hash_password(body.password),
			)
			db.add(user)
			db.flush()
			if body.role == "profesor":
				db.add(Profesor(user_id=user.id, name=body.name.strip(), last_name=body.last_name.strip()))
				if imagen_url:
					db.flush()
					db.add(FotoProfesor(user_id=user.id, imagen_url=imagen_url))
			db.commit()
			return UserOut(
				id=user.id,
				username=user.username,
				role=body.role,
				name=body.name.strip() if body.role == "profesor" else None,
				last_name=body.last_name.strip() if body.role == "profesor" else None,
				imagen_url=imagen_url,
			)

	def authenticate(self, username: str, password: str) -> UserORM | None:
		user = self.get_by_username(username)
		if user is None:
			return None
		if not verify_password(password, user.password_hash):
			return None
		return user

	def get_profile(self, user_id: str) -> UserOut | None:
		with SessionLocal() as db:
			user = db.get(UserORM, user_id)
			if user is None:
				return None
			profesor = db.get(Profesor, user_id)
			foto = db.get(FotoProfesor, user_id) if profesor else None
			return UserOut(
				id=user.id,
				username=user.username,
				role="profesor" if profesor else "alumno",
				name=profesor.name if profesor else None,
				last_name=profesor.last_name if profesor else None,
				imagen_url=foto.imagen_url if foto else None,
			)
