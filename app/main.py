import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pythonjsonlogger.json import JsonFormatter

from app.models import Response
from app.routers import convert, health


# ---------- 结构化日志 ----------
class _HealthCheckFilter(logging.Filter):
	"""过滤掉 uvicorn access log 中的 /health 请求，避免高频轮询刷屏"""

	def filter(self, record: logging.LogRecord) -> bool:
		return "/health" not in record.getMessage()


def _setup_logging() -> None:
	"""配置 JSON 结构化日志，便于对接 ELK / Loki 等日志平台"""
	handler = logging.StreamHandler()
	formatter = JsonFormatter(
		fmt="%(asctime)s %(name)s %(levelname)s %(message)s",
		datefmt="%Y-%m-%dT%H:%M:%S",
		json_ensure_ascii=False,
	)
	handler.setFormatter(formatter)
	root = logging.getLogger()
	root.addHandler(handler)
	root.setLevel(logging.INFO)

	# 单独给 uvicorn access logger 挂过滤器
	logging.getLogger("uvicorn.access").addFilter(_HealthCheckFilter())


_setup_logging()

# ---------- FastAPI App ----------
app = FastAPI(
	title="markitdown-web",
	description="将各种文件格式（PDF、Word、Excel、PPT、HTML 等）转换为 Markdown 的 HTTP 服务",
	version="0.1.0",
)

# ---------- 注册路由 ----------
app.include_router(health.router)
app.include_router(convert.router)


# ---------- 全局异常处理 ----------
def _fmt_validation_error(exc: RequestValidationError) -> str:
	"""将 Pydantic 校验错误提炼为一句话"""
	parts = []
	for e in exc.errors():
		field = e["loc"][-1] if e["loc"] else "unknown"
		msg = e["msg"]
		parts.append(f"{field}: {msg}")
	return "；".join(parts)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):  # noqa: ARG001
	return JSONResponse(
		status_code=500,
		content=Response.error(_fmt_validation_error(exc)).model_dump(),
	)
