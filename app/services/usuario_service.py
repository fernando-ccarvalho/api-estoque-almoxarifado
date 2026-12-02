from psycopg.errors import CheckViolation, ForeignKeyViolation, UniqueViolation

from app.exceptions import AppError, ConflitoError, NaoEncontradoError
from app.repositories import secao_repository, usuario_repository
from app.schemas.usuario_schema import UsuarioCreate
from app.security import gerar_hash_senha


def criar_usuario(dados: UsuarioCreate) -> dict:
    """Cria usuário com senha em hash e retorna dict sem senha_hash."""
    email = dados.email.lower()

    if dados.perfil == "SOLICITANTE" and dados.secao_id is None:
        raise AppError(
            "Usuário com perfil 'SOLICITANTE' precisa estar vinculado a uma seção.",
            status_code=400,
        )

    if dados.secao_id is not None:
        secao = secao_repository.buscar_por_id(dados.secao_id)
        if not secao:
            raise NaoEncontradoError(
                f"Seção com ID {dados.secao_id} não encontrada."
            )
        if not secao["ativo"]:
            raise ConflitoError(
                f"Seção com ID {dados.secao_id} está inativa e não pode receber usuários."
            )

    if usuario_repository.buscar_por_email(email):
        raise ConflitoError(
            f"Já existe um usuário cadastrado com o e-mail '{email}'."
        )

    senha_hash = gerar_hash_senha(dados.senha)

    try:
        return usuario_repository.criar(
            nome=dados.nome,
            email=email,
            senha_hash=senha_hash,
            perfil=dados.perfil,
            secao_id=dados.secao_id,
        )
    except UniqueViolation:
        raise ConflitoError(
            f"Já existe um usuário cadastrado com o e-mail '{email}'."
        )
    except ForeignKeyViolation:
        raise NaoEncontradoError(
            f"Seção com ID {dados.secao_id} não encontrada."
        )
    except CheckViolation:
        raise AppError(
            "Dados inválidos para o perfil informado.",
            status_code=400,
        )


def listar_usuarios(apenas_ativos: bool = True) -> list[dict]:
    """Retorna lista de dicts de usuários (sem senha_hash)."""
    return usuario_repository.listar_todos(apenas_ativos=apenas_ativos)


def buscar_usuario_por_id(usuario_id: int) -> dict:
    """Retorna dict do usuário pelo ID ou lança 404."""
    usuario = usuario_repository.buscar_por_id(usuario_id)
    if not usuario:
        raise NaoEncontradoError(f"Usuário com ID {usuario_id} não encontrado.")
    return usuario


def inativar_usuario(usuario_id: int, usuario_atual: dict) -> dict:
    """Inativa usuário (soft delete), bloqueando auto-inativação."""
    if usuario_id == usuario_atual["id"]:
        raise ConflitoError("Você não pode inativar o seu próprio usuário.")

    usuario = usuario_repository.buscar_por_id(usuario_id)
    if not usuario:
        raise NaoEncontradoError(f"Usuário com ID {usuario_id} não encontrado.")

    if not usuario["ativo"]:
        raise ConflitoError(f"Usuário com ID {usuario_id} já está inativo.")

    inativado = usuario_repository.inativar(usuario_id)
    if not inativado:
        raise NaoEncontradoError(f"Usuário com ID {usuario_id} não encontrado.")

    return inativado