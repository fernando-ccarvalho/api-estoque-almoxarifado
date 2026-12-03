from app.repositories import secao_repository


def test_health_check(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_rota_protegida_sem_token_retorna_401(client):
    resp = client.get("/categorias/")
    assert resp.status_code == 401


def test_login_valido_e_rota_me(client, criar_usuario_com_header):
    criar_usuario_com_header(
        nome="Fernando",
        email="fernando@teste.com",
        perfil="ADMIN",
        senha="MinhaSenha#123",
    )

    # OAuth2PasswordRequestForm recebe dados de formulário (data=), não json=
    resp_login = client.post(
        "/autenticacao/login",
        data={"username": "fernando@teste.com", "password": "MinhaSenha#123"},
    )
    assert resp_login.status_code == 200
    token = resp_login.json()["access_token"]

    resp_me = client.get(
        "/autenticacao/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert resp_me.status_code == 200
    assert resp_me.json()["email"] == "fernando@teste.com"
    assert resp_me.json()["perfil"] == "ADMIN"


def test_login_senha_incorreta_retorna_401(client, criar_usuario_com_header):
    criar_usuario_com_header(
        nome="Fernando",
        email="fernando@teste.com",
        perfil="ADMIN",
        senha="MinhaSenha#123",
    )

    resp = client.post(
        "/autenticacao/login",
        data={"username": "fernando@teste.com", "password": "SenhaErrada"},
    )
    assert resp.status_code == 401


def test_solicitante_bloqueado_em_rotas_restritas(client, headers_solicitante):
    assert (
        client.post(
            "/categorias/",
            json={"nome": "Bananas", "descricao": "Teste"},
            headers=headers_solicitante,
        ).status_code
        == 403
    )
    assert (
        client.get("/usuarios/", headers=headers_solicitante).status_code
        == 403
    )
    assert (
        client.get(
            "/relatorios/consumo", headers=headers_solicitante
        ).status_code
        == 403
    )


def test_solicitante_nao_acessa_outra_secao(client, headers_solicitante):
    outra_secao = secao_repository.criar("Manutenção", "Equipe predial")

    resp_criar = client.post(
        "/solicitacoes/",
        json={
            "secao_id": outra_secao["id"],
            "solicitante": "Bananinha",
            "itens": [{"material_id": 1, "quantidade_solicitada": 2}],
        },
        headers=headers_solicitante,
    )
    assert resp_criar.status_code == 403

    resp_listar = client.get(
        f"/solicitacoes/?secao_id={outra_secao['id']}",
        headers=headers_solicitante,
    )
    assert resp_listar.status_code == 403