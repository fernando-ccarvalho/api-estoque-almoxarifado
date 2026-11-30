from typing import Annotated

from fastapi import APIRouter, Path, Query, status

from app.schemas.solicitacao_schema import (
    SolicitacaoAprovar,
    SolicitacaoCreate,
    SolicitacaoRejeitar,
    SolicitacaoResponse,
    SolicitacaoResumoResponse,
    StatusSolicitacao,
)
from app.services import solicitacao_service

router = APIRouter(prefix="/solicitacoes", tags=["Solicitações"])


@router.post(
    "/",
    response_model=SolicitacaoResponse,
    status_code=status.HTTP_201_CREATED,
)
def criar_solicitacao(dados: SolicitacaoCreate):
    return solicitacao_service.criar_solicitacao(dados)


@router.get("/", response_model=list[SolicitacaoResumoResponse])
def listar_solicitacoes(
    status: Annotated[StatusSolicitacao | None, Query()] = None,
    secao_id: Annotated[int | None, Query(gt=0)] = None,
):
    return solicitacao_service.listar_solicitacoes(
        status=status,
        secao_id=secao_id,
    )


@router.get("/{solicitacao_id}", response_model=SolicitacaoResponse)
def buscar_solicitacao_por_id(solicitacao_id: Annotated[int, Path(gt=0)]):
    return solicitacao_service.buscar_solicitacao_por_id(solicitacao_id)


@router.patch("/{solicitacao_id}/aprovar", response_model=SolicitacaoResponse)
def aprovar_solicitacao(
    solicitacao_id: Annotated[int, Path(gt=0)],
    dados: SolicitacaoAprovar,
):
    return solicitacao_service.aprovar_solicitacao(solicitacao_id, dados)


@router.patch("/{solicitacao_id}/rejeitar", response_model=SolicitacaoResponse)
def rejeitar_solicitacao(
    solicitacao_id: Annotated[int, Path(gt=0)],
    dados: SolicitacaoRejeitar | None = None,
):
    return solicitacao_service.rejeitar_solicitacao(solicitacao_id, dados)


@router.patch("/{solicitacao_id}/entregar", response_model=SolicitacaoResponse)
def entregar_solicitacao(solicitacao_id: Annotated[int, Path(gt=0)]):
    return solicitacao_service.entregar_solicitacao(solicitacao_id)