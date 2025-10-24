from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from typing import ClassVar as _ClassVar, Iterable as _Iterable, Mapping as _Mapping, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class PermissionRole(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    OWNER: _ClassVar[PermissionRole]
    ADMIN: _ClassVar[PermissionRole]
    EDITOR: _ClassVar[PermissionRole]
    NORMAL: _ClassVar[PermissionRole]
OWNER: PermissionRole
ADMIN: PermissionRole
EDITOR: PermissionRole
NORMAL: PermissionRole

class LoginRequest(_message.Message):
    __slots__ = ("token",)
    TOKEN_FIELD_NUMBER: _ClassVar[int]
    token: str
    def __init__(self, token: _Optional[str] = ...) -> None: ...

class AccountReply(_message.Message):
    __slots__ = ("id", "name", "role", "current_tenant_id", "status", "created_at", "current_tenant_name", "dataset_support", "tenant_account_id", "tenant_graph_server_endpoint", "tenant_graph_server_api_key")
    ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    ROLE_FIELD_NUMBER: _ClassVar[int]
    CURRENT_TENANT_ID_FIELD_NUMBER: _ClassVar[int]
    STATUS_FIELD_NUMBER: _ClassVar[int]
    CREATED_AT_FIELD_NUMBER: _ClassVar[int]
    CURRENT_TENANT_NAME_FIELD_NUMBER: _ClassVar[int]
    DATASET_SUPPORT_FIELD_NUMBER: _ClassVar[int]
    TENANT_ACCOUNT_ID_FIELD_NUMBER: _ClassVar[int]
    TENANT_GRAPH_SERVER_ENDPOINT_FIELD_NUMBER: _ClassVar[int]
    TENANT_GRAPH_SERVER_API_KEY_FIELD_NUMBER: _ClassVar[int]
    id: str
    name: str
    role: str
    current_tenant_id: str
    status: str
    created_at: float
    current_tenant_name: str
    dataset_support: bool
    tenant_account_id: str
    tenant_graph_server_endpoint: str
    tenant_graph_server_api_key: str
    def __init__(self, id: _Optional[str] = ..., name: _Optional[str] = ..., role: _Optional[str] = ..., current_tenant_id: _Optional[str] = ..., status: _Optional[str] = ..., created_at: _Optional[float] = ..., current_tenant_name: _Optional[str] = ..., dataset_support: bool = ..., tenant_account_id: _Optional[str] = ..., tenant_graph_server_endpoint: _Optional[str] = ..., tenant_graph_server_api_key: _Optional[str] = ...) -> None: ...

class TenantAccountReply(_message.Message):
    __slots__ = ("id", "name", "account_id")
    ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    ACCOUNT_ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    name: str
    account_id: str
    def __init__(self, id: _Optional[str] = ..., name: _Optional[str] = ..., account_id: _Optional[str] = ...) -> None: ...

class AccountsReply(_message.Message):
    __slots__ = ("accounts",)
    ACCOUNTS_FIELD_NUMBER: _ClassVar[int]
    accounts: _containers.RepeatedCompositeFieldContainer[AccountReply]
    def __init__(self, accounts: _Optional[_Iterable[_Union[AccountReply, _Mapping]]] = ...) -> None: ...

class TenantAccountsReply(_message.Message):
    __slots__ = ("tenant_accounts",)
    TENANT_ACCOUNTS_FIELD_NUMBER: _ClassVar[int]
    tenant_accounts: _containers.RepeatedCompositeFieldContainer[TenantAccountReply]
    def __init__(self, tenant_accounts: _Optional[_Iterable[_Union[TenantAccountReply, _Mapping]]] = ...) -> None: ...

class GetAccountRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class GetTenantAccountRequest(_message.Message):
    __slots__ = ("id", "tenant_id")
    ID_FIELD_NUMBER: _ClassVar[int]
    TENANT_ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    tenant_id: str
    def __init__(self, id: _Optional[str] = ..., tenant_id: _Optional[str] = ...) -> None: ...

class ListAccountRequest(_message.Message):
    __slots__ = ("tenant_id", "keyword")
    TENANT_ID_FIELD_NUMBER: _ClassVar[int]
    KEYWORD_FIELD_NUMBER: _ClassVar[int]
    tenant_id: str
    keyword: str
    def __init__(self, tenant_id: _Optional[str] = ..., keyword: _Optional[str] = ...) -> None: ...

class ListTenantAccountRequest(_message.Message):
    __slots__ = ("tenant_id", "keyword", "account_id")
    TENANT_ID_FIELD_NUMBER: _ClassVar[int]
    KEYWORD_FIELD_NUMBER: _ClassVar[int]
    ACCOUNT_ID_FIELD_NUMBER: _ClassVar[int]
    tenant_id: str
    keyword: str
    account_id: str
    def __init__(self, tenant_id: _Optional[str] = ..., keyword: _Optional[str] = ..., account_id: _Optional[str] = ...) -> None: ...

class GetTenantRequest(_message.Message):
    __slots__ = ("id",)
    ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    def __init__(self, id: _Optional[str] = ...) -> None: ...

class TenantReply(_message.Message):
    __slots__ = ("id", "name", "owner", "tenant_graph_server_endpoint", "tenant_graph_server_api_key")
    ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    OWNER_FIELD_NUMBER: _ClassVar[int]
    TENANT_GRAPH_SERVER_ENDPOINT_FIELD_NUMBER: _ClassVar[int]
    TENANT_GRAPH_SERVER_API_KEY_FIELD_NUMBER: _ClassVar[int]
    id: str
    name: str
    owner: str
    tenant_graph_server_endpoint: str
    tenant_graph_server_api_key: str
    def __init__(self, id: _Optional[str] = ..., name: _Optional[str] = ..., owner: _Optional[str] = ..., tenant_graph_server_endpoint: _Optional[str] = ..., tenant_graph_server_api_key: _Optional[str] = ...) -> None: ...

class GetDepartmentRequest(_message.Message):
    __slots__ = ("id", "tenant_id")
    ID_FIELD_NUMBER: _ClassVar[int]
    TENANT_ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    tenant_id: str
    def __init__(self, id: _Optional[str] = ..., tenant_id: _Optional[str] = ...) -> None: ...

class ListDepartmentRequest(_message.Message):
    __slots__ = ("tenant_id", "keyword", "tenant_account_id")
    TENANT_ID_FIELD_NUMBER: _ClassVar[int]
    KEYWORD_FIELD_NUMBER: _ClassVar[int]
    TENANT_ACCOUNT_ID_FIELD_NUMBER: _ClassVar[int]
    tenant_id: str
    keyword: str
    tenant_account_id: str
    def __init__(self, tenant_id: _Optional[str] = ..., keyword: _Optional[str] = ..., tenant_account_id: _Optional[str] = ...) -> None: ...

class DepartmentReply(_message.Message):
    __slots__ = ("id", "name", "parent_id", "level")
    ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    PARENT_ID_FIELD_NUMBER: _ClassVar[int]
    LEVEL_FIELD_NUMBER: _ClassVar[int]
    id: str
    name: str
    parent_id: str
    level: int
    def __init__(self, id: _Optional[str] = ..., name: _Optional[str] = ..., parent_id: _Optional[str] = ..., level: _Optional[int] = ...) -> None: ...

class DepartmentsReply(_message.Message):
    __slots__ = ("departments",)
    DEPARTMENTS_FIELD_NUMBER: _ClassVar[int]
    departments: _containers.RepeatedCompositeFieldContainer[DepartmentReply]
    def __init__(self, departments: _Optional[_Iterable[_Union[DepartmentReply, _Mapping]]] = ...) -> None: ...

class GetGroupRequest(_message.Message):
    __slots__ = ("id", "tenant_id")
    ID_FIELD_NUMBER: _ClassVar[int]
    TENANT_ID_FIELD_NUMBER: _ClassVar[int]
    id: str
    tenant_id: str
    def __init__(self, id: _Optional[str] = ..., tenant_id: _Optional[str] = ...) -> None: ...

class ListGroupRequest(_message.Message):
    __slots__ = ("tenant_id", "keyword", "tenant_account_id")
    TENANT_ID_FIELD_NUMBER: _ClassVar[int]
    KEYWORD_FIELD_NUMBER: _ClassVar[int]
    TENANT_ACCOUNT_ID_FIELD_NUMBER: _ClassVar[int]
    tenant_id: str
    keyword: str
    tenant_account_id: str
    def __init__(self, tenant_id: _Optional[str] = ..., keyword: _Optional[str] = ..., tenant_account_id: _Optional[str] = ...) -> None: ...

class GroupReply(_message.Message):
    __slots__ = ("id", "name")
    ID_FIELD_NUMBER: _ClassVar[int]
    NAME_FIELD_NUMBER: _ClassVar[int]
    id: str
    name: str
    def __init__(self, id: _Optional[str] = ..., name: _Optional[str] = ...) -> None: ...

class GroupsReply(_message.Message):
    __slots__ = ("groups",)
    GROUPS_FIELD_NUMBER: _ClassVar[int]
    groups: _containers.RepeatedCompositeFieldContainer[GroupReply]
    def __init__(self, groups: _Optional[_Iterable[_Union[GroupReply, _Mapping]]] = ...) -> None: ...
