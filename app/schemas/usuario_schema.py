from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

PerfilUsuario = Literal["ADMIN", "ALMOXARIFE", "SOLICITANTE"]


class UsuarioCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nome: str = Field(..., min_length=2, max_length=120)
    email: str = Field(
        ...,
        min_length=5,
        max_length=150,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    )
    senha: str = Field(..., min_length=6, max_length=128)
    perfil: PerfilUsuario
    secao_id: int | None = Field(default=None, gt=0)


class UsuarioResponse(BaseModel):
    id: int
    nome: str
    email: str
    perfil: PerfilUsuario
    secao_id: int | None
    ativo: bool
    criado_em: datetime