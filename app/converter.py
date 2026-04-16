import asyncio
import os
import tempfile
from concurrent.futures import ThreadPoolExecutor
from functools import partial

from markitdown import MarkItDown

# 单例，避免重复初始化
_md = MarkItDown()

# 自定义线程池：限制并发转换数量，防止任务无限堆积耗尽资源
# max_workers 可通过环境变量调整
_MAX_WORKERS = int(os.getenv("CONVERTER_MAX_WORKERS", "8"))
_EXECUTOR = ThreadPoolExecutor(max_workers=_MAX_WORKERS, thread_name_prefix="converter")

# 单次转换超时时间（秒），可通过环境变量调整
CONVERT_TIMEOUT = int(os.getenv("CONVERTER_TIMEOUT", "180"))


def _convert_stream(data: bytes, filename: str) -> str:
	"""同步转换文件字节流为 Markdown（在线程池中运行）

	markitdown 的 convert_stream 对部分格式（如 HTML）解析不完整，
	需写入带正确扩展名的临时文件再用 convert() 处理。
	"""
	suffix = os.path.splitext(filename)[1] or ".bin"
	with tempfile.NamedTemporaryFile(suffix=suffix, delete=False) as f:
		f.write(data)
		tmp_path = f.name
	try:
		result = _md.convert(tmp_path)
		return result.text_content
	finally:
		os.unlink(tmp_path)


def _convert_url(url: str) -> str:
	"""同步转换 URL 为 Markdown（在线程池中运行）"""
	result = _md.convert(url)
	return result.text_content


async def convert_file(data: bytes, filename: str) -> str:
	"""异步：将上传文件转换为 Markdown，带超时控制"""
	loop = asyncio.get_running_loop()
	return await asyncio.wait_for(
		loop.run_in_executor(_EXECUTOR, partial(_convert_stream, data, filename)),
		timeout=CONVERT_TIMEOUT,
	)


async def convert_url(url: str) -> str:
	"""异步：将 URL 内容转换为 Markdown，带超时控制"""
	loop = asyncio.get_running_loop()
	return await asyncio.wait_for(
		loop.run_in_executor(_EXECUTOR, partial(_convert_url, url)),
		timeout=CONVERT_TIMEOUT,
	)
