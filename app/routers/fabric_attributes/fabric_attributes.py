"""
面料属性 API 路由
"""

import logging
from typing import Optional
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlmodel import Session

from app.core.exception import BadRequestException
from app.deps import CurrentUser, SessionDep, get_current_user
from app.models.base import Message
from app.models.datasets import (
    FabricAttributeCreate,
    FabricAttributeUpdate,
    FabricAttributePublic,
    FabricAttributesPublic,
    FabricImageCreate
)
from app.services.fabric_attribute_service import FabricAttributeService

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/fabric-attributes",
    tags=["面料属性管理"],
    dependencies=[Depends(get_current_user)]
)


@router.post(
    "/create",
    summary="创建面料数据",
    description="""
    创建面料数据，包含面料属性和图片绑定

    **业务规则:**
    - 主图必须有且只有1张
    - 辅图必须5-10张
    - 图片会进行哈希校验，防止重复上传
    - 必填字段：产品名称、生产标号、成份、克重、颜色

    **请求示例:**
    ```json
    {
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
          "upload_file_id": "7386633859489767424",
          "image_type": "main",
          "sort_order": 0,
          "description": "正面图"
        },
        {
          "upload_file_id": "7386633859489767425",
          "image_type": "auxiliary",
          "sort_order": 1,
          "description": "细节图1"
        }
      ]
    }
    ```
    """,
    response_model=FabricAttributePublic,
    responses={
        200: {"description": "创建成功"},
        400: {"description": "请求参数错误"},
        401: {"description": "未授权"},
        500: {"description": "服务器内部错误"}
    }
)
async def create_fabric_attribute(
        session: SessionDep,
        current_user: CurrentUser,
        fabric_data: FabricAttributeCreate
):
    """创建面料数据"""
    try:
        fabric_attribute = FabricAttributeService.create(
            session=session,
            user_id=current_user.id,
            fabric_data=fabric_data
        )

        # 加载完整信息（包含图片）
        fabric_attribute = FabricAttributeService.get_by_id(
            session=session,
            fabric_attribute_id=fabric_attribute.id,
            include_images=True
        )

        return FabricAttributePublic.model_validate(fabric_attribute)

    except BadRequestException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"创建面料数据失败, 错误: {str(e)}")
        raise HTTPException(status_code=500, detail="创建面料数据失败")

