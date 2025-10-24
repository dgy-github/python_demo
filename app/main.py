import logging

from fastapi.openapi.docs import get_redoc_html
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from .core.exception import CustomException

from .extensions.ext_logging import init_logging
from .extensions.ext_redis import init_redis
from .routers import api_router
from fastapi import FastAPI
app = FastAPI(
    openapi_url="/fabric/openapi.json",
    responses={
        400: {
            "description": "请求参数异常",
            "content": {
                "application/json": {
                    "example": {
                        "error_code": 'bad_request',
                        "detail": "参数异常"
                    }
                }
            }
        },
        500: {
            "description": "系统异常",
            "content": {
                "application/json": {
                    "example": {
                        "error_code": 'internal_server_error',
                        "detail": "系统异常,请稍后再试"
                    }
                }
            }
        }
    }
)

# 初始化配置
init_logging()
# 添加路由
logger = logging.getLogger(__name__)

# 添加路由
app.include_router(api_router)


@app.exception_handler(Exception)
async def global_exception_handler(request, e: Exception):
    logger.exception(f"Global exception path:{request.url.path}, msg: {str(e)}")
    return JSONResponse(
        status_code=500,
        content={
            "error_code": 'internal_server_error',
            "detail": "系统异常,请稍后再试",
        }
    )


@app.exception_handler(CustomException)
async def custom_exception_handler(request, cuEx: CustomException):
    logger.exception(f"Validation exception path: {request.url.path}, msg: {str(cuEx)}")
    return JSONResponse(
        status_code=cuEx.http_code,
        content={
            "error_code": cuEx.error_code,
            "detail": cuEx.detail,
        }
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, rve: RequestValidationError):
    logger.exception(f"Validation exception path: {request.url.path}, msg: {str(rve)}")
    return JSONResponse(
        status_code=400,
        content={
            "error_code": 'bad_request',
            "detail": "参数异常",
        }
    )


@app.get("/fabric/redoc", include_in_schema=False)
async def redoc_html():
    return get_redoc_html(
        openapi_url="/fabric/openapi.json",
        title=app.title + " - ReDoc",
        redoc_js_url="http://minio-oss.svite.com/omni-common/redoc.standalone.js",
        with_google_fonts=False
    )