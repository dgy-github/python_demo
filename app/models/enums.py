import enum


class TenantAccountRole(enum.StrEnum):
    OWNER = "owner"
    ADMIN = "admin"
    EDITOR = "editor"
    NORMAL = "normal"


class DatasetPermissionRole(enum.StrEnum):
    # 同 TenantAccountRole
    OWNER = "owner"
    ADMIN = "admin"
    EDITOR = "editor"
    NORMAL = "normal"


class ModelType(enum.StrEnum):
    LLM = "llm"
    TEXT_EMBEDDING = "text-embedding"
    RERANK = "rerank"
    SPEECH2TEXT = "speech2text"
    MODERATION = "moderation"
    TTS = "tts"
    TEXT2IMG = "text2img"


class DatasetPlatform(enum.StrEnum):
    """RAG平台"""
    DEFAULT = "default"
    DIFY = "dify"


class FileSource(enum.StrEnum):
    LOCAL = "local"
    FEISHU = "feishu"


class MetadataType(enum.StrEnum):
    STRING = "string"
    INTEGER = "integer"


class MetadataSource(enum.StrEnum):
    CUSTOM = "custom"
    DATASET_EXTRACT = "dataset_extract"


class NodeFrom(enum.StrEnum):
    NORMAL = "normal"
    GRAPH = "graph"

class RetrievalType(enum.StrEnum):
    # 向量余弦值计算(Milvus)
    EMBEDDING = "embedding"
    # 全文检索(Milvus)
    FULL_TEXT = "full_text"
    # 混合检索(Milvus)
    HYBRID = "hybrid"
    # 最大边际相关性(Milvus)
    MMR = "mmr"
    # 知识图谱检索
    GRAPH = "graph"

class RetrievalWay(enum.StrEnum):
    BUILTIN = "builtin"
    CUSTOM = "custom"