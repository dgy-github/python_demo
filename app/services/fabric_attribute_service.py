# app/services/fabric_attribute_service.py

import logging
from typing import Optional, Any
from datetime import datetime
from sqlmodel import Session, select, or_, and_, func, col
from sqlalchemy.orm import selectinload

from app.core.exception import BadRequestException
from app.deps import Storage
from app.models.datasets import (
    FabricAttribute,
    FabricImage,
    UploadFile,
    FabricAttributeCreate,
    FabricAttributeUpdate,
    FabricImageCreate,
    ImageType
)

logger = logging.getLogger(__name__)


class FabricAttributeService:
    """面料属性服务"""

    @staticmethod
    def validate_images(images: list[FabricImageCreate]) -> None:
        """
        验证图片数量和类型

        Args:
            images: 图片列表

        Raises:
            BadRequestException: 验证失败
        """
        if not images:
            raise BadRequestException("至少需要上传1张主图和5张辅图")

        # 统计主图和辅图数量
        main_images = [img for img in images if img.image_type == ImageType.MAIN]
        auxiliary_images = [img for img in images if img.image_type == ImageType.AUXILIARY]

        # 验证主图
        if len(main_images) != 1:
            raise BadRequestException("必须有且只有1张主图")

        # 验证辅图
        if len(auxiliary_images) > 10:
            raise BadRequestException("最多上传10张辅图")

    @staticmethod
    def check_upload_files_exist(
            session: Session,
            upload_file_ids: list[str],
            user_id: str
    ) -> dict[str, UploadFile]:
        """
        检查上传文件是否存在

        Args:
            session: 数据库会话
            upload_file_ids: 文件ID列表
            user_id: 用户ID

        Returns:
            dict: 文件ID到文件对象的映射

        Raises:
            BadRequestException: 文件不存在
        """
        statement = select(UploadFile).where(
            UploadFile.id.in_(upload_file_ids),
            UploadFile.is_deleted == False
        )
        upload_files = session.exec(statement).all()

        # 检查是否所有文件都存在
        found_ids = {f.id for f in upload_files}
        missing_ids = set(upload_file_ids) - found_ids
        if missing_ids:
            raise BadRequestException(f"以下文件不存在: {', '.join(missing_ids)}")

        return {f.id: f for f in upload_files}

    @staticmethod
    def check_duplicate_images(
            session: Session,
            upload_file_ids: list[str]
    ) -> list[str]:
        """
        检查图片是否重复（通过哈希值）

        Args:
            session: 数据库会话
            upload_file_ids: 文件ID列表

        Returns:
            list: 重复的文件名列表
        """
        statement = select(UploadFile).where(
            UploadFile.id.in_(upload_file_ids),
            UploadFile.is_deleted == False
        )
        upload_files = session.exec(statement).all()

        # 检查哈希值重复
        hash_map = {}
        duplicates = []

        for file in upload_files:
            if file.hash in hash_map:
                duplicates.append(file.name)
            else:
                hash_map[file.hash] = file.name

        return duplicates

    @staticmethod
    def create(
            *,
            session: Session,
            user_id: str,
            fabric_data: FabricAttributeCreate
    ) -> FabricAttribute:
        """
        创建面料数据

        Args:
            session: 数据库会话
            user_id: 用户ID
            fabric_data: 面料数据

        Returns:
            FabricAttribute: 创建的面料属性

        Raises:
            BadRequestException: 创建失败
        """
        try:
            # 1. 验证图片数量和类型
            FabricAttributeService.validate_images(fabric_data.images)

            # 2. 检查上传文件是否存在
            upload_file_ids = [img.upload_file_id for img in fabric_data.images]
            upload_files_map = FabricAttributeService.check_upload_files_exist(
                session=session,
                upload_file_ids=upload_file_ids,
                user_id=user_id
            )

            # 3. 检查图片是否重复（可选）
            # duplicates = FabricAttributeService.check_duplicate_images(
            #     session=session,
            #     upload_file_ids=upload_file_ids
            # )
            # if duplicates:
            #     raise BadRequestException(
            #         f"您上传的 {', '.join(duplicates)} 图片已存在,请上传其他图片"
            #     )

            # 4. 创建面料属性
            fabric_attribute = FabricAttribute(
                product_name=fabric_data.product_name,
                production_code=fabric_data.production_code,
                composition=fabric_data.composition,
                weight=fabric_data.weight,
                color=fabric_data.color,
                elasticity=fabric_data.elasticity,
                pattern=fabric_data.pattern,
                remark=fabric_data.remark,
                data_source="manual",
                created_by=str(user_id)
            )
            session.add(fabric_attribute)
            session.flush()  # 获取 fabric_attribute.id

            # 5. 创建图片绑定关系
            for img_data in fabric_data.images:
                fabric_image = FabricImage(
                    fabric_attribute_id=fabric_attribute.id,
                    upload_file_id=img_data.upload_file_id,
                    image_type=img_data.image_type,
                    sort_order=img_data.sort_order,
                    description=img_data.description,
                    created_by=str(user_id)
                )
                session.add(fabric_image)

            session.commit()
            session.refresh(fabric_attribute)

            logger.info(f"面料数据创建成功: {fabric_attribute.id}, 用户: {user_id}")
            return fabric_attribute

        except BadRequestException:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"面料数据创建失败, 错误: {str(e)}", exc_info=True)
            raise BadRequestException(f"面料数据创建失败: {str(e)}")

    # @staticmethod
    # def update(
    #         *,
    #         session: Session,
    #         user_id: str,
    #         fabric_attribute_id: str,
    #         fabric_data: FabricAttributeUpdate,
    #         images: Optional[list[FabricImageCreate]] = None
    # ) -> FabricAttribute:
    #     """
    #     更新面料数据
    #
    #     Args:
    #         session: 数据库会话
    #         user_id: 用户ID
    #         fabric_attribute_id: 面料属性ID
    #         fabric_data: 面料数据（属性信息）
    #         images: 图片列表（如果提供，则完全替换现有图片）
    #
    #     Returns:
    #         FabricAttribute: 更新后的面料属性
    #
    #     Raises:
    #         BadRequestException: 更新失败
    #     """
    #     try:
    #         # 1. 查询面料属性
    #         statement = select(FabricAttribute).where(
    #             FabricAttribute.id == fabric_attribute_id,
    #             FabricAttribute.is_deleted == False
    #         )
    #         fabric_attribute = session.exec(statement).first()
    #
    #         if not fabric_attribute:
    #             raise BadRequestException("面料数据不存在或已被删除")
    #
    #         # 2. 权限检查（可选）
    #         # if str(fabric_attribute.created_by) != str(user_id):
    #         #     raise BadRequestException("无权限修改此面料数据")
    #
    #         # 3. 更新面料属性信息
    #         update_data = fabric_data.model_dump(exclude_unset=True)
    #         for key, value in update_data.items():
    #             setattr(fabric_attribute, key, value)
    #
    #         fabric_attribute.updated_by = str(user_id)
    #         fabric_attribute.updated_at = datetime.now()
    #
    #         # 4. 如果提供了图片列表，则更新图片绑定
    #         if images is not None:
    #             # 验证图片数量和类型
    #             FabricAttributeService.validate_images(images)
    #
    #             # 检查上传文件是否存在
    #             upload_file_ids = [img.upload_file_id for img in images]
    #             FabricAttributeService.check_upload_files_exist(
    #                 session=session,
    #                 upload_file_ids=upload_file_ids,
    #                 user_id=user_id
    #             )
    #
    #             # 检查图片是否重复（可选）
    #             # duplicates = FabricAttributeService.check_duplicate_images(
    #             #     session=session,
    #             #     upload_file_ids=upload_file_ids
    #             # )
    #             # if duplicates:
    #             #     raise BadRequestException(
    #             #         f"您上传的 {', '.join(duplicates)} 图片已存在,请上传其他图片"
    #             #     )
    #
    #             # 软删除旧的图片绑定
    #             old_images_statement = select(FabricImage).where(
    #                 FabricImage.fabric_attribute_id == fabric_attribute_id,
    #                 FabricImage.is_deleted == False
    #             )
    #             old_images = session.exec(old_images_statement).all()
    #
    #             for old_image in old_images:
    #                 old_image.is_deleted = True
    #                 old_image.updated_by = str(user_id)
    #                 old_image.updated_at = datetime.now()
    #
    #             # 创建新的图片绑定
    #             for img_data in images:
    #                 fabric_image = FabricImage(
    #                     fabric_attribute_id=fabric_attribute.id,
    #                     upload_file_id=img_data.upload_file_id,
    #                     image_type=img_data.image_type,
    #                     sort_order=img_data.sort_order,
    #                     description=img_data.description,
    #                     created_by=str(user_id)
    #                 )
    #                 session.add(fabric_image)
    #
    #         session.commit()
    #         session.refresh(fabric_attribute)
    #
    #         logger.info(f"面料数据更新成功: {fabric_attribute_id}, 用户: {user_id}")
    #         return fabric_attribute
    #
    #     except BadRequestException:
    #         session.rollback()
    #         raise
    #     except Exception as e:
    #         session.rollback()
    #         logger.error(f"面料数据更新失败: {fabric_attribute_id}, 错误: {str(e)}", exc_info=True)
    #         raise BadRequestException(f"面料数据更新失败: {str(e)}")
    @staticmethod
    def update(
            *,
            session: Session,
            user_id: str,
            fabric_attribute_id: str,
            fabric_data: FabricAttributeUpdate,
            images: Optional[list[FabricImageCreate]] = None
    ) -> FabricAttribute:
        """
        更新面料数据

        Args:
            session: 数据库会话
            user_id: 用户ID
            fabric_attribute_id: 面料属性ID
            fabric_data: 面料数据（属性信息）
            images: 图片列表（如果提供，则完全替换现有图片）

        Returns:
            FabricAttribute: 更新后的面料属性

        Raises:
            BadRequestException: 更新失败
        """
        try:
            # 1. 查询面料属性
            statement = select(FabricAttribute).where(
                FabricAttribute.id == fabric_attribute_id,
                FabricAttribute.is_deleted == False
            )
            fabric_attribute = session.exec(statement).first()

            if not fabric_attribute:
                raise BadRequestException("面料数据不存在或已被删除")

            # 2. 权限检查（可选）
            # if str(fabric_attribute.created_by) != str(user_id):
            #     raise BadRequestException("无权限修改此面料数据")

            # 🔥 修复：正确提取更新数据
            # ✅ 排除 images 字段，只更新面料属性
            update_data = fabric_data.model_dump(
                exclude_unset=True,  # 只包含显式设置的字段
                exclude={'images'}  # 排除 images 字段
            )

            # 3. 更新面料属性信息
            for key, value in update_data.items():
                if hasattr(fabric_attribute, key):  # 🔥 确保字段存在
                    setattr(fabric_attribute, key, value)

            fabric_attribute.updated_by = str(user_id)
            fabric_attribute.updated_at = datetime.now()

            # 4. 如果提供了图片列表，则更新图片绑定
            # 🔥 修复：从 fabric_data 中提取 images
            images_to_update = fabric_data.images if hasattr(fabric_data, 'images') and fabric_data.images else images

            if images_to_update is not None:
                # 验证图片数量和类型
                FabricAttributeService.validate_images(images_to_update)

                # 检查上传文件是否存在
                upload_file_ids = [img.upload_file_id for img in images_to_update]
                FabricAttributeService.check_upload_files_exist(
                    session=session,
                    upload_file_ids=upload_file_ids,
                    user_id=user_id
                )

                # 软删除旧的图片绑定
                old_images_statement = select(FabricImage).where(
                    FabricImage.fabric_attribute_id == fabric_attribute_id,
                    FabricImage.is_deleted == False
                )
                old_images = session.exec(old_images_statement).all()

                for old_image in old_images:
                    old_image.is_deleted = True
                    old_image.updated_by = str(user_id)
                    old_image.updated_at = datetime.now()

                # 创建新的图片绑定
                for img_data in images_to_update:
                    fabric_image = FabricImage(
                        fabric_attribute_id=fabric_attribute.id,
                        upload_file_id=img_data.upload_file_id,
                        image_type=img_data.image_type,
                        sort_order=img_data.sort_order,
                        description=img_data.description,
                        created_by=str(user_id)
                    )
                    session.add(fabric_image)

            session.commit()
            session.refresh(fabric_attribute)

            logger.info(f"面料数据更新成功: {fabric_attribute_id}, 用户: {user_id}")
            return fabric_attribute

        except BadRequestException:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"面料数据更新失败: {fabric_attribute_id}, 错误: {str(e)}", exc_info=True)
            raise BadRequestException(f"面料数据更新失败: {str(e)}")

    @staticmethod
    def delete(
            *,
            session: Session,
            user_id: str,
            fabric_attribute_id: str
    ) -> bool:
        """
        删除面料数据（软删除）

        Args:
            session: 数据库会话
            user_id: 用户ID
            fabric_attribute_id: 面料属性ID

        Returns:
            bool: 删除是否成功

        Raises:
            BadRequestException: 删除失败
        """
        try:
            # 1. 查询面料属性
            statement = select(FabricAttribute).where(
                FabricAttribute.id == fabric_attribute_id,
                FabricAttribute.is_deleted == False
            )
            fabric_attribute = session.exec(statement).first()

            if not fabric_attribute:
                raise BadRequestException("面料数据不存在或已被删除")

            # 2. 权限检查（可选）
            # if str(fabric_attribute.created_by) != str(user_id):
            #     raise BadRequestException("无权限删除此面料数据")

            # 3. 软删除面料属性
            fabric_attribute.is_deleted = True
            fabric_attribute.updated_by = str(user_id)
            fabric_attribute.updated_at = datetime.now()

            # 4. 软删除关联的图片绑定
            images_statement = select(FabricImage).where(
                FabricImage.fabric_attribute_id == fabric_attribute_id,
                FabricImage.is_deleted == False
            )
            images = session.exec(images_statement).all()

            for image in images:
                image.is_deleted = True
                image.updated_by = str(user_id)
                image.updated_at = datetime.now()

            # 5. 可选：软删除关联的上传文件
            # 注意：如果其他地方也引用了这些文件，不应该删除
            # 这里暂时不删除上传文件，只删除绑定关系

            session.commit()

            logger.info(f"面料数据删除成功: {fabric_attribute_id}, 用户: {user_id}")
            return True

        except BadRequestException:
            session.rollback()
            raise
        except Exception as e:
            session.rollback()
            logger.error(f"面料数据删除失败: {fabric_attribute_id}, 错误: {str(e)}", exc_info=True)
            raise BadRequestException(f"面料数据删除失败: {str(e)}")

    @staticmethod
    def batch_delete(
            *,
            session: Session,
            user_id: str,
            fabric_attribute_ids: list[str]
    ) -> dict:
        """
        批量删除面料数据（软删除）

        Args:
            session: 数据库会话
            user_id: 用户ID
            fabric_attribute_ids: 面料属性ID列表

        Returns:
            dict: 删除结果统计
        """
        if not fabric_attribute_ids:
            raise BadRequestException("面料数据ID列表不能为空")

        success_count = 0
        failed_count = 0
        failed_items = []

        for fabric_attribute_id in fabric_attribute_ids:
            try:
                FabricAttributeService.delete(
                    session=session,
                    user_id=user_id,
                    fabric_attribute_id=fabric_attribute_id
                )
                success_count += 1
            except Exception as e:
                failed_count += 1
                failed_items.append({
                    "id": fabric_attribute_id,
                    "error": str(e)
                })
                logger.error(f"批量删除失败 - ID: {fabric_attribute_id}, 错误: {str(e)}")

        return {
            "total": len(fabric_attribute_ids),
            "success": success_count,
            "failed": failed_count,
            "failed_items": failed_items
        }

    @staticmethod
    def get_by_id(
            *,
            session: Session,
            fabric_attribute_id: str,
            include_images: bool = True
    ) -> Optional[FabricAttribute]:
        """
        根据ID查询面料数据

        Args:
            session: 数据库会话
            fabric_attribute_id: 面料属性ID
            include_images: 是否包含图片信息

        Returns:
            FabricAttribute: 面料属性
        """
        try:
            # 🔥 核心修复：使用 no_autoflush 块
            with session.no_autoflush:
                statement = select(FabricAttribute).where(
                    FabricAttribute.id == fabric_attribute_id,
                    FabricAttribute.is_deleted == False
                )
                fabric_attribute = session.exec(statement).first()

                if not fabric_attribute:
                    return None

                if include_images:
                    # 加载图片信息
                    images_statement = select(FabricImage).where(
                        FabricImage.fabric_attribute_id == fabric_attribute_id,
                        FabricImage.is_deleted == False
                    ).order_by(FabricImage.sort_order)

                    images = session.exec(images_statement).all()

                    # 加载上传文件信息
                    for image in images:
                        if image.upload_file_id:  # 🔥 检查是否为 None
                            upload_file_statement = select(UploadFile).where(
                                UploadFile.id == image.upload_file_id,
                                UploadFile.is_deleted == False
                            )
                            image.upload_file = session.exec(upload_file_statement).first()

                    fabric_attribute.images = images

                return fabric_attribute

        except Exception as e:
            logger.error(f"查询面料数据失败: {fabric_attribute_id}, 错误: {str(e)}", exc_info=True)
            raise

    @staticmethod
    def list(
            *,
            session: Session,
            page: int = 1,
            page_size: int = 20,
            keyword: Optional[str] = None,
            product_name: Optional[str] = None,
            production_code: Optional[str] = None,
            composition: Optional[str] = None,
            color: Optional[str] = None,
            elasticity: Optional[str] = None,
            pattern: Optional[str] = None,
            created_by: Optional[str] = None,
            start_date: Optional[datetime] = None,
            end_date: Optional[datetime] = None,
            sort_by: str = "created_at",
            sort_order: str = "desc"
    ) -> dict:
        """
        查询面料数据列表

        Args:
            session: 数据库会话
            page: 页码
            page_size: 每页数量
            keyword: 关键词（模糊搜索:产品名称、生产标号、成份、颜色）
            product_name: 产品名称
            production_code: 生产标号
            composition: 成份
            color: 颜色
            elasticity: 弹力
            pattern: 纹样
            created_by: 创建人
            start_date: 开始日期
            end_date: 结束日期
            sort_by: 排序字段
            sort_order: 排序方式（asc/desc）

        Returns:
            dict: 查询结果
        """
        try:
            # 🔥 核心修复：使用 no_autoflush 块
            with session.no_autoflush:
                # 构建查询条件
                conditions = [FabricAttribute.is_deleted == False]

                # 关键词模糊搜索
                if keyword:
                    keyword_pattern = f"%{keyword}%"
                    conditions.append(
                        or_(
                            FabricAttribute.product_name.like(keyword_pattern),
                            FabricAttribute.production_code.like(keyword_pattern),
                            FabricAttribute.composition.like(keyword_pattern),
                            FabricAttribute.color.like(keyword_pattern)
                        )
                    )

                # 精确匹配条件
                if product_name:
                    conditions.append(FabricAttribute.product_name.like(f"%{product_name}%"))
                if production_code:
                    conditions.append(FabricAttribute.production_code.like(f"%{production_code}%"))
                if composition:
                    conditions.append(FabricAttribute.composition.like(f"%{composition}%"))
                if color:
                    conditions.append(FabricAttribute.color.like(f"%{color}%"))
                if elasticity:
                    conditions.append(FabricAttribute.elasticity == elasticity)
                if pattern:
                    conditions.append(FabricAttribute.pattern == pattern)
                if created_by:
                    conditions.append(FabricAttribute.created_by == created_by)

                # 日期范围
                if start_date:
                    conditions.append(FabricAttribute.created_at >= start_date)
                if end_date:
                    # 包含结束日期当天的所有数据
                    end_datetime = end_date.replace(hour=23, minute=59, second=59, microsecond=999999)
                    conditions.append(FabricAttribute.created_at <= end_datetime)

                # 查询总数
                count_statement = select(func.count(FabricAttribute.id)).where(and_(*conditions))
                total = session.exec(count_statement).one()

                # 构建查询语句
                statement = select(FabricAttribute).where(and_(*conditions))

                # 排序
                sort_column = getattr(FabricAttribute, sort_by, FabricAttribute.created_at)
                if sort_order == "desc":
                    statement = statement.order_by(sort_column.desc())
                else:
                    statement = statement.order_by(sort_column.asc())

                # 分页
                offset = (page - 1) * page_size
                statement = statement.offset(offset).limit(page_size)

                # 执行查询
                fabric_attributes = session.exec(statement).all()

                # 🔥 核心修复：在 no_autoflush 块内加载关联数据
                for fabric_attribute in fabric_attributes:
                    # 查询该面料的所有图片（主图 + 辅图）
                    images_statement = select(FabricImage).where(
                        FabricImage.fabric_attribute_id == fabric_attribute.id,
                        FabricImage.is_deleted == False
                    ).order_by(FabricImage.sort_order.asc())

                    images = session.exec(images_statement).all()

                    # 为每张图片加载上传文件信息
                    for image in images:
                        if image.upload_file_id:  # 🔥 检查是否为 None
                            upload_file_statement = select(UploadFile).where(
                                UploadFile.id == image.upload_file_id,
                                UploadFile.is_deleted == False
                            )
                            upload_file = session.exec(upload_file_statement).first()

                            # 🔥 只有当文件存在时才设置
                            if upload_file:
                                image.upload_file = upload_file
                            else:
                                logger.warning(
                                    f"上传文件不存在 - "
                                    f"image_id: {image.id}, "
                                    f"upload_file_id: {image.upload_file_id}"
                                )

                    # 🔥 手动设置 images 关系
                    fabric_attribute.images = list(images)
                    # session.refresh(fabric_attribute)
                logger.info(
                    f"查询面料数据列表成功 - "
                    f"总数: {total}, 返回: {len(fabric_attributes)} 条, "
                    f"页码: {page}, 每页: {page_size}"
                )

                return {
                    "data": fabric_attributes,
                    "total": total,
                    "page": page,
                    "page_size": page_size,
                    "has_more": offset + len(fabric_attributes) < total
                }

        except Exception as e:
            logger.error(f"查询面料数据列表失败, 错误: {str(e)}", exc_info=True)
            raise

    @staticmethod
    def search_by_field(
            *,
            session: Session,
            field_name: str,
            field_value: str,
            page: int = 1,
            page_size: int = 20
    ) -> dict:
        """
        根据单个字段模糊搜索面料数据

        Args:
            session: 数据库会话
            field_name: 字段名（product_name/production_code/composition/color等）
            field_value: 字段值（模糊匹配）
            page: 页码
            page_size: 每页数量

        Returns:
            dict: 查询结果

        Raises:
            BadRequestException: 字段名不合法
        """
        try:
            # 验证字段名
            valid_fields = [
                "product_name", "production_code", "composition",
                "weight", "color", "elasticity", "pattern", "remark"
            ]
            if field_name not in valid_fields:
                raise BadRequestException(f"不支持的搜索字段: {field_name}")

            # 🔥 核心修复：使用 no_autoflush 块
            with session.no_autoflush:
                # 构建查询条件
                field_attr = getattr(FabricAttribute, field_name)
                conditions = [
                    FabricAttribute.is_deleted == False,
                    field_attr.like(f"%{field_value}%")
                ]

                # 查询总数
                count_statement = select(func.count(FabricAttribute.id)).where(and_(*conditions))
                total = session.exec(count_statement).one()

                # 构建查询语句
                statement = select(FabricAttribute).where(and_(*conditions))
                statement = statement.order_by(FabricAttribute.created_at.desc())

                # 分页
                offset = (page - 1) * page_size
                statement = statement.offset(offset).limit(page_size)

                # 执行查询
                fabric_attributes = session.exec(statement).all()

                # 加载图片信息
                for fabric_attribute in fabric_attributes:
                    images_statement = select(FabricImage).where(
                        FabricImage.fabric_attribute_id == fabric_attribute.id,
                        FabricImage.is_deleted == False
                    ).order_by(FabricImage.sort_order)

                    images = session.exec(images_statement).all()

                    # 加载上传文件信息
                    for image in images:
                        if image.upload_file_id:  # 🔥 检查是否为 None
                            upload_file_statement = select(UploadFile).where(
                                UploadFile.id == image.upload_file_id,
                                UploadFile.is_deleted == False
                            )
                            upload_file = session.exec(upload_file_statement).first()

                            if upload_file:
                                image.upload_file = upload_file

                    fabric_attribute.images = images

                logger.info(
                    f"按字段搜索成功 - "
                    f"字段: {field_name}, 值: {field_value}, "
                    f"总数: {total}, 返回: {len(fabric_attributes)} 条"
                )

                return {
                    "data": fabric_attributes,
                    "total": total,
                    "page": page,
                    "page_size": page_size,
                    "has_more": offset + len(fabric_attributes) < total
                }

        except BadRequestException:
            raise
        except Exception as e:
            logger.error(
                f"按字段搜索失败 - "
                f"字段: {field_name}, 值: {field_value}, "
                f"错误: {str(e)}",
                exc_info=True
            )
            raise BadRequestException(f"搜索失败: {str(e)}")
