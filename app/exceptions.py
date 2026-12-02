class AppError(Exception):
    def __init__(self, mensagem: str, status_code: int = 400):
        self.mensagem = mensagem
        self.status_code = status_code
        super().__init__(mensagem)


class NaoEncontradoError(AppError):
    def __init__(self, mensagem: str):
        super().__init__(mensagem, status_code=404)


class ConflitoError(AppError):
    def __init__(self, mensagem: str):
        super().__init__(mensagem, status_code=409)


class NaoAutenticadoError(AppError):
    def __init__(self, mensagem: str = "Não autenticado."):
        super().__init__(mensagem, status_code=401)


class AcessoNegadoError(AppError):
    def __init__(self, mensagem: str = "Você não tem permissão para executar esta ação."):
        super().__init__(mensagem, status_code=403)