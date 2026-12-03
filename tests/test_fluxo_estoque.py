def test_nao_permite_saldo_negativo(client, headers_almoxarife):
    cat = client.post(
        "/categorias/",
        json={"nome": "Elétrica", "descricao": "Cabos e disjuntores"},
        headers=headers_almoxarife,
    ).json()

    mat = client.post(
        "/materiais/",
        json={
            "sku": "ELE-001",
            "nome": "Cabo Flexível 2.5mm",
            "categoria_id": cat["id"],
            "unidade_medida": "m",
            "estoque_minimo": 5,
        },
        headers=headers_almoxarife,
    ).json()

    resp_entrada = client.post(
        "/movimentacoes/",
        json={
            "material_id": mat["id"],
            "tipo": "ENTRADA",
            "quantidade": 10,
            "observacao": "Reposição inicial",
        },
        headers=headers_almoxarife,
    )
    assert resp_entrada.status_code == 201

    resp_saida_invalida = client.post(
        "/movimentacoes/",
        json={
            "material_id": mat["id"],
            "tipo": "SAIDA",
            "quantidade": 15,
            "observacao": "Tentativa acima do saldo",
        },
        headers=headers_almoxarife,
    )
    assert resp_saida_invalida.status_code == 409

    mat_atualizado = client.get(
        f"/materiais/{mat['id']}",
        headers=headers_almoxarife,
    ).json()
    assert mat_atualizado["saldo_atual"] == 10


def test_fluxo_completo_solicitacao_entrega_e_relatorio(
    client,
    secao_ti,
    headers_admin,
    headers_almoxarife,
    headers_solicitante,
):
    # 1. Cadastra categoria e dois materiais
    cat = client.post(
        "/categorias/",
        json={"nome": "Informática", "descricao": "Periféricos e cabos"},
        headers=headers_admin,
    ).json()

    cabo = client.post(
        "/materiais/",
        json={
            "sku": "INF-001",
            "nome": "Cabo de Rede Cat6",
            "categoria_id": cat["id"],
            "unidade_medida": "m",
            "estoque_minimo": 5,
        },
        headers=headers_admin,
    ).json()

    conector = client.post(
        "/materiais/",
        json={
            "sku": "INF-002",
            "nome": "Conector RJ45",
            "categoria_id": cat["id"],
            "unidade_medida": "un",
            "estoque_minimo": 10,
        },
        headers=headers_admin,
    ).json()

    # 2. Abastece estoque
    client.post(
        "/movimentacoes/",
        json={"material_id": cabo["id"], "tipo": "ENTRADA", "quantidade": 20},
        headers=headers_almoxarife,
    )
    client.post(
        "/movimentacoes/",
        json={
            "material_id": conector["id"],
            "tipo": "ENTRADA",
            "quantidade": 10,
        },
        headers=headers_almoxarife,
    )

    # 3. Solicitante abre pedido na própria seção
    resp_pedido = client.post(
        "/solicitacoes/",
        json={
            "secao_id": secao_ti["id"],
            "solicitante": "Solicitante TI",
            "itens": [
                {"material_id": cabo["id"], "quantidade_solicitada": 10},
                {"material_id": conector["id"], "quantidade_solicitada": 5},
            ],
        },
        headers=headers_solicitante,
    )
    assert resp_pedido.status_code == 201
    solicitacao_id = resp_pedido.json()["id"]

    # 4. Admin aprova parcialmente (6 cabos e 0 conectores)
    resp_aprovar = client.patch(
        f"/solicitacoes/{solicitacao_id}/aprovar",
        json={
            "itens": [
                {"material_id": cabo["id"], "quantidade_aprovada": 6},
                {"material_id": conector["id"], "quantidade_aprovada": 0},
            ]
        },
        headers=headers_admin,
    )
    assert resp_aprovar.status_code == 200
    assert resp_aprovar.json()["status"] == "APROVADA"

    # 5. Almoxarife entrega e baixa o estoque automaticamente
    resp_entregar = client.patch(
        f"/solicitacoes/{solicitacao_id}/entregar",
        headers=headers_almoxarife,
    )
    assert resp_entregar.status_code == 200
    assert resp_entregar.json()["status"] == "ENTREGUE"

    # Não pode entregar duas vezes
    resp_duplicada = client.patch(
        f"/solicitacoes/{solicitacao_id}/entregar",
        headers=headers_almoxarife,
    )
    assert resp_duplicada.status_code == 409

    # Confere saldos finais (20 - 6 = 14; conector continua 10)
    assert (
        client.get(
            f"/materiais/{cabo['id']}", headers=headers_almoxarife
        ).json()["saldo_atual"]
        == 14
    )
    assert (
        client.get(
            f"/materiais/{conector['id']}", headers=headers_almoxarife
        ).json()["saldo_atual"]
        == 10
    )

    # 6. Confere relatório SQL (só entra o cabo; conector zerado fica de fora)
    resp_relatorio = client.get(
        "/relatorios/consumo",
        headers=headers_almoxarife,
    )
    assert resp_relatorio.status_code == 200
    dados = resp_relatorio.json()
    assert len(dados) == 1
    assert dados[0]["secao_nome"] == "TI"
    assert dados[0]["material_sku"] == "INF-001"
    assert dados[0]["total_consumido"] == 6
    assert dados[0]["quantidade_entregas"] == 1

    # 7. Valida erro 400 para datas invertidas no relatório
    resp_datas_invalidas = client.get(
        "/relatorios/consumo?data_inicio=2026-12-10&data_fim=2026-12-01",
        headers=headers_almoxarife,
    )
    assert resp_datas_invalidas.status_code == 400