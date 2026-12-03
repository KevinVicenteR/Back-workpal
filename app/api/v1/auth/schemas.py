from typing import Literal

from pydantic import BaseModel, Field, model_validator

Role = Literal["alumno", "profesor"]


class RegisterIn(BaseModel):
	username: str = Field(min_length=3, max_length=60)
	password: str = Field(min_length=6, max_length=100)

	role: Role = "alumno"
	name: str = Field(default="", max_length=100)
	last_name: str = Field(default="", max_length=100)

	@model_validator(mode="after")
	def validate_profesor(self):
		if self.role == "profesor" and not (self.name.strip() and self.last_name.strip()):
			raise ValueError("El nombre y los apellidos del profesor son obligatorios")
		return self


class LoginIn(BaseModel):
	username: str
	password: str


class CookieMetaOut(BaseModel):
	name: str
	http_only: bool
	secure: bool
	same_site: str
	max_age_seconds: int


class AuthOut(BaseModel):
	access_token: str
	token_type: str = "bearer"
	cookie: CookieMetaOut


class UserOut(BaseModel):
	id: str
	username: str
	role: Role
	name: str | None = None
	last_name: str | None = None

	imagen_url: str | None = None


class SessionOut(BaseModel):
	user_id: str
	authenticated: bool
	authenticated_via_cookie: bool
	cookie_name: str