#
# @router.put(
#     "/{fabric_attribute_id}",
#     summary="更新面料数据",
#     description="""
#     更新面料数据，支持更新属性信息和图片绑定
#
#     **业务规则:**
#     - 可以只更新属性信息，不更新图片
#     - 如果更新图片，必须符合数量规则（1张主图）
#     - 更新图片会软删除旧的图片绑定，创建新的绑定
#
#     **请求示例:**
#     ```json
#     {
#       "fabric_data": {
#         "color": "深蓝色",
#         "remark": "更新备注"
#       },
#       "images": [
#         {
#           "upload_file_id": "new_file_id",
#           "image_type": "main",
#           "sort_order": 0,
#           "description": "新主图"
#         }
#       ]
#     }
#     ```
#     """,
#     response_model=FabricAttributePublic,
#     responses={
#         200: {"description": "更新成功"},
#         400: {"description": "请求参数错误"},
#         401: {"description": "未授权"},
#         404: {"description": "面料数据不存在"},
#         500: {"description": "服务器内部错误"}
#     }
# )
# async def update_fabric_attribute(
#         session: SessionDep,
#         current_user: CurrentUser,
#         fabric_attribute_id: str,
#         fabric_data: FabricAttributeUpdate = Body(..., description="面料属性信息"),
#         images: Optional[list[FabricImageCreate]] = Body(None, description="图片列表（可选）")
# ):
#     """更新面料数据"""
#     try:
#         fabric_attribute = FabricAttributeService.update(
#             session=session,
#             user_id=current_user.id,
#             fabric_attribute_id=fabric_attribute_id,
#             fabric_data=fabric_data,
#             images=images
#         )
#
#         # 加载完整信息（包含图片）
#         fabric_attribute = FabricAttributeService.get_by_id(
#             session=session,
#             fabric_attribute_id=fabric_attribute.id,
#             include_images=True
#         )
#
#         return FabricAttributePublic.model_validate(fabric_attribute)
#
#     except BadRequestException as e:
#         raise HTTPException(status_code=400, detail=str(e))
#     except Exception as e:
#         logger.error(f"更新面料数据失败: {fabric_attribute_id}, 错误: {str(e)}")
#         raise HTTPException(status_code=500, detail="更新面料数据失败")
# @router.put(
#     "/{fabric_attribute_id}",
#     summary="更新面料数据",
#     description="""
#     更新面料数据，支持更新属性信息和图片绑定
#
#     **业务规则:**
#     - 可以只更新属性信息，不更新图片
#     - 如果更新图片，必须符合数量规则（1张主图，5-10张辅图）
#     - 更新图片会软删除旧的图片绑定，创建新的绑定
#
#     **请求示例:**
#     ```json
#     {
#       "product_name": "纯棉斜纹布",
#       "production_code": "CT-2024-001",
#       "composition": "100%棉",
#       "weight": "200g/m²",
#       "color": "深蓝色",
#       "elasticity": "no_stretch",
#       "pattern": "twill",
#       "remark": "更新备注",
#       "images": [
#         {
#           "upload_file_id": "7386633859489767424",
#           "image_type": "main",
#           "sort_order": 0,
#           "description": "新主图"
#         },
#         {
#           "upload_file_id": "7386633859489767425",
#           "image_type": "auxiliary",
#           "sort_order": 1,
#           "description": "细节图1"
#         }
#       ]
#     }
#     ```
#     """,
#     response_model=FabricAttributePublic,
#     responses={
#         200: {"description": "更新成功"},
#         400: {"description": "请求参数错误"},
#         401: {"description": "未授权"},
#         404: {"description": "面料数据不存在"},
#         500: {"description": "服务器内部错误"}
#     }
# )
# async def update_fabric_attribute(
#         session: SessionDep,
#         current_user: CurrentUser,
#         fabric_attribute_id: str,
#         fabric_data: FabricAttributeUpdate  # ✅ 直接使用 FabricAttributeUpdate
# ):
#     """更新面料数据"""
#     try:
#         # ✅ 从 fabric_data 中提取 images
#         images = fabric_data.images if hasattr(fabric_data, 'images') else None
#
#         fabric_attribute = FabricAttributeService.update(
#             session=session,
#             user_id=current_user.id,
#             fabric_attribute_id=fabric_attribute_id,
#             fabric_data=fabric_data,
#             images=images
#         )
#
#         # 加载完整信息（包含图片）
#         fabric_attribute = FabricAttributeService.get_by_id(
#             session=session,
#             fabric_attribute_id=fabric_attribute.id,
#             include_images=True
#         )
#
#         return FabricAttributePublic.model_validate(fabric_attribute)
#
#     except BadRequestException as e:
#         raise HTTPException(status_code=400, detail=str(e))
#     except Exception as e:
#         logger.error(f"更新面料数据失败: {fabric_attribute_id}, 错误: {str(e)}")
#         raise HTTPException(status_code=500, detail="更新面料数据失败")
@router.put(
    "/{fabric_attribute_id}",
    summary="更新面料数据",
    description="""
    更新面料数据，支持更新属性信息和图片绑定

    **业务规则:**
    - 可以只更新属性信息，不更新图片
    - 如果更新图片，必须符合数量规则（1张主图，5-10张辅图）
    - 更新图片会软删除旧的图片绑定，创建新的绑定

    **请求示例:**
    ```json
    {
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
    ```
    """,
    response_model=FabricAttributePublic,
    responses={
        200: {"description": "更新成功"},
        400: {"description": "请求参数错误"},
        401: {"description": "未授权"},
        404: {"description": "面料数据不存在"},
        500: {"description": "服务器内部错误"}
    }
)
async def update_fabric_attribute(
        session: SessionDep,
        current_user: CurrentUser,
        fabric_attribute_id: str,
        fabric_data: FabricAttributeUpdate
):
    """更新面料数据"""
    try:
        # ✅ 直接传递 fabric_data，Service 层会处理 images
        fabric_attribute = FabricAttributeService.update(
            session=session,
            user_id=current_user.id,
            fabric_attribute_id=fabric_attribute_id,
            fabric_data=fabric_data,
            images=None  # ✅ 不需要单独传递 images
        )

        # 加载完整信息（包含图片）
        fabric_attribute = FabricAttributeService.get_by_id(
            session=session,
            fabric_attribute_id=fabric_attribute.id,
            include_images=True
        )

        return FabricAttributePublic.model_validate(fabric_attribute)

    except BadRequestException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"更新面料数据失败: {fabric_attribute_id}, 错误: {str(e)}")
        raise HTTPException(status_code=500, detail=f"更新面料数据失败: {str(e)}")

