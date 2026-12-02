from psycopg.rows import dict_row

from app.database import conectar


def criar(
    nome: str,
    email: str,
    senha_hash: str,
    perfil: str,
    secao_id: int | None = None,
):
    with conectar() as con:
        with con.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                INSERT INTO usuarios (nome, email, senha_hash, perfil, secao_id)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, nome, email, perfil, secao_id, ativo, criado_em;
                """,
                (nome, email, senha_hash, perfil, secao_id),
            )
            return cur.fetchone()


def listar_todos(apenas_ativos: bool = True):
    with conectar() as con:
        with con.cursor(row_factory=dict_row) as cur:
            if apenas_ativos:
                cur.execute(
                    """
                    SELECT id, nome, email, perfil, secao_id, ativo, criado_em
                    FROM usuarios
                    WHERE ativo = TRUE
                    ORDER BY id;
                    """
                )
            else:
                cur.execute(
                    """
                    SELECT id, nome, email, perfil, secao_id, ativo, criado_em
                    FROM usuarios
                    ORDER BY id;
                    """
                )
            return cur.fetchall()


def buscar_por_id(usuario_id: int):
    with conectar() as con:
        with con.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT id, nome, email, perfil, secao_id, ativo, criado_em
                FROM usuarios
                WHERE id = %s;
                """,
                (usuario_id,),
            )
            return cur.fetchone()


def buscar_por_email(email: str):
    with conectar() as con:
        with con.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT
                    id, nome, email, senha_hash, perfil, secao_id, ativo, criado_em
                FROM usuarios
                WHERE LOWER(email) = LOWER(%s);
                """,
                (email,),
            )
            return cur.fetchone()


def inativar(usuario_id: int):
    with conectar() as con:
        with con.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                UPDATE usuarios
                SET ativo = FALSE
                WHERE id = %s
                RETURNING id, nome, email, perfil, secao_id, ativo, criado_em;
                """,
                (usuario_id,),
            )
            return cur.fetchone()