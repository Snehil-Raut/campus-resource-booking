class AppException(Exception):
    def __init__(self, message: str, status_code: int):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


# keeping the exceptions generic, and details passed via messages
class NotFoundError(AppException):
    def __init__(self, message: str):
        super().__init__(message, 404)


class ConflictError(AppException):
    def __init__(self, message: str):
        super().__init__(message, 409)


class ForbiddenError(AppException):
    def __init__(self, message: str):
        super().__init__(message, 403)


class BusinessRuleError(AppException):
    def __init__(self, message: str):
        super().__init__(message, 400)


class ServiceUnavailableError(AppException):
    def __init__(self, message: str):
        super().__init__(message, 503)


class UnauthorizedError(AppException):
    def __init__(self, message: str):
        super().__init__(message, 401)
