from psycopg.errors import CheckViolation, ForeignKeyViolation, UniqueViolation

from app.database import conectar
from app.exceptions import AcessoNegadoError, ConflitoError, NaoEncontradoError
from app.repositories import (
    material_repository,
    movimentacao_repository,
    secao_repository,
    solicitacao_repository,
)
from app.schemas.solicitacao_schema import (
    SolicitacaoAprovar,
    SolicitacaoCreate,
    SolicitacaoRejeitar,
    StatusSolicitacao,
)



def criar_solicitacao(dados: SolicitacaoCreate, usuario_atual: dict):
    if (
        usuario_atual["perfil"] == "SOLICITANTE"
        and dados.secao_id != usuario_atual["secao_id"]
    ):
        raise AcessoNegadoError(
            "Você só pode abrir solicitações para a sua própria seção."
        )
    
    secao = secao_repository.buscar_por_id(dados.secao_id)
    if not secao:
        raise NaoEncontradoError(f"Seção com ID {dados.secao_id} não encontrada.")
    if not secao["ativo"]:
        raise ConflitoError(
            f"Seção com ID {dados.secao_id} está inativa e não pode abrir solicitações."
        )

    vistos = set()
    material_ids = []
    for item in dados.itens:
        if item.material_id in vistos:
            raise ConflitoError(
                f"Material ID {item.material_id} informado mais de uma vez na solicitação."
            )
        vistos.add(item.material_id)
        material_ids.append(item.material_id)

    materiais_encontrados = material_repository.buscar_por_ids(material_ids)
    materiais_por_id = {m["id"]: m for m in materiais_encontrados}

    for item in dados.itens:
        material = materiais_por_id.get(item.material_id)
        if not material:
            raise NaoEncontradoError(
                f"Material com ID {item.material_id} não encontrado."
            )
        if not material["ativo"]:
            raise ConflitoError(
                f"Material com ID {item.material_id} está inativo e não pode ser solicitado."
            )

    itens_dicts = [item.model_dump() for item in dados.itens]

    try:
        with conectar() as con:
            cabecalho = solicitacao_repository.criar_cabecalho(
                con, dados.secao_id, dados.solicitante, dados.observacao
            )
            itens_criados = solicitacao_repository.criar_itens(
                con, cabecalho["id"], itens_dicts
            )
            cabecalho["itens"] = itens_criados
            return cabecalho
    except ForeignKeyViolation:
        raise NaoEncontradoError("Seção ou material informado não existe.")
    except UniqueViolation:
        raise ConflitoError("Existem materiais duplicados na solicitação.")


def listar_solicitacoes(
    usuario_atual: dict,
    status: StatusSolicitacao | None = None,
    secao_id: int | None = None,
):
    if usuario_atual["perfil"] == "SOLICITANTE":
        if secao_id is not None and secao_id != usuario_atual["secao_id"]:
            raise AcessoNegadoError(
                "Você só pode consultar solicitações da sua própria seção."
            )
        secao_id = usuario_atual["secao_id"]

    return solicitacao_repository.listar(status=status, secao_id=secao_id)


def buscar_solicitacao_por_id(solicitacao_id: int, usuario_atual: dict):
    solicitacao = solicitacao_repository.buscar_por_id(solicitacao_id)
    if not solicitacao:
        raise NaoEncontradoError(
            f"Solicitação com ID {solicitacao_id} não encontrada."
        )

    if (
        usuario_atual["perfil"] == "SOLICITANTE"
        and solicitacao["secao_id"] != usuario_atual["secao_id"]
    ):
        raise AcessoNegadoError(
            "Você não tem permissão para visualizar solicitações de outra seção."
        )

    solicitacao["itens"] = solicitacao_repository.listar_itens(solicitacao_id)
    return solicitacao


