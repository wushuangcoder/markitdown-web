from typing import Any

from pydantic import BaseModel, HttpUrl


class UrlRequest(BaseModel):
	# 使用 HttpUrl 类型，自动校验格式，并防止内网 SSRF
	url: HttpUrl


class ConvertData(BaseModel):
	content: str
	source: str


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
