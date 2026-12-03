import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Sobrescreve DB_NAME antes de importar a aplicação para isolar os testes
os.environ["DB_NAME"] = os.getenv("TEST_DB_NAME", "almoxarifado_test")
os.environ.setdefault(
    "JWT_SECRET_KEY",
    "chave-secreta-exclusiva-para-testes-automatizados-0123456789",
)

import pytest
from fastapi.testclient import TestClient

from app.database import conectar
from app.main import app
from app.repositories import secao_repository, usuario_repository
from app.security import criar_token_acesso, gerar_hash_senha

PASTA_SQL = Path(__file__).resolve().parent.parent / "sql"


@pytest.fixture(scope="session", autouse=True)
def preparar_banco_teste():
    db_name = os.environ["DB_NAME"]
    if "test" not in db_name.lower():
        raise RuntimeError(
            f"Abortado por segurança: DB_NAME='{db_name}' não é um banco de testes."
        )

    arquivos_sql = sorted(PASTA_SQL.glob("*.sql"))
    with conectar() as con:
        with con.cursor() as cur:
            for arquivo in arquivos_sql:
                cur.execute(arquivo.read_text(encoding="utf-8"))


@pytest.fixture(autouse=True)
def limpar_banco():
    with conectar() as con:
        with con.cursor() as cur:
            cur.execute(
                """
                TRUNCATE TABLE
                    usuarios,
                    itens_solicitacao,
                    solicitacoes,
                    movimentacoes,
                    materiais,
                    categorias,
                    secoes
                RESTART IDENTITY CASCADE;
                """
            )


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def criar_usuario_com_header():
    def _criar(
        nome: str,
        email: str,
        perfil: str,
        secao_id: int | None = None,
        senha: str = "SenhaForte#123",
    ):
        usuario = usuario_repository.criar(
            nome=nome,
            email=email,
            senha_hash=gerar_hash_senha(senha),
            perfil=perfil,
            secao_id=secao_id,
        )
        token = criar_token_acesso(
            usuario_id=usuario["id"],
            perfil=usuario["perfil"],
        )
        return usuario, {"Authorization": f"Bearer {token}"}

    return _criar


@pytest.fixture
def secao_ti():
    return secao_repository.criar("TI", "Tecnologia da Informação")


@pytest.fixture
def headers_admin(criar_usuario_com_header):
    _, headers = criar_usuario_com_header(
        nome="Admin Teste",
        email="admin@teste.com",
        perfil="ADMIN",
    )
    return headers


@pytest.fixture
def headers_almoxarife(criar_usuario_com_header):
    _, headers = criar_usuario_com_header(
        nome="Almoxarife Teste",
        email="almoxarife@teste.com",
        perfil="ALMOXARIFE",
    )
    return headers


@pytest.fixture
def headers_solicitante(criar_usuario_com_header, secao_ti):
    _, headers = criar_usuario_com_header(
        nome="Solicitante TI",
        email="solicitante@teste.com",
        perfil="SOLICITANTE",
        secao_id=secao_ti["id"],
    )
    return headers