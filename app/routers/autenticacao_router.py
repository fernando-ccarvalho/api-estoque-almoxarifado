from typing import Annotated

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from app.dependencia import obter_usuario_atual
from app.schemas.autenticacao_schema import TokenResponse
from app.schemas.usuario_schema import UsuarioResponse
from app.services import autenticacao_service

router = APIRouter(prefix="/autenticacao", tags=["Autenticação"])


@router.post("/login", response_model=TokenResponse)
def login(form_data: Annotated[OAuth2PasswordRequestForm, Depends()]):
    return autenticacao_service.autenticar_usuario(
        email=form_data.username,
        senha=form_data.password,
    )


@router.get("/me", response_model=UsuarioResponse)
def ver_usuario_logado(
    usuario_atual: Annotated[dict, Depends(obter_usuario_atual)],
):
    return usuario_atual