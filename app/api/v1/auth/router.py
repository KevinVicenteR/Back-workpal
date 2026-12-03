from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, Response, UploadFile, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.exc import IntegrityError

from app.core.config import (
	AUTH_COOKIE_NAME,
	AUTH_COOKIE_HTTPONLY,
	AUTH_COOKIE_SAMESITE,
	AUTH_COOKIE_SECURE,
	AUTH_TOKEN_EXPIRE_MINUTES,
)
from app.core.security import (
	create_access_token,
	require_authenticated_user,
	
	
)
from app.services.file_storage import MEDIA_DIR, save_uploaded_image
from app.api.v1.auth.repository import AuthRepository
from app.api.v1.auth.schemas import (
	AuthOut,
	CookieMetaOut,
	RegisterIn,
	SessionOut,
	UserOut,
)

auth_router = APIRouter(prefix="/auth", tags=["auth"])
repo = AuthRepository()


@auth_router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(body: RegisterIn):
	return create_account(body)


def create_account(body: RegisterIn, imagen_url: str | None = None) -> UserOut:
	try:
		return repo.create_user(body, imagen_url)
	except IntegrityError as exc:
		raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Usuario ya existe") from exc

@auth_router.post("/register-profesor", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register_profesor(
	username: Annotated[str, Form(min_length=3, max_length=60)],
	password: Annotated[str, Form(min_length=6, max_length=100)],
	name: Annotated[str, Form(min_length=1, max_length=100)],
	last_name: Annotated[str, Form(min_length=1, max_length=100)],
	imagen: Annotated[UploadFile | None, File()] = None,
):
	if not (name.strip() and last_name.strip()):
		raise HTTPException(status_code=422, detail="El nombre y los apellidos del profesor son obligatorios")
	body = RegisterIn(username=username, password=password, role="profesor", name=name, last_name=last_name)
	if imagen is None:
		return create_account(body)

	signature = imagen.file.read(8)
	imagen.file.seek(0)
	signatures = {"image/jpeg": b"\xff\xd8\xff", "image/png": b"\x89PNG\r\n\x1a\n"}
	expected = signatures.get(imagen.content_type)
	if expected is None or not signature.startswith(expected):
		raise HTTPException(status_code=400, detail="Selecciona una foto JPG o PNG.")

	imagen_url = save_uploaded_image(imagen)["url"]
	try:
		return create_account(body, imagen_url)
	except Exception:
		Path(MEDIA_DIR, Path(imagen_url).name).unlink(missing_ok=True)
		raise


@auth_router.post("/token", response_model=AuthOut)
def login(response: Response, form: Annotated[OAuth2PasswordRequestForm, Depends()]):
	user = repo.authenticate(form.username, form.password)
	if user is None:
		raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales invalidas")

	token = create_access_token(user.id, permissions=["access_protected_endpoints"])
	response.set_cookie(
		key=AUTH_COOKIE_NAME,
		value=token,
		httponly=AUTH_COOKIE_HTTPONLY,
		secure=AUTH_COOKIE_SECURE,
		samesite=AUTH_COOKIE_SAMESITE,
		max_age=AUTH_TOKEN_EXPIRE_MINUTES * 60,
	)
	return AuthOut(
		access_token=token,
		cookie=CookieMetaOut(
			name=AUTH_COOKIE_NAME,
			http_only=AUTH_COOKIE_HTTPONLY,
			secure=AUTH_COOKIE_SECURE,
			same_site=AUTH_COOKIE_SAMESITE,
			max_age_seconds=AUTH_TOKEN_EXPIRE_MINUTES * 60,
		),
	)


@auth_router.get("/me", response_model=UserOut)
def me(user_id: Annotated[str, Depends(require_authenticated_user)]):
	user = repo.get_profile(user_id)
	if user is None:
		raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Usuario no encontrado")
	return user


@auth_router.get("/session", response_model=SessionOut)
def session_info(
	request: Request,
	user_id: Annotated[str, Depends(require_authenticated_user)],
):
	return SessionOut(
		user_id=user_id,
		authenticated=True,
		authenticated_via_cookie=AUTH_COOKIE_NAME in request.cookies,
		cookie_name=AUTH_COOKIE_NAME,
	)

