from psycopg.errors import UniqueViolation

from app.exceptions import ConflitoError, NaoEncontradoError
from app.repositories import secao_repository
from app.schemas.secao_schema import SecaoCreate, SecaoUpdate


def criar_secao(dados: SecaoCreate):
    if secao_repository.buscar_por_nome(dados.nome):
        raise ConflitoError(f"Já existe uma seção com o nome '{dados.nome}'.")

    try:
        return secao_repository.criar(dados.nome, dados.descricao)
    except UniqueViolation:
        raise ConflitoError(f"Já existe uma seção com o nome '{dados.nome}'.")


def listar_secoes(apenas_ativos: bool = True):
    return secao_repository.listar_todas(apenas_ativos=apenas_ativos)


def buscar_secao_por_id(secao_id: int):
    secao = secao_repository.buscar_por_id(secao_id)
    if not secao:
        raise NaoEncontradoError(f"Seção com ID {secao_id} não encontrada.")
    return secao


def atualizar_secao(secao_id: int, dados: SecaoUpdate):
    secao = secao_repository.buscar_por_id(secao_id)
    if not secao:
        raise NaoEncontradoError(f"Seção com ID {secao_id} não encontrada.")

    existente = secao_repository.buscar_por_nome(dados.nome)
    if existente and existente["id"] != secao_id:
        raise ConflitoError(f"Já existe outra seção com o nome '{dados.nome}'.")

    try:
        atualizada = secao_repository.atualizar(
            secao_id, dados.nome, dados.descricao
        )
    except UniqueViolation:
        raise ConflitoError(f"Já existe outra seção com o nome '{dados.nome}'.")

    if not atualizada:
        raise NaoEncontradoError(f"Seção com ID {secao_id} não encontrada.")

    return atualizada


def inativar_secao(secao_id: int):
    secao = secao_repository.buscar_por_id(secao_id)
    if not secao:
        raise NaoEncontradoError(f"Seção com ID {secao_id} não encontrada.")

    if not secao["ativo"]:
        raise ConflitoError(f"Seção com ID {secao_id} já está inativa.")

    inativada = secao_repository.inativar(secao_id)
    if not inativada:
        raise NaoEncontradoError(f"Seção com ID {secao_id} não encontrada.")

    return inativada 