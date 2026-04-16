from fastapi import APIRouter

from app.converter import _EXECUTOR
from app.metrics import metrics
from app.models import HealthData, Response, ThreadPoolStats

router = APIRouter(tags=["健康检查"])


@router.get("/health", response_model=Response, summary="健康检查")
async def health():
	# 不打日志，避免高频轮询刷屏
	return Response.ok(HealthData(
		thread_pool=ThreadPoolStats(
			active_threads=len(_EXECUTOR._threads),
			pending_tasks=_EXECUTOR._work_queue.qsize(),
		),
		total_requests=metrics.total,
		failure_rate=round(metrics.failure_rate, 4),
		avg_response_ms=round(metrics.avg_response_ms, 2),
	))
