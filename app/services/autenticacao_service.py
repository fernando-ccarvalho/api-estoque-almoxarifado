from app.exceptions import NaoAutenticadoError
from app.repositories import usuario_repository
from app.security import criar_token_acesso, verificar_senha


def autenticar_usuario(email: str, senha: str) -> dict:
    usuario = usuario_repository.buscar_por_email(email.strip().lower())

    if not usuario or not verificar_senha(senha, usuario["senha_hash"]):
        raise NaoAutenticadoError("E-mail ou senha inválidos.")

    if not usuario["ativo"]:
        raise NaoAutenticadoError("Usuário inativo. Contate o administrador.")

    token = criar_token_acesso(
        usuario_id=usuario["id"],
        perfil=usuario["perfil"],
    )
    return {
        "access_token": token,
        "token_type": "bearer",
    }