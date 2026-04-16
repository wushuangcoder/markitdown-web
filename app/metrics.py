import threading


class _Metrics:
	"""线程安全的轻量指标收集器"""

	def __init__(self) -> None:
		self._lock = threading.Lock()
		self._total: int = 0
		self._failed: int = 0
		self._total_ms: float = 0.0

	def record(self, elapsed_ms: float, *, success: bool) -> None:
		with self._lock:
			self._total += 1
			self._total_ms += elapsed_ms
			if not success:
				self._failed += 1

	@property
	def total(self) -> int:
		return self._total

	@property
	def failed(self) -> int:
		return self._failed

	@property
	def failure_rate(self) -> float:
		"""失败率 0.0 ~ 1.0，无请求时返回 0"""
		return self._failed / self._total if self._total else 0.0

	@property
	def avg_response_ms(self) -> float:
		"""平均响应时间（ms），无请求时返回 0"""
		return self._total_ms / self._total if self._total else 0.0


# 全局单例
metrics = _Metrics()
