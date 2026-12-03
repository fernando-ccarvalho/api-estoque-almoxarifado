from datetime import date, timedelta

from psycopg.rows import dict_row

from app.database import conectar


def consumo_por_secao(
    data_inicio: date | None = None,
    data_fim: date | None = None,
    secao_id: int | None = None,
):
    condicoes = [
        "s.status = 'ENTREGUE'",
        "i.quantidade_aprovada > 0",
    ]
    parametros = []

    if data_inicio is not None:
        condicoes.append("s.entregue_em >= %s")
        parametros.append(data_inicio)

    if data_fim is not None:
        condicoes.append("s.entregue_em < %s")
        parametros.append(data_fim + timedelta(days=1))

    if secao_id is not None:
        condicoes.append("s.secao_id = %s")
        parametros.append(secao_id)

    where_sql = "WHERE " + " AND ".join(condicoes)

    query = f"""
        SELECT
            sec.id AS secao_id,
            sec.nome AS secao_nome,
            m.id AS material_id,
            m.sku AS material_sku,
            m.nome AS material_nome,
            m.unidade_medida,
            SUM(i.quantidade_aprovada) AS total_consumido,
            COUNT(s.id) AS quantidade_entregas
        FROM solicitacoes s
        JOIN itens_solicitacao i ON i.solicitacao_id = s.id
        JOIN secoes sec ON sec.id = s.secao_id
        JOIN materiais m ON m.id = i.material_id
        {where_sql}
        GROUP BY
            sec.id, sec.nome, m.id, m.sku, m.nome, m.unidade_medida
        ORDER BY
            sec.nome ASC,
            total_consumido DESC,
            m.nome ASC;
    """

    with conectar() as con:
        with con.cursor(row_factory=dict_row) as cur:
            cur.execute(query, tuple(parametros))
            return cur.fetchall()