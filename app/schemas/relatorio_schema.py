from pydantic import BaseModel


class ConsumoSecaoItemResponse(BaseModel):
    secao_id: int
    secao_nome: str
    material_id: int
    material_sku: str
    material_nome: str
    unidade_medida: str
    total_consumido: int
    quantidade_entregas: int