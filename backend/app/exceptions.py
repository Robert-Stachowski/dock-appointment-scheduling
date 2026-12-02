class AppException(Exception):
    """Bazowy wyjątek aplikacji."""

    def __init__(self, message: str, error_code: str, field: str | None = None):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.field = field


class DuplicateException(AppException):
    """Zasób już istnieje."""

    def __init__(self, resource: str, field: str):
        super().__init__(
            message=f"{resource} już istnieje",
            error_code="DUPLICATE",
            field=field,
        )
