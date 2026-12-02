from typing import Annotated

from fastapi import APIRouter, Depends, Path, status

from app.dependencia import exigir_perfis, obter_usuario_atual
from app.schemas.categoria_schema import (
    CategoriaCreate,
    CategoriaCreateLote,
    CategoriaDeleteLote,
    CategoriaDeleteLoteResponse,
    CategoriaResponse,
)
from app.services import categoria_service

router = APIRouter(prefix="/categorias", tags=["Categorias"])


@router.post(
    "/",
    response_model=CategoriaResponse,
    status_code=status.HTTP_201_CREATED,
)
def criar_categoria(
    dados: CategoriaCreate,
    _usuario: Annotated[dict, Depends(exigir_perfis("ADMIN", "ALMOXARIFE"))],
):
    return categoria_service.criar_categoria(dados)


@router.post(
    "/lote",
    response_model=list[CategoriaResponse],
    status_code=status.HTTP_201_CREATED,
)
def criar_categorias_em_lote(
    dados: CategoriaCreateLote,
    _usuario: Annotated[dict, Depends(exigir_perfis("ADMIN", "ALMOXARIFE"))],
):
    return categoria_service.criar_categorias_em_lote(dados)


@router.get("/", response_model=list[CategoriaResponse])
def listar_categorias(
    _usuario: Annotated[dict, Depends(obter_usuario_atual)],
):
    return categoria_service.listar_categorias()


@router.get("/{categoria_id}", response_model=CategoriaResponse)
def buscar_categoria_por_id(
    categoria_id: Annotated[int, Path(gt=0)],
    _usuario: Annotated[dict, Depends(obter_usuario_atual)],
):
    return categoria_service.buscar_categoria_por_id(categoria_id)


@router.put("/{categoria_id}", response_model=CategoriaResponse)
def atualizar_categoria(
    categoria_id: Annotated[int, Path(gt=0)],
    dados: CategoriaCreate,
    _usuario: Annotated[dict, Depends(exigir_perfis("ADMIN", "ALMOXARIFE"))],
):
    return categoria_service.atualizar_categoria(categoria_id, dados)


@router.delete("/lote", response_model=CategoriaDeleteLoteResponse)
def deletar_categorias_em_lote(
    dados: CategoriaDeleteLote,
    _usuario: Annotated[dict, Depends(exigir_perfis("ADMIN", "ALMOXARIFE"))],
):
    return categoria_service.deletar_categorias_em_lote(dados)


@router.delete("/{categoria_id}", status_code=status.HTTP_204_NO_CONTENT)
def deletar_categoria(
    categoria_id: Annotated[int, Path(gt=0)],
    _usuario: Annotated[dict, Depends(exigir_perfis("ADMIN", "ALMOXARIFE"))],
):
    categoria_service.deletar_categoria(categoria_id)