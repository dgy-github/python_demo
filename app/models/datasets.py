import enum
from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import field_serializer
from sqlalchemy import Column, Text
from sqlmodel import Field, Relationship, SQLModel

from app.lib.snowflake import next_id
from app.models.base import SnowflakeSQLModel
from pydantic import computed_field,ConfigDict
from app.configs import app_config

class FileSource(enum.StrEnum):
    """文件来源"""
    LOCAL = "local"
    URL = "url"


class EnableStatus(enum.StrEnum):
    """启用状态"""
    ENABLE = "enable"
    DISABLE = "disable"


class DocumentStatus(enum.StrEnum):
    """文档处理状态"""
    PARSE = "parse"
    PARSING = "parsing"
    CHUNKING = "chunking"
    EMBEDDING = "embedding"
    FINISH = "finish"
    ERROR = "error"


class ImageType(enum.StrEnum):
    """图片类型"""
    MAIN = "main"  # 主图
    AUXILIARY = "auxiliary"  # 辅图
    OTHER = "other"

class UploadFileBase(SQLModel):
    """上传文件基础模型"""
    name: str = Field(max_length=255, nullable=False)
    size: int = Field(nullable=False)
    extension: str = Field(max_length=255, nullable=False)
    mime_type: str = Field(max_length=255, nullable=True)


class UploadFile(SnowflakeSQLModel, UploadFileBase, table=True):
    """上传文件表"""
    __tablename__ = "upload_files"

    key: str = Field(max_length=255, nullable=False)
    hash: Optional[str] = Field(max_length=255, nullable=True)
    source_url: str = Field(sa_column=Column(Text), default="")
    source: FileSource = Field(max_length=32, nullable=True, default=FileSource.LOCAL)

    document: Optional["Document"] = Relationship(back_populates="upload_file")
    fabric_images: list["FabricImage"] = Relationship(back_populates="upload_file")


class DocumentBase(SQLModel):
    """文档基础模型"""
    upload_file_id: str = Field(max_length=255, nullable=False, foreign_key="upload_files.id")
    name: str = Field(max_length=255, nullable=False)
    parse_status: DocumentStatus = Field(max_length=64, nullable=False, default=DocumentStatus.PARSE)
    status: EnableStatus = Field(max_length=64, nullable=False, default=EnableStatus.ENABLE)


class Document(SnowflakeSQLModel, DocumentBase, table=True):
    """文档表"""
    __tablename__ = "documents"

    batch_id: str = Field(max_length=64, default_factory=next_id, nullable=False)
    character_count: int = Field(default=0)
    last_error_msg: str = Field(sa_column=Column(Text), default="")

    upload_file: "UploadFile" = Relationship(back_populates="document")


# ==================== 新增：面料图片关联表 ====================

class FabricImageBase(SQLModel):
    """面料图片基础模型"""
    fabric_attribute_id: str = Field(
        max_length=255,
        nullable=False,
        foreign_key="fabric_attributes.id",
        description="面料属性ID"
    )
    upload_file_id: str = Field(
        max_length=255,
        nullable=False,
        foreign_key="upload_files.id",
        description="上传文件ID"
    )
    image_type: ImageType = Field(
        max_length=32,
        nullable=False,
        description="图片类型: main-主图, auxiliary-辅图"
    )
    sort_order: int = Field(
        default=0,
        nullable=False,
        description="排序顺序，数字越小越靠前"
    )


class FabricImage(SnowflakeSQLModel, FabricImageBase, table=True):
    """面料图片关联表"""
    __tablename__ = "fabric_images"

    description: Optional[str] = Field(
        max_length=500,
        nullable=True,
        default=None,
        description="图片描述"
    )

    # 关系
    fabric_attribute: "FabricAttribute" = Relationship(back_populates="images")
    upload_file: "UploadFile" = Relationship(back_populates="fabric_images")


# ==================== 更新：面料属性模型 ====================

class FabricElasticity(enum.StrEnum):
    """面料弹力类型"""
    FOUR_WAY = "four_way"  # 四面弹
    NO_STRETCH = "no_stretch"  # 无弹
    WEFT_STRETCH = "weft_stretch"  # 纬弹


class FabricPattern(enum.StrEnum):
    """面料纹样类型"""
    PLAID = "plaid"  # 格子
    STRIPE = "stripe"  # 条子
    PLAIN = "plain"  # 平纹
    TWILL = "twill"  # 斜纹
    JACQUARD = "jacquard"  # 提花
    RANDOM = "random"  # 乱麻
    DOUBLE_LAYER = "double_layer"  # 双层
    BRUSHED = "brushed"  # 拉毛


