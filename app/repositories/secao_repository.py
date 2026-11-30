from psycopg.rows import dict_row

from app.database import conectar


def criar(nome: str, descricao: str | None):
    with conectar() as con:
        with con.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                INSERT INTO secoes (nome, descricao)
                VALUES (%s, %s)
                RETURNING id, nome, descricao, ativo;
                """,
                (nome, descricao),
            )
            return cur.fetchone()


def listar_todas(apenas_ativos: bool = True):
    with conectar() as con:
        with con.cursor(row_factory=dict_row) as cur:
            if apenas_ativos:
                cur.execute(
                    """
                    SELECT id, nome, descricao, ativo
                    FROM secoes
                    WHERE ativo = TRUE
                    ORDER BY id;
                    """
                )
            else:
                cur.execute(
                    """
                    SELECT id, nome, descricao, ativo
                    FROM secoes
                    ORDER BY id;
                    """
                )
            return cur.fetchall()


def buscar_por_id(secao_id: int):
    with conectar() as con:
        with con.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT id, nome, descricao, ativo
                FROM secoes
                WHERE id = %s;
                """,
                (secao_id,),
            )
            return cur.fetchone()


def buscar_por_nome(nome: str):
    with conectar() as con:
        with con.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT id, nome, descricao, ativo
                FROM secoes
                WHERE LOWER(nome) = LOWER(%s);
                """,
                (nome,),
            )
            return cur.fetchone()


def atualizar(secao_id: int, nome: str, descricao: str | None):
    with conectar() as con:
        with con.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                UPDATE secoes
                SET nome = %s, descricao = %s
                WHERE id = %s
                RETURNING id, nome, descricao, ativo;
                """,
                (nome, descricao, secao_id),
            )
            return cur.fetchone()


def inativar(secao_id: int):
    with conectar() as con:
        with con.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                UPDATE secoes
                SET ativo = FALSE
                WHERE id = %s
                RETURNING id, nome, descricao, ativo;
                """,
                (secao_id,),
            )
            return cur.fetchone()