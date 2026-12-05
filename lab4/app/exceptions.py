class AppError(Exception):
    status_code = 500
    code = "internal_error"
    message = "Внутренняя ошибка"
    def __init__(self, message=None, details=None):
        if message: self.message = message
        self.details = details or {}
        super().__init__(self.message)

class NotFoundError(AppError):
    status_code = 404; code = "not_found"; message = "Не найдено"

class ConflictError(AppError):
    status_code = 409; code = "conflict"; message = "Конфликт"

class BusinessRuleError(AppError):
    status_code = 422; code = "business_rule_violation"; message = "Нарушено правило"