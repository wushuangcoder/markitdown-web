from fastapi import APIRouter

from app.models import Response

router = APIRouter(tags=["健康检查"])


@router.get("/health", response_model=Response, summary="健康检查")
async def health():
	return Response.ok()