class FabricAttributeBase(SQLModel):
    """面料属性基础模型"""
    product_name: str = Field(max_length=255, nullable=False, description="产品名称")
    production_code: str = Field(max_length=255, nullable=False, description="生产标号")
    composition: str = Field(max_length=500, nullable=False, description="成份")
    weight: str = Field(max_length=100, nullable=False, description="克重")
    color: str = Field(max_length=100, nullable=False, description="颜色")
    elasticity: Optional[FabricElasticity] = Field(
        max_length=32,
        nullable=True,
        default=None,
        description="弹力"
    )
    pattern: Optional[FabricPattern] = Field(
        max_length=32,
        nullable=True,
        default=None,
        description="纹样"
    )


class FabricAttribute(SnowflakeSQLModel, FabricAttributeBase, table=True):
    """面料属性表"""
    __tablename__ = "fabric_attributes"

    data_source: str = Field(
        max_length=32,
        default="manual",
        nullable=False,
        description="数据来源: manual-手动输入, huansi-环思系统"
    )

    external_id: Optional[str] = Field(
        max_length=255,
        nullable=True,
        default=None,
        description="外部系统ID"
    )

    remark: Optional[str] = Field(
        max_length=1000,
        nullable=True,
        default=None,
        description="备注"
    )

    # 关系
    images: list["FabricImage"] = Relationship(back_populates="fabric_attribute")
    # ✅ 新增：创建人名称（非数据库字段，仅用于返回）
    # ✅ 确保这个字段定义正确
    # created_by_name: Optional[str] = Field(
    #     default=None,
    #     sa_column=None,  # 告诉 SQLAlchemy 这不是数据库列
    #     exclude=True,  # 从 ORM 查询中排除
    # )

# ==================== 公开模型 ====================

class UploadFilePublic(UploadFileBase, SnowflakeSQLModel):
    """上传文件公开模型"""
    mime_type: Optional[str | None]

    # ✅ 添加 key 字段（必须从数据库查询）
    key: str

    # ✅ 新增：是否为重复文件（通过 Hash 去重检测到的）
    is_duplicate: bool = Field(
        default=False,
        description="是否为重复文件（Hash 去重检测到的已存在文件）"
    )
    # ✅ 计算字段：生成 S3 公开 URL
    @computed_field
    @property
    def url(self) -> str:
        """
        生成 S3 公开访问 URL

        格式：{endpoint}/{bucket}/{key}
        """
        endpoint = app_config.S3_ENDPOINT.rstrip('/')
        bucket = app_config.S3_BUCKET_NAME
        return f"{endpoint}/{bucket}/{self.key}"

    # ✅ 计算字段：预览 URL（同 url）
    @computed_field
    @property
    def preview_url(self) -> str:
        """预览 URL（在线查看）"""
        return self.url

    # ✅ 计算字段：下载 URL（同 url）
    @computed_field
    @property
    def download_url(self) -> str:
        """下载 URL"""
        return self.url

    @field_serializer('created_at', 'updated_at',check_fields=False)
    def serialize_dt(self, value: Optional[datetime], _info) -> Optional[int]:
        return int(value.timestamp()) if value else None


class UploadFilesPublic(SQLModel):
    """上传文件列表公开模型"""
    data: list[UploadFilePublic]
    count: int
    has_more: bool


class DocumentPublic(DocumentBase, SnowflakeSQLModel):
    """文档公开模型"""
    extension: Optional[str | None] = None
    character_count: Optional[int] = 0
    last_error_msg: Optional[str | None] = None

    @field_serializer('created_at', 'updated_at',check_fields=False)
    def serialize_dt(self, value: Optional[datetime], _info) -> Optional[int]:
        return int(value.timestamp()) if value else None


class DocumentsPublic(SQLModel):
    """文档列表公开模型"""
    data: list[DocumentPublic]
    total: int
    has_more: bool


class DocumentRename(SQLModel):
    """文档重命名模型"""
    name: str


# ==================== 面料图片公开模型 ====================

class FabricImagePublic(FabricImageBase, SnowflakeSQLModel):
    """面料图片公开模型"""
    description: Optional[str | None] = None
    upload_file: Optional[UploadFilePublic] = None

    @field_serializer('created_at', 'updated_at',check_fields=False)
    def serialize_dt(self, value: Optional[datetime], _info) -> Optional[int]:
        return int(value.timestamp()) if value else None


