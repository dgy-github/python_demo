import hashlib
import logging
import mimetypes
import uuid
from datetime import datetime
from typing import Any, Optional

from sqlmodel import Session, select, and_

from app.configs import app_config
from app.constants import ALL_EXTENSIONS, FILE_MIME_TYPE
from app.core.exception import BadRequestException, NotSupportException
from app.deps import Storage
from app.models.datasets import UploadFile, Document, FabricImage
from app.models.enums import FileSource

logger = logging.getLogger(__name__)


class UploadFileService:

    @staticmethod
    def create(
            *,
            session: Session,
            storage: Storage,
            user_id: str,
            file,
            force_upload: bool = False
    ) -> tuple[UploadFile, bool]:
        """
        创建上传文件

        Args:
            session: 数据库会话
            storage: 存储服务
            user_id: 用户ID
            file: 上传的文件对象
            force_upload: 是否强制上传（跳过 Hash 去重）

        Returns:
            tuple[UploadFile, bool]: (文件对象, 是否为新文件)
                - is_new=True: 新上传的文件
                - is_new=False: Hash 去重检测到的已存在文件
        """
        # 1. 文件大小验证
        if file.size <= 0:
            raise BadRequestException("无效的文件")

        # 2. 文件扩展名验证
        extension = file.filename.split(".")[-1].lower()
        if extension not in ALL_EXTENSIONS:
            raise NotSupportException(f"不支持的文件格式[{extension}]")

        # 3. 文件大小限制验证
        file_size = file.size
        if file_size > app_config.UPLOAD_FILE_SIZE_LIMIT * 1024 * 1024:
            raise BadRequestException("超过文件最大限制")

        # 4. 读取文件内容并计算 Hash
        file_content = file.file.read()
        hash_value = hashlib.sha3_256(file_content).hexdigest()

        # 5. ✅ Hash 去重检查（除非强制上传）
        if not force_upload:
            hash_statement = select(UploadFile).where(
                and_(
                    UploadFile.hash == hash_value,
                    UploadFile.is_deleted == False  # 只查询未删除的文件
                )
            )
            existing_file = session.exec(hash_statement).first()

            if existing_file:
                logger.info(
                    f"文件已存在（Hash 匹配）: {existing_file.id}, "
                    f"原文件名: {existing_file.name}, "
                    f"新文件名: {file.filename}, "
                    f"用户: {user_id}"
                )
                return existing_file, False  # ✅ 返回已存在的文件，is_new=False

        # 6. ✅ 上传新文件
        file_uuid = str(uuid.uuid4())
        file_key = f"upload_files/{file_uuid}.{extension}"

        # 上传到存储
        storage.save(file_key, file_content)

        # 创建数据库记录
        upload_file = UploadFile(
            name=file.filename,
            size=file_size,
            extension=extension,
            mime_type=file.content_type,
            hash=hash_value,
            created_by=user_id,
            key=file_key
        )

        session.add(upload_file)
        session.commit()
        session.refresh(upload_file)

        logger.info(
            f"文件上传成功: {upload_file.id}, "
            f"文件名: {file.filename}, "
            f"大小: {file_size} bytes, "
            f"Hash: {hash_value[:16]}..., "
            f"用户: {user_id}"
        )

        return upload_file, True  # ✅ 返回新文件，is_new=True

    @staticmethod
    def create_private(
            *,
            session: Session,
            storage: Storage,
            user_id: str,
            file_content: bytes,
            file_extension: str,
            mime_type: str = None,
            folder: str = None,
            verify_hash: bool = True,
            force_upload: bool = False
    ) -> tuple[UploadFile, str, bool]:
        """
        创建私有文件（用于系统内部上传）

        Args:
            session: 数据库会话
            storage: 存储服务
            user_id: 用户ID
            file_content: 文件内容（字节）
            file_extension: 文件扩展名
            mime_type: MIME 类型（可选）
            folder: 存储文件夹（可选）
            verify_hash: 是否启用 Hash 验证
            force_upload: 是否强制上传

        Returns:
            tuple[UploadFile, str, bool]: (文件对象, 预览URL, 是否为新文件)
        """
        # 1. 计算文件 Hash
        hash_value = hashlib.sha3_256(file_content).hexdigest()

        # 2. ✅ Hash 去重检查（如果启用且非强制上传）
        if verify_hash and not force_upload:
            hash_statement = select(UploadFile).where(
                and_(
                    UploadFile.hash == hash_value,
                    UploadFile.is_deleted == False
                )
            )
            existing_file = session.exec(hash_statement).first()

            if existing_file:
                preview_url = f"/n-fabric/api/files/{existing_file.id}/file-preview"
                logger.info(
                    f"文件已存在（Hash 匹配）: {existing_file.id}, "
                    f"Hash: {hash_value[:16]}..., "
                    f"用户: {user_id}"
                )
                return existing_file, preview_url, False  # ✅ 返回已存在的文件

        # 3. ✅ 上传新文件
        file_uuid = str(uuid.uuid4())

        # 构建文件 Key
        if folder and len(folder) > 0:
            file_key = f"{folder}/{file_uuid}.{file_extension}"
        else:
            file_key = f"upload_files/{file_uuid}.{file_extension}"

        # 推断 MIME 类型
        if not mime_type:
            mime_type, _ = mimetypes.guess_type(file_key)

        filename = f"{file_uuid}.{file_extension}"
        file_size = len(file_content)

        # 上传到存储
        storage.save(file_key, file_content)

        # 创建数据库记录
        upload_file = UploadFile(
            name=filename,
            size=file_size,
            extension=file_extension,
            mime_type=mime_type or "",
            hash=hash_value,
            created_by=user_id,
            key=file_key
        )

        session.add(upload_file)
        session.commit()
        session.refresh(upload_file)

        preview_url = f"/n-fabric/api/files/{upload_file.id}/file-preview"

        logger.info(
            f"文件上传成功: {upload_file.id}, "
            f"大小: {file_size} bytes, "
            f"Hash: {hash_value[:16]}..., "
            f"用户: {user_id}"
        )

        return upload_file, preview_url, True  # ✅ 返回新文件

    @staticmethod
    def list_by_ids(*, session: Session, user_id: str, ids: list[str]) -> Any:
        """根据ID列表查询文件"""
        if not ids:
            raise BadRequestException("文件ID列表不能为空")

        statement = select(UploadFile).where(
            UploadFile.created_by == user_id,
            UploadFile.id.in_(ids),
            UploadFile.is_deleted == False  # ✅ 只查询未删除的文件
        )
        return session.exec(statement).all()

    @staticmethod
    def query_by_id(
            *,
            session: Session,
            tenant_id: str,
            upload_file_id: str,
            user_id: Optional[str | None] = None
    ) -> Any:
        """根据ID查询文件"""
        conditions = [
            UploadFile.id == upload_file_id,
            UploadFile.is_deleted == False  # ✅ 只查询未删除的文件
        ]

        if user_id:
            conditions.append(UploadFile.created_by == user_id)

        statement = select(UploadFile).where(and_(*conditions))
        return session.exec(statement).first()

    @staticmethod
    def get_by_id(
            *,
            session: Session,
            upload_file_id: str,
    ) -> Any:
        """根据ID获取文件（不检查权限）"""
        statement = select(UploadFile).where(
            UploadFile.id == upload_file_id,
            UploadFile.is_deleted == False  # ✅ 只查询未删除的文件
        )
        return session.exec(statement).first()

    @staticmethod
    def get_by_key(
            *,
            session: Session,
            tenant_id: str,
            key: str,
    ) -> Any:
        """根据 Key 获取文件"""
        statement = select(UploadFile).where(
            UploadFile.key == key,
            UploadFile.is_deleted == False  # ✅ 只查询未删除的文件
        )
        return session.exec(statement).first()

    @staticmethod
    def delete_by_id(
            *,
            session: Session,
            storage: Storage,
            upload_file_id: str,
            user_id: str
    ) -> bool:
        """
        根据ID删除文件（软删除）

        Args:
            session: 数据库会话
            storage: 存储服务
            upload_file_id: 文件ID
            user_id: 当前用户ID

        Returns:
            bool: 删除是否成功

        Raises:
            BadRequestException: 文件不存在或无权限删除
        """
        # 查询文件
        statement = select(UploadFile).where(
            UploadFile.id == upload_file_id,
            UploadFile.is_deleted == False
        )
        upload_file = session.exec(statement).first()

        if not upload_file:
            raise BadRequestException("文件不存在或已被删除")

        # 权限检查：只能删除自己上传的文件
        if str(upload_file.created_by) != str(user_id):
            raise BadRequestException("无权限删除此文件")

        # 检查文件是否被引用
        # 1. 检查是否被文档引用
        doc_statement = select(Document).where(
            Document.upload_file_id == upload_file_id,
            Document.is_deleted == False
        )
        related_document = session.exec(doc_statement).first()
        if related_document:
            raise BadRequestException("文件已被文档引用,无法删除")

        # 2. 检查是否被面料图片引用
        fabric_image_statement = select(FabricImage).where(
            FabricImage.upload_file_id == upload_file_id,
            FabricImage.is_deleted == False
        )
        related_fabric_image = session.exec(fabric_image_statement).first()
        if related_fabric_image:
            raise BadRequestException("文件已被面料属性引用,无法删除")

        try:
            # 软删除：标记为已删除
            upload_file.is_deleted = True
            upload_file.updated_by = str(user_id)
            upload_file.updated_at = datetime.now()

            session.add(upload_file)
            session.commit()

            logger.info(f"文件删除成功: {upload_file_id}, 用户: {user_id}")
            return True

        except Exception as e:
            session.rollback()
            logger.error(f"文件删除失败: {upload_file_id}, 错误: {str(e)}")
            raise BadRequestException(f"文件删除失败: {str(e)}")

    @staticmethod
    def hard_delete_by_id(
            *,
            session: Session,
            storage: Storage,
            upload_file_id: str,
            user_id: str
    ) -> bool:
        """
        物理删除文件（硬删除）

        Args:
            session: 数据库会话
            storage: 存储服务
            upload_file_id: 文件ID
            user_id: 当前用户ID

        Returns:
            bool: 删除是否成功

        Raises:
            BadRequestException: 文件不存在或无权限删除
        """
        # 查询文件（包括已软删除的）
        statement = select(UploadFile).where(
            UploadFile.id == upload_file_id
        )
        upload_file = session.exec(statement).first()

        if not upload_file:
            raise BadRequestException("文件不存在")

        # 权限检查
        if str(upload_file.created_by) != str(user_id):
            raise BadRequestException("无权限删除此文件")

        # 检查文件是否被引用（即使软删除也不能物理删除）
        doc_statement = select(Document).where(
            Document.upload_file_id == upload_file_id
        )
        related_document = session.exec(doc_statement).first()
        if related_document:
            raise BadRequestException("文件已被文档引用,无法物理删除")

        fabric_image_statement = select(FabricImage).where(
            FabricImage.upload_file_id == upload_file_id
        )
        related_fabric_image = session.exec(fabric_image_statement).first()
        if related_fabric_image:
            raise BadRequestException("文件已被面料属性引用,无法物理删除")

        try:
            # 从存储中删除物理文件
            storage.delete(upload_file.key)

            # 从数据库中删除记录
            session.delete(upload_file)
            session.commit()

            logger.info(f"文件物理删除成功: {upload_file_id}, 用户: {user_id}")
            return True

        except Exception as e:
            session.rollback()
            logger.error(f"文件物理删除失败: {upload_file_id}, 错误: {str(e)}")
            raise BadRequestException(f"文件物理删除失败: {str(e)}")

    @staticmethod
    def batch_delete(
            *,
            session: Session,
            storage: Storage,
            upload_file_ids: list[str],
            user_id: str
    ) -> dict:
        """
        批量删除文件（软删除）

        Args:
            session: 数据库会话
            storage: 存储服务
            upload_file_ids: 文件ID列表
            user_id: 当前用户ID

        Returns:
            dict: 删除结果统计
        """
        if not upload_file_ids:
            raise BadRequestException("文件ID列表不能为空")

        success_count = 0
        failed_count = 0
        failed_files = []

        for upload_file_id in upload_file_ids:
            try:
                UploadFileService.delete_by_id(
                    session=session,
                    storage=storage,
                    upload_file_id=upload_file_id,
                    user_id=user_id
                )
                success_count += 1
            except Exception as e:
                failed_count += 1
                failed_files.append({
                    "id": upload_file_id,
                    "error": str(e)
                })

        return {
            "total": len(upload_file_ids),
            "success": success_count,
            "failed": failed_count,
            "failed_files": failed_files
        }
