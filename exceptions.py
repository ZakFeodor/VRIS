class NotAuthenticatedError(Exception):
    def __init__(self, message: str = "Необходима авторизация", status_code: int = 401):
        """Создает ошибку отсутствующей авторизации

        Args:
            message: Текст ошибки
            status_code: HTTP код ответа

        """
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

class ForbiddenError(Exception):
    def __init__(self, message: str = "Доступ запрещен", status_code: int = 403):
        """Создает ошибку запрета доступа

        Args:
            message: Текст ошибки
            status_code: HTTP код ответа
        """
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)