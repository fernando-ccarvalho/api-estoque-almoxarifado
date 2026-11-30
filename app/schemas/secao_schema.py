from pydantic import BaseModel, ConfigDict, Field


class SecaoCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nome: str = Field(..., min_length=2, max_length=100)
    descricao: str | None = Field(default=None, max_length=500)


class SecaoUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    nome: str = Field(..., min_length=2, max_length=100)
    descricao: str | None = Field(default=None, max_length=500)


class SecaoResponse(BaseModel):
    id: int
    nome: str
    descricao: str | None
    ativo: bool