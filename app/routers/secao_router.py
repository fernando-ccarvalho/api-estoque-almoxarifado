from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, status

from app.dependencia import exigir_perfis, obter_usuario_atual
from app.schemas.secao_schema import SecaoCreate, SecaoResponse, SecaoUpdate
from app.services import secao_service

router = APIRouter(prefix="/secoes", tags=["Seções"])


@router.post(
    "/",
    response_model=SecaoResponse,
    status_code=status.HTTP_201_CREATED,
)
def criar_secao(
    dados: SecaoCreate,
    _admin: Annotated[dict, Depends(exigir_perfis("ADMIN"))],
):
    return secao_service.criar_secao(dados)


@router.get("/", response_model=list[SecaoResponse])
def listar_secoes(
    _usuario: Annotated[dict, Depends(obter_usuario_atual)],
    apenas_ativos: Annotated[bool, Query()] = True,
):
    return secao_service.listar_secoes(apenas_ativos=apenas_ativos)


@router.get("/{secao_id}", response_model=SecaoResponse)
def buscar_secao_por_id(
    secao_id: Annotated[int, Path(gt=0)],
    _usuario: Annotated[dict, Depends(obter_usuario_atual)],
):
    return secao_service.buscar_secao_por_id(secao_id)


@router.put("/{secao_id}", response_model=SecaoResponse)
def atualizar_secao(
    secao_id: Annotated[int, Path(gt=0)],
    dados: SecaoUpdate,
    _admin: Annotated[dict, Depends(exigir_perfis("ADMIN"))],
):
    return secao_service.atualizar_secao(secao_id, dados)


@router.delete("/{secao_id}", response_model=SecaoResponse)
def inativar_secao(
    secao_id: Annotated[int, Path(gt=0)],
    _admin: Annotated[dict, Depends(exigir_perfis("ADMIN"))],
):
    return secao_service.inativar_secao(secao_id)