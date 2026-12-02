import getpass

from app.repositories import usuario_repository
from app.security import gerar_hash_senha


def criar_admin_inicial():
    print("=== Cadastro de Administrador Inicial ===")
    nome = input("Nome: ").strip()
    email = input("E-mail: ").strip().lower()
    senha = getpass.getpass("Senha (mínimo 6 caracteres): ")

    if len(nome) < 2:
        print("Erro: nome muito curto.")
        return

    if "@" not in email:
        print("Erro: e-mail inválido.")
        return

    if len(senha) < 6:
        print("Erro: a senha deve ter pelo menos 6 caracteres.")
        return

    if usuario_repository.buscar_por_email(email):
        print(f"Erro: já existe um usuário cadastrado com o e-mail '{email}'.")
        return

    senha_hash = gerar_hash_senha(senha)
    admin = usuario_repository.criar(
        nome=nome,
        email=email,
        senha_hash=senha_hash,
        perfil="ADMIN",
        secao_id=None,
    )
    print(f"Administrador criado com sucesso! ID: {admin['id']} | E-mail: {admin['email']}")


if __name__ == "__main__":
    criar_admin_inicial()