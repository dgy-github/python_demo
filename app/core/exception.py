class CustomException(Exception):
    """自定义异常"""

    def __init__(self, http_code: int, error_code: str = 'internal_server_error', detail: str = '系统异常,请稍后再试'):
        self.http_code = http_code
        self.error_code = error_code
        self.detail = detail


class BadRequestException(CustomException):
    def __init__(self, detail: str = ''):
        if not detail:
            detail = "参数异常"

        super().__init__(http_code=400, error_code="bad_request", detail=detail)


class OperationFailedException(CustomException):
    def __init__(self, detail: str = ''):
        if not detail:
            detail = "操作失败"
        super().__init__(http_code=400, error_code="operation_failed", detail=detail)


class NotSupportException(CustomException):
    def __init__(self, detail: str = ''):
        if not detail:
            detail = "尚不支持"
        super().__init__(http_code=400, error_code="not_support", detail=detail)


class DataAlreadyExistsException(CustomException):
    def __init__(self, detail: str = ''):
        if not detail:
            detail = "数据已存在"
        super().__init__(http_code=400, error_code="data_already_exists", detail=detail)


class DataNotExistsException(CustomException):
    def __init__(self, detail: str = ''):
        if not detail:
            detail = "数据不存在"
        super().__init__(http_code=400, error_code="data_not_exists", detail=detail)


class PermissionDeniedException(CustomException):
    def __init__(self, detail: str = ''):
        if not detail:
            detail = "权限不足"

        super().__init__(http_code=400, error_code="permission_denied", detail=detail)


class UnauthorizedException(CustomException):
    def __init__(self, detail: str = ''):
        if not detail:
            detail = "未授权"

        super().__init__(http_code=401, error_code="unauthorized", detail=detail)
