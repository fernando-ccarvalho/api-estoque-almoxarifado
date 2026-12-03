from datetime import date
from typing import Annotated

from fastapi import APIRouter, Depends, Query

from app.dependencia import exigir_perfis
from app.schemas.relatorio_schema import ConsumoSecaoItemResponse
from app.services import relatorio_service

router = APIRouter(prefix="/relatorios", tags=["Relatórios"])


@router.get("/consumo", response_model=list[ConsumoSecaoItemResponse])
def relatorio_consumo_por_secao(
    _usuario: Annotated[dict, Depends(exigir_perfis("ADMIN", "ALMOXARIFE"))],
    data_inicio: Annotated[date | None, Query()] = None,
    data_fim: Annotated[date | None, Query()] = None,
    secao_id: Annotated[int | None, Query(gt=0)] = None,
):
    return relatorio_service.consumo_por_secao(
        data_inicio=data_inicio,
        data_fim=data_fim,
        secao_id=secao_id,
    )