@router.delete(
    "/{fabric_attribute_id}",
    summary="删除面料数据",
    description="""
    删除面料数据（软删除）

    **业务规则:**
    - 软删除不会删除物理文件
    - 会级联软删除关联的图片绑定
    - 只能删除自己创建的数据（可选）
    """,
    response_model=Message,
    responses={
        200: {"description": "删除成功"},
        400: {"description": "请求参数错误"},
        401: {"description": "未授权"},
        404: {"description": "面料数据不存在"},
        500: {"description": "服务器内部错误"}
    }
)
async def delete_fabric_attribute(
        session: SessionDep,
        current_user: CurrentUser,
        fabric_attribute_id: str
):
    """删除面料数据（软删除）"""
    try:
        FabricAttributeService.delete(
            session=session,
            user_id=current_user.id,
            fabric_attribute_id=fabric_attribute_id
        )
        return Message(detail="面料数据删除成功")

    except BadRequestException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"删除面料数据失败: {fabric_attribute_id}, 错误: {str(e)}")
        raise HTTPException(status_code=500, detail="删除面料数据失败")


@router.post(
    "/batch-delete",
    summary="批量删除面料数据",
    description="""
    批量删除面料数据（软删除）

    **请求示例:**
    ```json
    {
      "fabric_attribute_ids": ["id1", "id2", "id3"]
    }
    ```

    **返回示例:**
    ```json
    {
      "total": 3,
      "success": 2,
      "failed": 1,
      "failed_items": [
        {
          "id": "id3",
          "error": "无权限删除此数据"
        }
      ]
    }
    ```
    """,
    responses={
        200: {"description": "批量删除完成"},
        400: {"description": "请求参数错误"},
        401: {"description": "未授权"},
        500: {"description": "服务器内部错误"}
    }
)
async def batch_delete_fabric_attributes(
        session: SessionDep,
        current_user: CurrentUser,
        fabric_attribute_ids: list[str] = Body(..., embed=True, description="面料属性ID列表")
):
    """批量删除面料数据（软删除）"""
    try:
        result = FabricAttributeService.batch_delete(
            session=session,
            user_id=current_user.id,
            fabric_attribute_ids=fabric_attribute_ids
        )
        return result

    except BadRequestException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"批量删除面料数据失败, 错误: {str(e)}")
        raise HTTPException(status_code=500, detail="批量删除面料数据失败")


@router.get(
    "/{fabric_attribute_id}",
    summary="查询面料数据详情",
    description="""
    查询面料数据详情，包含所有图片信息

    **返回内容:**
    - 面料属性信息
    - 所有图片（主图+辅图）
    - 图片按 sort_order 排序
    - 每张图片包含上传文件的完整信息
    """,
    response_model=FabricAttributePublic,
    responses={
        200: {"description": "查询成功"},
        401: {"description": "未授权"},
        404: {"description": "面料数据不存在"},
        500: {"description": "服务器内部错误"}
    }
)
async def get_fabric_attribute(
        session: SessionDep,
        current_user: CurrentUser,
        fabric_attribute_id: str
):
    """查询面料数据详情"""
    fabric_attribute = FabricAttributeService.get_by_id(
        session=session,
        fabric_attribute_id=fabric_attribute_id,
        include_images=True
    )

    if not fabric_attribute:
        raise HTTPException(status_code=404, detail="面料数据不存在")

    return FabricAttributePublic.model_validate(fabric_attribute)


@router.get(
    "/{fabric_attribute_id}/preview",
    summary="面料数据预览",
    description="""
    面料数据预览（与详情接口相同）

    用于前端预览展示，包含所有图片和属性信息
    """,
    response_model=FabricAttributePublic,
    responses={
        200: {"description": "预览成功"},
        401: {"description": "未授权"},
        404: {"description": "面料数据不存在"},
        500: {"description": "服务器内部错误"}
    }
)
async def preview_fabric_attribute(
        session: SessionDep,
        current_user: CurrentUser,
        fabric_attribute_id: str
):
    """面料数据预览"""
    return await get_fabric_attribute(session, current_user, fabric_attribute_id)


