class AppException(Exception):
    """Base exception class for the application"""
    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

class NotFoundException(AppException):
    """Raised when a resource is not found"""
    def __init__(self, message: str = "Resource not found"):
        super().__init__(message, 404)

class DuplicateEntryException(AppException):
    """Raised when a duplicate entry is detected"""
    def __init__(self, message: str = "Duplicate entry"):
        super().__init__(message, 400)

class AuthenticationException(AppException):
    """Raised when authentication fails"""
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, 401)

class AuthorizationException(AppException):
    """Raised when authorization fails"""
    def __init__(self, message: str = "Not authorized"):
        super().__init__(message, 403)

class ValidationException(AppException):
    """Raised when validation fails"""
    def __init__(self, message: str = "Validation failed"):
        super().__init__(message, 422)