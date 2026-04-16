from typing import Any

from pydantic import BaseModel, HttpUrl


class UrlRequest(BaseModel):
	# 使用 HttpUrl 类型，自动校验格式，并防止内网 SSRF
	url: HttpUrl


class ConvertData(BaseModel):
	content: str
	source: str


class ThreadPoolStats(BaseModel):
	active_threads: int  # 已创建的线程数（含空闲）
	pending_tasks: int   # 排队等待执行的任务数


class HealthData(BaseModel):
	thread_pool: ThreadPoolStats
	total_requests: int       # 累计转换请求数
	failure_rate: float       # 失败率（0.0 ~ 1.0）
	avg_response_ms: float    # 平均响应时间（ms）


class Response(BaseModel):
	code: int
	message: str
	data: Any = None

	@classmethod
	def ok(cls, data: Any = None, message: str = "success") -> "Response":
		return cls(code=200, message=message, data=data)

	@classmethod
	def error(cls, message: str) -> "Response":
		return cls(code=500, message=message, data=None)
