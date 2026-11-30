from psycopg.rows import dict_row

from app.database import conectar


def criar_cabecalho(
    con,
    secao_id: int,
    solicitante: str,
    observacao: str | None,
):
    with con.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            INSERT INTO solicitacoes (secao_id, solicitante, observacao)
            VALUES (%s, %s, %s)
            RETURNING
                id, secao_id, solicitante, status, observacao,
                criada_em, avaliada_em, entregue_em;
            """,
            (secao_id, solicitante, observacao),
        )
        return cur.fetchone()


def criar_itens(con, solicitacao_id: int, itens: list[dict]):
    criados = []
    with con.cursor(row_factory=dict_row) as cur:
        for item in itens:
            cur.execute(
                """
                INSERT INTO itens_solicitacao (
                    solicitacao_id, material_id, quantidade_solicitada
                )
                VALUES (%s, %s, %s)
                RETURNING
                    id, material_id, quantidade_solicitada, quantidade_aprovada;
                """,
                (
                    solicitacao_id,
                    item["material_id"],
                    item["quantidade_solicitada"],
                ),
            )
            criados.append(cur.fetchone())
    return criados


def listar(
    status: str | None = None,
    secao_id: int | None = None,
):
    condicoes = []
    parametros = []

    if status is not None:
        condicoes.append("status = %s")
        parametros.append(status)

    if secao_id is not None:
        condicoes.append("secao_id = %s")
        parametros.append(secao_id)

    where_sql = ""
    if condicoes:
        where_sql = "WHERE " + " AND ".join(condicoes)

    query = f"""
        SELECT
            id, secao_id, solicitante, status, observacao,
            criada_em, avaliada_em, entregue_em
        FROM solicitacoes
        {where_sql}
        ORDER BY criada_em DESC, id DESC;
    """

    with conectar() as con:
        with con.cursor(row_factory=dict_row) as cur:
            cur.execute(query, tuple(parametros))
            return cur.fetchall()


def buscar_por_id(solicitacao_id: int):
    with conectar() as con:
        with con.cursor(row_factory=dict_row) as cur:
            cur.execute(
                """
                SELECT
                    id, secao_id, solicitante, status, observacao,
                    criada_em, avaliada_em, entregue_em
                FROM solicitacoes
                WHERE id = %s;
                """,
                (solicitacao_id,),
            )
            return cur.fetchone()


def buscar_por_id_com_trava(con, solicitacao_id: int):
    with con.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            SELECT
                id, secao_id, solicitante, status, observacao,
                criada_em, avaliada_em, entregue_em
            FROM solicitacoes
            WHERE id = %s
            FOR UPDATE;
            """,
            (solicitacao_id,),
        )
        return cur.fetchone()


def listar_itens(solicitacao_id: int, con=None):
    query = """
        SELECT
            id, material_id, quantidade_solicitada, quantidade_aprovada
        FROM itens_solicitacao
        WHERE solicitacao_id = %s
        ORDER BY material_id;
    """
    if con is not None:
        with con.cursor(row_factory=dict_row) as cur:
            cur.execute(query, (solicitacao_id,))
            return cur.fetchall()

    with conectar() as nova_con:
        with nova_con.cursor(row_factory=dict_row) as cur:
            cur.execute(query, (solicitacao_id,))
            return cur.fetchall()


def atualizar_quantidade_aprovada(
    con,
    solicitacao_id: int,
    material_id: int,
    quantidade_aprovada: int,
):
    with con.cursor() as cur:
        cur.execute(
            """
            UPDATE itens_solicitacao
            SET quantidade_aprovada = %s
            WHERE solicitacao_id = %s AND material_id = %s;
            """,
            (quantidade_aprovada, solicitacao_id, material_id),
        )


def atualizar_status_aprovada(con, solicitacao_id: int):
    with con.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            UPDATE solicitacoes
            SET status = 'APROVADA',
                avaliada_em = CURRENT_TIMESTAMP
            WHERE id = %s
            RETURNING
                id, secao_id, solicitante, status, observacao,
                criada_em, avaliada_em, entregue_em;
            """,
            (solicitacao_id,),
        )
        return cur.fetchone()


def atualizar_status_rejeitada(
    con,
    solicitacao_id: int,
    observacao: str | None,
):
    with con.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            UPDATE solicitacoes
            SET status = 'REJEITADA',
                avaliada_em = CURRENT_TIMESTAMP,
                observacao = COALESCE(%s, observacao)
            WHERE id = %s
            RETURNING
                id, secao_id, solicitante, status, observacao,
                criada_em, avaliada_em, entregue_em;
            """,
            (observacao, solicitacao_id),
        )
        return cur.fetchone()


def atualizar_status_entregue(con, solicitacao_id: int):
    with con.cursor(row_factory=dict_row) as cur:
        cur.execute(
            """
            UPDATE solicitacoes
            SET status = 'ENTREGUE',
                entregue_em = CURRENT_TIMESTAMP
            WHERE id = %s
            RETURNING
                id, secao_id, solicitante, status, observacao,
                criada_em, avaliada_em, entregue_em;
            """,
            (solicitacao_id,),
        )
        return cur.fetchone()