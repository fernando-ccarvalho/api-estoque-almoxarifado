from datetime import date

from app.exceptions import AppError, NaoEncontradoError
from app.repositories import relatorio_repository, secao_repository


def consumo_por_secao(
    data_inicio: date | None = None,
    data_fim: date | None = None,
    secao_id: int | None = None,
):
    if data_inicio and data_fim and data_inicio > data_fim:
        raise AppError(
            "A data inicial não pode ser maior que a data final.",
            status_code=400,
        )

    if secao_id is not None:
        secao = secao_repository.buscar_por_id(secao_id)
        if not secao:
            raise NaoEncontradoError(
                f"Seção com ID {secao_id} não encontrada."
            )

    return relatorio_repository.consumo_por_secao(
        data_inicio=data_inicio,
        data_fim=data_fim,
        secao_id=secao_id,
    )