class FabricAttributePublic(FabricAttributeBase, SnowflakeSQLModel):
    """面料属性公开模型"""
    data_source: str
    external_id: Optional[str | None] = None
    remark: Optional[str | None] = None
    images: list[FabricImagePublic] = []
    # ✅ 新增：创建人名称
    created_by_name: Optional[str] = Field(
        default=None,
        description="创建人名称"
    )

    # ✅ 新增：主图（计算字段）
    @computed_field
    @property
    def main_image(self) -> Optional[UploadFilePublic]:
        """
        获取主图（第一张 image_type=MAIN 的图片）
        """
        for img in self.images:
            if img.image_type == ImageType.MAIN:
                return img.upload_file
        return None

    # ✅ 新增：主图 URL（计算字段）
    @computed_field
    @property
    def main_image_url(self) -> Optional[str]:
        """
        获取主图 URL
        """
        main_img = self.main_image
        return main_img.url if main_img else None

    # ✅ 新增：辅图数量（计算字段）
    @computed_field
    @property
    def auxiliary_images_count(self) -> int:
        """
        获取辅图数量
        """
        return sum(1 for img in self.images if img.image_type == ImageType.AUXILIARY)

    @field_serializer('created_at', 'updated_at', 'deleted_at',check_fields=False)
    def serialize_dt(self, value: Optional[datetime], _info) -> Optional[int]:
        return int(value.timestamp()) if value else None


class FabricAttributesPublic(SQLModel):
    """面料属性列表公开模型"""
    data: list[FabricAttributePublic]
    total: int
    page: int = Field(description="当前页码")  # ✅ 新增
    page_size: int = Field(description="每页数量")  # ✅ 新增
    has_more: bool


# ==================== 创建/更新模型 ====================

class FabricImageCreate(SQLModel):
    """创建面料图片模型"""
    upload_file_id: str = Field(description="上传文件ID")
    image_type: ImageType = Field(description="图片类型: main-主图, auxiliary-辅图")
    sort_order: int = Field(default=0, description="排序顺序")
    description: Optional[str] = Field(None, max_length=500, description="图片描述")


class FabricAttributeCreate(FabricAttributeBase):
    """创建面料属性模型"""
    remark: Optional[str] = None
    images: list[FabricImageCreate] = []

    model_config = {
        "json_schema_extra": {
            "example": {
                "product_name": "纯棉斜纹布",
                "production_code": "CT-2024-001",
                "composition": "100%棉",
                "weight": "200g/m²",
                "color": "藏青色",
                "elasticity": "no_stretch",
                "pattern": "twill",
                "remark": "适合春夏季节",
                "images": [
                    {
                        "upload_file_id": "1234567890",
                        "image_type": "main",
                        "sort_order": 0,
                        "description": "正面图"
                    },
                    {
                        "upload_file_id": "1234567891",
                        "image_type": "auxiliary",
                        "sort_order": 1,
                        "description": "细节图"
                    }
                ]
            }
        }
    }


class FabricAttributeUpdate(SQLModel):
    """面料属性更新模型"""
    product_name: Optional[str] = Field(None, max_length=200, description="产品名称")
    production_code: Optional[str] = Field(None, max_length=100, description="生产标号")
    composition: Optional[str] = Field(None, max_length=200, description="成份")
    weight: Optional[str] = Field(None, max_length=100, description="克重")
    color: Optional[str] = Field(None, max_length=100, description="颜色")
    elasticity: Optional[str] = Field(None, max_length=50, description="弹力")
    pattern: Optional[str] = Field(None, max_length=50, description="纹样")
    remark: Optional[str] = Field(None, max_length=500, description="备注")

    # ✅ 新增 images 字段，与创建接口保持一致
    images: Optional[list[FabricImageCreate]] = Field(
        default=None,
        description="图片列表（可选，如果提供则更新图片）"
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "product_name": "纯棉斜纹布",
                "production_code": "CT-2024-001",
                "composition": "100%棉",
                "weight": "200g/m²",
                "color": "深蓝色",
                "elasticity": "no_stretch",
                "pattern": "twill",
                "remark": "更新备注",
                "images": [
                    {
                        "upload_file_id": "7386633859489767424",
                        "image_type": "main",
                        "sort_order": 0,
                        "description": "新主图"
                    },
                    {
                        "upload_file_id": "7386633859489767425",
                        "image_type": "auxiliary",
                        "sort_order": 1,
                        "description": "细节图1"
                    }
                ]
            }
        }
    )


class FabricImageUpdate(SQLModel):
    """更新面料图片模型"""
    image_type: Optional[ImageType] = None
    sort_order: Optional[int] = None
    description: Optional[str] = Field(None, max_length=500)


class FabricImageBatchUpdate(SQLModel):
    """批量更新面料图片模型"""
    fabric_attribute_id: str
    images: list[FabricImageCreate]