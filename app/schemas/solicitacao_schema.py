from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

StatusSolicitacao = Literal["PENDENTE", "APROVADA", "REJEITADA", "ENTREGUE"]


class ItemSolicitacaoCreate(BaseModel):
    material_id: int = Field(..., gt=0)
    quantidade_solicitada: int = Field(..., gt=0)


class SolicitacaoCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    secao_id: int = Field(..., gt=0)
    solicitante: str = Field(..., min_length=2, max_length=120)
    observacao: str | None = Field(default=None, max_length=500)
    itens: list[ItemSolicitacaoCreate] = Field(..., min_length=1, max_length=100)


class ItemAprovacao(BaseModel):
    material_id: int = Field(..., gt=0)
    quantidade_aprovada: int = Field(..., ge=0)


class SolicitacaoAprovar(BaseModel):
    itens: list[ItemAprovacao] = Field(..., min_length=1, max_length=100)


class SolicitacaoRejeitar(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    observacao: str | None = Field(default=None, max_length=500)


class ItemSolicitacaoResponse(BaseModel):
    id: int
    material_id: int
    quantidade_solicitada: int
    quantidade_aprovada: int | None


class SolicitacaoResumoResponse(BaseModel):
    id: int
    secao_id: int
    solicitante: str
    status: StatusSolicitacao
    observacao: str | None
    criada_em: datetime
    avaliada_em: datetime | None
    entregue_em: datetime | None


class SolicitacaoResponse(SolicitacaoResumoResponse):
    itens: list[ItemSolicitacaoResponse]