@router.get(
    "",
    summary="查询面料数据列表",
    description="""
    查询面料数据列表，支持多条件筛选、分页、排序

    **支持的筛选条件:**
    - keyword: 关键词（模糊搜索：产品名称、生产标号、成份、颜色）
    - product_name: 产品名称（模糊匹配）
    - production_code: 生产标号（模糊匹配）
    - composition: 成份（模糊匹配）
    - color: 颜色（模糊匹配）
    - elasticity: 弹力（精确匹配）
    - pattern: 纹样（精确匹配）
    - created_by: 创建人ID
    - start_date: 开始日期
    - end_date: 结束日期

    **排序:**
    - sort_by: 排序字段（默认：created_at）
    - sort_order: 排序方式（asc/desc，默认：desc）

    **分页:**
    - page: 页码（从1开始）
    - page_size: 每页数量（1-100）

    **返回内容:**
    - 面料列表（包含主图和辅图数量）
    - 总数
    - 是否有更多数据
    """,
    response_model=FabricAttributesPublic,
    responses={
        200: {"description": "查询成功"},
        401: {"description": "未授权"},
        500: {"description": "服务器内部错误"}
    }
)
async def list_fabric_attributes(
        session: SessionDep,
        current_user: CurrentUser,
        page: int = Query(1, ge=1, description="页码"),
        page_size: int = Query(20, ge=1, le=100, description="每页数量"),
        keyword: Optional[str] = Query(None, description="关键词（模糊搜索）"),
        product_name: Optional[str] = Query(None, description="产品名称"),
        production_code: Optional[str] = Query(None, description="生产标号"),
        composition: Optional[str] = Query(None, description="成份"),
        color: Optional[str] = Query(None, description="颜色"),
        elasticity: Optional[str] = Query(None, description="弹力"),
        pattern: Optional[str] = Query(None, description="纹样"),
        created_by: Optional[str] = Query(None, description="创建人"),
        start_date: Optional[datetime] = Query(None, description="开始日期"),
        end_date: Optional[datetime] = Query(None, description="结束日期"),
        sort_by: str = Query("created_at", description="排序字段"),
        sort_order: str = Query("desc", description="排序方式（asc/desc）")
):
    """查询面料数据列表"""
    try:
        # 🔥 核心逻辑：根据用户角色决定查询范围

        # 管理员或经理：可以查询所有数据
        if created_by is None:
            # 如果没有指定 created_by，查询所有数据（不过滤创建人）
            effective_created_by = current_user.id
            logger.info(f"管理员查询所有数据 - 用户: {current_user.id}")
        else:
            # 如果指定了 created_by，使用指定的值
            effective_created_by = created_by
            logger.info(f"管理员查询指定用户数据 - 用户: {current_user.username}, 查询: {created_by}")

        # 普通用户：只能查询自己的数据

        if created_by and created_by != current_user.id:
            logger.warning(
                f"普通用户尝试查询其他用户数据 - "
                f"当前用户: {current_user.id}, "
                f"尝试查询: {created_by}"
            )
        logger.info(f"普通用户查询自己的数据 - 用户: {current_user.id}")
        result = FabricAttributeService.list(
            session=session,
            page=page,
            page_size=page_size,
            keyword=keyword,
            product_name=product_name,
            production_code=production_code,
            composition=composition,
            color=color,
            elasticity=elasticity,
            pattern=pattern,
            created_by=effective_created_by,
            start_date=start_date,
            end_date=end_date,
            sort_by=sort_by,
            sort_order=sort_order
        )

        # ✅ 直接在这里设置创建人名称
        # ✅ 判断 result 和 data 是否存在
        data_list = []
        for item in result["data"]:
            public_item = FabricAttributePublic.model_validate(item)
            # ✅ 直接设置 created_by_name（不要 model_dump）
            public_item.created_by_name = current_user.name
            data_list.append(public_item)

        return FabricAttributesPublic(
            data=data_list,
            total=result["total"],
            page=result["page"],  # ✅ 新增
            page_size=result["page_size"],  # ✅ 新增
            has_more=result["has_more"]
        )

    except Exception as e:
        logger.error(f"查询面料数据列表失败, 错误: {str(e)}")
        raise HTTPException(status_code=500, detail="查询面料数据列表失败")


