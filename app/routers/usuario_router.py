from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, status

from app.dependencia import exigir_perfis
from app.schemas.usuario_schema import UsuarioCreate, UsuarioResponse
from app.services import usuario_service

router = APIRouter(prefix="/usuarios", tags=["Usuários"])


@router.post(
    "/",
    response_model=UsuarioResponse,
    status_code=status.HTTP_201_CREATED,
)
def criar_usuario(
    dados: UsuarioCreate,
    _admin: Annotated[dict, Depends(exigir_perfis("ADMIN"))],
):
    return usuario_service.criar_usuario(dados)


@router.get("/", response_model=list[UsuarioResponse])
def listar_usuarios(
    _admin: Annotated[dict, Depends(exigir_perfis("ADMIN"))],
    apenas_ativos: Annotated[bool, Query()] = True,
):
    return usuario_service.listar_usuarios(apenas_ativos=apenas_ativos)


@router.get("/{usuario_id}", response_model=UsuarioResponse)
def buscar_usuario_por_id(
    usuario_id: Annotated[int, Path(gt=0)],
    _admin: Annotated[dict, Depends(exigir_perfis("ADMIN"))],
):
    return usuario_service.buscar_usuario_por_id(usuario_id)


@router.delete("/{usuario_id}", response_model=UsuarioResponse)
def inativar_usuario(
    usuario_id: Annotated[int, Path(gt=0)],
    usuario_atual: Annotated[dict, Depends(exigir_perfis("ADMIN"))],
):
    return usuario_service.inativar_usuario(usuario_id, usuario_atual)