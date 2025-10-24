import json
import logging
import urllib.parse

import requests
from fastapi import UploadFile, APIRouter, Depends, HTTPException, Query  # ✅ 添加 Query
from starlette.responses import StreamingResponse

from app.configs import app_config
from app.core.exception import BadRequestException

from app.deps import CurrentUser, Storage, SessionDep, get_current_user
from app.models.base import Message
from app.models.datasets import UploadFilePublic
from app.services.upload_file_service import UploadFileService

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/files",
    tags=["文件"],
    # dependencies=[Depends(get_current_user)]
)


@router.post(
    "/upload",
    summary="文件上传",
    response_model=UploadFilePublic
)
async def upload(
        session: SessionDep,
        current_user: CurrentUser,
        storage: Storage,
        file: UploadFile,
        force_upload: bool = Query(False, description="是否强制上传（跳过 Hash 去重检查）")  # ✅ 添加参数
):
    """文件上传"""
    # ✅ 修复：正确解包元组
    upload_file, is_new = UploadFileService.create(
        session=session,
        user_id=current_user.id,
        storage=storage,
        file=file,
        force_upload=force_upload  # ✅ 传递参数
    )
    # ✅ 转换为公开模型
    upload_file_public = UploadFilePublic.model_validate(upload_file)

    # ✅ 设置重复标识（is_new=False 表示是重复文件）
    upload_file_public.is_duplicate = not is_new

    return upload_file_public


@router.get("/{upload_file_id}/file-preview", summary="文件预览")
async def file_preview(  # ✅ 修改函数名（原来和 upload 重名了）
        session: SessionDep,
        storage: Storage,
        upload_file_id: str
):
    """文件预览"""
    upload_file = UploadFileService.get_by_id(
        session=session, upload_file_id=upload_file_id
    )
    if not upload_file:
        raise HTTPException(status_code=404, detail="Not Found")
    encoded_filename = urllib.parse.quote(upload_file.name)
    return StreamingResponse(
        storage.load_stream(upload_file.key),
        media_type="application/octet-stream",
        headers={"Content-Disposition": f"attachment;filename={encoded_filename}"}
    )


@router.post("/image_ocr", summary="图片OCR")
async def image_ocr(
        files: list[UploadFile]
):
    image_files = []
    for file in files:
        image_files.append(
            ('files', (file.filename, file.file, file.content_type))
        )

    mineru_api = f"{app_config.MINERU_HOST}:{app_config.MINERU_API_PORT}"
    data = {
        # 不返回MD格式文本
        "return_md": False,
        # 关闭公式功能
        "formula_enable": False,
        # 返回中间输出
        "return_middle_json": True
    }
    response = requests.post(f"{mineru_api}/file_parse", data=data, files=image_files)
    response_json = response.json()
    results = response_json.get("results", {})
    pages = []
    for k, v in results.items():
        middle_json = v.get("middle_json", {})
        if isinstance(middle_json, str):
            middle_json = json.loads(middle_json)
        pdf_pages = middle_json.get("pdf_info", [])
        for pdf_page in pdf_pages:
            preproc_blocks = pdf_page.get("preproc_blocks", [])
            page_size = pdf_page.get("page_size", [0, 0])
            lines = []

            for preproc_block in preproc_blocks:
                preproc_lines = preproc_block.get("lines", [])
                for preproc_line in preproc_lines:
                    spans = preproc_line.get("spans", [])
                    for span in spans:
                        bbox = span.get("bbox", [0, 0, 0, 0])
                        line = {
                            "conf": span.get("score"),
                            "content": span.get("content"),
                            "coord": [
                                {
                                    "x": bbox[0],
                                    "y": bbox[1]
                                },
                                {
                                    "x": bbox[2],
                                    "y": bbox[1]
                                },
                                {
                                    "x": bbox[2],
                                    "y": bbox[3],
                                },
                                {
                                    "x": bbox[0],
                                    "y": bbox[3],
                                }
                            ],

                        }
                        lines.append(line)

            page = {
                "width": page_size[0],
                "height": page_size[1],
                "lines": lines,
            }
            pages.append(page)

    return {
        "pages": pages
    }


@router.delete(
    "/{upload_file_id}",
    summary="删除文件（软删除）",
    response_model=Message
)
async def delete_file(
        session: SessionDep,
        current_user: CurrentUser,
        storage: Storage,
        upload_file_id: str
):
    """
    删除文件（软删除）

    - **upload_file_id**: 文件ID

    注意：
    - 只能删除自己上传的文件
    - 如果文件被引用（文档或面料属性），则无法删除
    - 软删除不会删除存储中的物理文件
    """
    try:
        UploadFileService.delete_by_id(
            session=session,
            storage=storage,
            upload_file_id=upload_file_id,
            user_id=current_user.id
        )
        return Message(detail="文件删除成功")
    except BadRequestException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"删除文件失败: {upload_file_id}, 错误: {str(e)}")
        raise HTTPException(status_code=500, detail="文件删除失败")


@router.delete(
    "/{upload_file_id}/hard",
    summary="物理删除文件（硬删除）",
    response_model=Message
)
async def hard_delete_file(
        session: SessionDep,
        current_user: CurrentUser,
        storage: Storage,
        upload_file_id: str
):
    """
    物理删除文件（硬删除）

    - **upload_file_id**: 文件ID

    警告：
    - 此操作不可恢复
    - 会删除存储中的物理文件
    - 只能删除未被引用的文件
    """
    try:
        UploadFileService.hard_delete_by_id(
            session=session,
            storage=storage,
            upload_file_id=upload_file_id,
            user_id=current_user.id
        )
        return Message(detail="文件物理删除成功")
    except BadRequestException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"物理删除文件失败: {upload_file_id}, 错误: {str(e)}")
        raise HTTPException(status_code=500, detail="文件物理删除失败")


@router.post(
    "/batch-delete",
    summary="批量删除文件",
    response_model=dict
)
async def batch_delete_files(
        session: SessionDep,
        current_user: CurrentUser,
        storage: Storage,
        file_ids: list[str]
):
    """
    批量删除文件（软删除）

    - **file_ids**: 文件ID列表

    返回删除结果统计：
    - total: 总数
    - success: 成功数量
    - failed: 失败数量
    - failed_files: 失败的文件详情
    """
    try:
        result = UploadFileService.batch_delete(
            session=session,
            storage=storage,
            upload_file_ids=file_ids,
            user_id=current_user.id
        )
        return result
    except BadRequestException as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"批量删除文件失败, 错误: {str(e)}")
        raise HTTPException(status_code=500, detail="批量删除文件失败")