@router.get(
    "/search/{field_name}",
    summary="根据单个字段模糊搜索面料数据",
    description="""
    根据单个字段模糊搜索面料数据

    **支持的字段:**
    - product_name: 产品名称
    - production_code: 生产标号
    - composition: 成份
    - weight: 克重
    - color: 颜色
    - elasticity: 弹力
    - pattern: 纹样
    - remark: 备注

    **示例:**
    ```
    GET /fabric-attributes/search/color?field_value=藏青&page=1&page_size=20
    ```

    **返回内容:**
    - 匹配的面料列表（包含所有图片）
    - 总数
    - 是否有更多数据
    """,
    response_model=FabricAttributesPublic,
    responses={
        200: {"description": "搜索成功"},
        400: {"description": "不支持的搜索字段"},
        401: {"description": "未授权"},
        500: {"description": "服务器内部错误"}
    }
)
async def search_by_field(
        session: SessionDep,
        current_user: CurrentUser,
        field_name: str,
        field_value: str = Query(..., description="字段值（模糊匹配）"),
        page: int = Query(1, ge=1, description="页码"),
        page_size: int = Query(20, ge=1, le=100, description="每页数量")
):
    """根据单个字段模糊搜索面料数据"""
    try:
        result = FabricAttributeService.search_by_field(
            session=session,
            field_name=field_name,
            field_value=field_value,
            page=page,
            page_size=page_size
        )

        return FabricAttributesPublic(
            data=[FabricAttributePublic.model_validate(item) for item in result["data"]],
            total=result["total"],
            page=result["page"],  # ✅ 新增
            page_size=result["page_size"],  # ✅ 新增
            has_more=result["has_more"]
        )

    except BadRequestException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"搜索面料数据失败, 错误: {str(e)}")
        raise HTTPException(status_code=500, detail="搜索面料数据失败")


@router.get(
    "/enums/all",
    summary="获取所有枚举值",
    description="""
    获取面料属性相关的所有枚举值

    **返回内容:**
    - elasticity: 弹力枚举
    - pattern: 纹样枚举
    - image_type: 图片类型枚举
    """,
    responses={
        200: {"description": "查询成功"},
        401: {"description": "未授权"}
    }
)
async def get_enums(
        current_user: CurrentUser
):
    """获取所有枚举值"""
    return {
        "elasticity": [
            {"value": "four_way", "label": "四面弹"},
            {"value": "no_stretch", "label": "无弹"},
            {"value": "weft_stretch", "label": "纬弹"}
        ],
        "pattern": [
            {"value": "plaid", "label": "格子"},
            {"value": "stripe", "label": "条子"},
            {"value": "plain", "label": "平纹"},
            {"value": "twill", "label": "斜纹"},
            {"value": "jacquard", "label": "提花"},
            {"value": "random", "label": "乱麻"},
            {"value": "double_layer", "label": "双层"},
            {"value": "brushed", "label": "拉毛"}
        ],
        "image_type": [
            {"value": "main", "label": "主图"},
            {"value": "auxiliary", "label": "辅图"}
        ]
    }


@router.get(
    "/statistics/summary",
    summary="获取面料数据统计",
    description="""
    获取面料数据统计信息

    **返回内容:**
    - total_count: 总数量
    - today_count: 今日新增数量
    - my_count: 我创建的数量
    - by_elasticity: 按弹力分组统计
    - by_pattern: 按纹样分组统计
    """,
    responses={
        200: {"description": "查询成功"},
        401: {"description": "未授权"},
        500: {"description": "服务器内部错误"}
    }
)
async def get_statistics(
        session: SessionDep,
        current_user: CurrentUser
):
    """获取面料数据统计"""
    try:
        statistics = FabricAttributeService.get_statistics(
            session=session,
            user_id=current_user.id
        )
        return statistics

    except Exception as e:
        logger.error(f"获取统计信息失败, 错误: {str(e)}")
        raise HTTPException(status_code=500, detail="获取统计信息失败")