def aprovar_solicitacao(solicitacao_id: int, dados: SolicitacaoAprovar):
    ids_enviados = set()
    for item in dados.itens:
        if item.material_id in ids_enviados:
            raise ConflitoError(
                f"Material ID {item.material_id} enviado mais de uma vez na aprovação."
            )
        ids_enviados.add(item.material_id)

    try:
        with conectar() as con:
            solicitacao = solicitacao_repository.buscar_por_id_com_trava(
                con, solicitacao_id
            )
            if not solicitacao:
                raise NaoEncontradoError(
                    f"Solicitação com ID {solicitacao_id} não encontrada."
                )

            if solicitacao["status"] != "PENDENTE":
                raise ConflitoError(
                    f"Solicitação #{solicitacao_id} está com status '{solicitacao['status']}' "
                    "e só pode ser aprovada quando estiver 'PENDENTE'."
                )

            itens_atuais = solicitacao_repository.listar_itens(
                solicitacao_id, con=con
            )
            itens_por_material = {
                item["material_id"]: item for item in itens_atuais
            }

            ids_do_pedido = set(itens_por_material.keys())
            extras = ids_enviados - ids_do_pedido
            if extras:
                raise ConflitoError(
                    f"Materiais que não pertencem à solicitação #{solicitacao_id}: {sorted(extras)}."
                )

            faltantes = ids_do_pedido - ids_enviados
            if faltantes:
                raise ConflitoError(
                    f"Todos os itens do pedido devem ser avaliados. Faltando material_id: {sorted(faltantes)}."
                )

            algum_aprovado = False
            for item in dados.itens:
                qtd_pedida = itens_por_material[item.material_id][
                    "quantidade_solicitada"
                ]
                if item.quantidade_aprovada > qtd_pedida:
                    raise ConflitoError(
                        f"Material ID {item.material_id}: quantidade aprovada ({item.quantidade_aprovada}) "
                        f"não pode superar a solicitada ({qtd_pedida})."
                    )
                if item.quantidade_aprovada > 0:
                    algum_aprovado = True

            if not algum_aprovado:
                raise ConflitoError(
                    "Pelo menos um item deve ter quantidade aprovada maior que zero. "
                    "Para negar o pedido inteiro, utilize a rota de rejeição."
                )

            for item in dados.itens:
                solicitacao_repository.atualizar_quantidade_aprovada(
                    con, solicitacao_id, item.material_id, item.quantidade_aprovada
                )

            atualizada = solicitacao_repository.atualizar_status_aprovada(
                con, solicitacao_id
            )
            atualizada["itens"] = solicitacao_repository.listar_itens(
                solicitacao_id, con=con
            )
            return atualizada
    except CheckViolation:
        raise ConflitoError(
            "Operação bloqueada pelas regras de validação da solicitação."
        )


def rejeitar_solicitacao(
    solicitacao_id: int,
    dados: SolicitacaoRejeitar | None = None,
):
    observacao = dados.observacao if dados else None

    with conectar() as con:
        solicitacao = solicitacao_repository.buscar_por_id_com_trava(
            con, solicitacao_id
        )
        if not solicitacao:
            raise NaoEncontradoError(
                f"Solicitação com ID {solicitacao_id} não encontrada."
            )

        if solicitacao["status"] != "PENDENTE":
            raise ConflitoError(
                f"Solicitação #{solicitacao_id} está com status '{solicitacao['status']}' "
                "e só pode ser rejeitada quando estiver 'PENDENTE'."
            )

        rejeitada = solicitacao_repository.atualizar_status_rejeitada(
            con, solicitacao_id, observacao
        )
        rejeitada["itens"] = solicitacao_repository.listar_itens(
            solicitacao_id, con=con
        )
        return rejeitada


def entregar_solicitacao(solicitacao_id: int):
    try:
        with conectar() as con:
            solicitacao = solicitacao_repository.buscar_por_id_com_trava(
                con, solicitacao_id
            )
            if not solicitacao:
                raise NaoEncontradoError(
                    f"Solicitação com ID {solicitacao_id} não encontrada."
                )

            if solicitacao["status"] != "APROVADA":
                raise ConflitoError(
                    f"Solicitação #{solicitacao_id} está com status '{solicitacao['status']}' "
                    "e só pode ser entregue quando estiver 'APROVADA'."
                )

            # listar_itens já ordena por material_id, evitando deadlock entre entregas simultâneas
            itens = solicitacao_repository.listar_itens(solicitacao_id, con=con)

            for item in itens:
                qtd = item["quantidade_aprovada"] or 0
                if qtd == 0:
                    continue

                material = material_repository.buscar_por_id_com_trava(
                    con, item["material_id"]
                )
                if not material:
                    raise NaoEncontradoError(
                        f"Material com ID {item['material_id']} não encontrado."
                    )
                if not material["ativo"]:
                    raise ConflitoError(
                        f"Material com ID {item['material_id']} está inativo e não pode ser entregue."
                    )
                if material["saldo_atual"] < qtd:
                    raise ConflitoError(
                        f"Saldo insuficiente para o material ID {item['material_id']}. "
                        f"Saldo atual: {material['saldo_atual']}, aprovado para entrega: {qtd}."
                    )

                material_repository.atualizar_saldo(con, item["material_id"], -qtd)
                movimentacao_repository.criar(
                    con,
                    item["material_id"],
                    "SAIDA",
                    qtd,
                    f"Entrega da solicitação #{solicitacao_id}",
                )

            entregue = solicitacao_repository.atualizar_status_entregue(
                con, solicitacao_id
            )
            entregue["itens"] = itens
            return entregue
    except CheckViolation:
        raise ConflitoError(
            "Entrega bloqueada pelas regras de integridade do estoque."
        )   