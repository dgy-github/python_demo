from fastapi import APIRouter

from app.routers.upload_file.files import router as upload_file_router
from app.routers.fabric_attributes import router as fabric_attributes_router
api_router = APIRouter(prefix="/n-fabric/api")


api_router.include_router(upload_file_router)
api_router.include_router(fabric_attributes_router)

