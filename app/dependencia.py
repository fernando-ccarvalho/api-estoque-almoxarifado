from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer

from app.exceptions import AcessoNegadoError, NaoAutenticadoError
from app.repositories import usuario_repository
from app.security import decodificar_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/autenticacao/login")


def obter_usuario_atual(
    token: Annotated[str, Depends(oauth2_scheme)],) -> dict:
    payload = decodificar_token(token)
    usuario_id = payload.get("sub")

    if not isinstance(usuario_id, str) or not usuario_id.isdigit():
        raise NaoAutenticadoError("Token inválido.")

    usuario = usuario_repository.buscar_por_id(int(usuario_id))
    if not usuario:
        raise NaoAutenticadoError("Usuário não encontrado.")

    if not usuario["ativo"]:
        raise NaoAutenticadoError("Usuário inativo.")

    return usuario


def exigir_perfis(*perfis_permitidos: str):
    def verificador(
        usuario_atual: Annotated[dict, Depends(obter_usuario_atual)],
    ) -> dict:
        if usuario_atual["perfil"] not in perfis_permitidos:
            raise AcessoNegadoError(
                "Você não tem permissão para executar esta ação."
            )
        return usuario_atual

    return verificador