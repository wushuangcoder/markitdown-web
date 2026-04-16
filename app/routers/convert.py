import asyncio
import logging
import os
import time

from fastapi import APIRouter, File, Request, UploadFile
from fastapi.responses import JSONResponse

from app.converter import CONVERT_TIMEOUT, convert_file, convert_url
from app.metrics import metrics
from app.models import ConvertData, Response, UrlRequest

logger = logging.getLogger(__name__)

# 文件大小限制，默认 1 GB，可通过环境变量调整
MAX_FILE_SIZE: int = int(os.getenv("MAX_FILE_SIZE", str(1000 * 1024 * 1024)))

router = APIRouter(prefix="/convert", tags=["转换"])


# ---------- 工具函数 ----------
def _err500(message: str) -> JSONResponse:
	return JSONResponse(status_code=500, content=Response.error(message).model_dump())


def _err413(message: str) -> JSONResponse:
	return JSONResponse(status_code=413, content=Response.error(message).model_dump())


def _err408(message: str) -> JSONResponse:
	return JSONResponse(status_code=408, content=Response.error(message).model_dump())


# ---------- 路由 ----------
@router.post("/file", response_model=Response, summary="上传文件转换为 Markdown")
async def convert_file_endpoint(request: Request, file: UploadFile = File(...)):
	# 优先通过 Content-Length 提前拦截超大文件，避免无效读取
	content_length = request.headers.get("content-length")
	if content_length and int(content_length) > MAX_FILE_SIZE:
		return _err413(f"文件超过 {MAX_FILE_SIZE // 1024 // 1024}MB 限制")

	data = await file.read()

	if not data:
		return _err500("文件内容为空")

	if len(data) > MAX_FILE_SIZE:
		return _err413(f"文件超过 {MAX_FILE_SIZE // 1024 // 1024}MB 限制")

	start = time.monotonic()
	success = False
	try:
		content = await convert_file(data, file.filename or "upload")
		success = True
	except asyncio.TimeoutError:
		logger.warning("文件转换超时: filename=%s, timeout=%ss", file.filename, CONVERT_TIMEOUT)
		return _err408(f"转换超时（超过 {CONVERT_TIMEOUT}s）：{file.filename}")
	except Exception as e:
		logger.exception("文件转换失败: filename=%s", file.filename)
		reason = str(e).strip().splitlines()[-1] or type(e).__name__
		return _err500(f"{file.filename} 转换失败：{reason}")
	finally:
		metrics.record((time.monotonic() - start) * 1000, success=success)

	logger.info("文件转换成功: filename=%s, size=%d", file.filename, len(data))
	return Response.ok(ConvertData(content=content, source=file.filename or "upload"))


@router.post("/url", response_model=Response, summary="从 URL 获取内容并转换为 Markdown")
async def convert_url_endpoint(body: UrlRequest):
	url_str = str(body.url)

	start = time.monotonic()
	success = False
	try:
		content = await convert_url(url_str)
		success = True
	except asyncio.TimeoutError:
		logger.warning("URL 转换超时: url=%s, timeout=%ss", url_str, CONVERT_TIMEOUT)
		return _err408(f"转换超时（超过 {CONVERT_TIMEOUT}s）：{url_str}")
	except Exception as e:
		logger.exception("URL 转换失败: url=%s", url_str)
		reason = str(e).strip().splitlines()[-1] or type(e).__name__
		return _err500(f"URL 转换失败：{reason}")
	finally:
		metrics.record((time.monotonic() - start) * 1000, success=success)

	logger.info("URL 转换成功: url=%s", url_str)
	return Response.ok(ConvertData(content=content, source=url_str))
