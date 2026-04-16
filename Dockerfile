FROM python:3.12-slim

# 安装 uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# 创建非 root 用户，提升运行时安全性
RUN groupadd -r app && useradd -r -g app app

WORKDIR /app

# 先复制依赖文件，充分利用 Docker 层缓存
# 只要 pyproject.toml / uv.lock 不变，依赖层就不会重建
COPY pyproject.toml uv.lock ./

# 安装生产依赖（跳过 dev 依赖，不安装项目本身）
RUN uv sync --frozen --no-install-project --no-dev

# 复制源码（放在依赖层之后，代码变更不触发依赖重装）
COPY app/ ./app/

# 修改文件归属
RUN chown -R app:app /app

USER app

# 将 venv bin 加入 PATH，直接调用 uvicorn 而非 uv run
ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8000

# ---------- 多进程配置 ----------
# WORKERS      - worker 进程数，建议设为 CPU 核心数 * 2 + 1，默认 4
# PORT         - 监听端口，默认 8000
# uvicorn 捕获 SIGTERM / SIGINT 并优雅退出，exec 确保信号直达 uvicorn（PID 1 问题）
ENV WORKERS=4
ENV PORT=8000

CMD ["sh", "-c", "exec uvicorn app.main:app --host 0.0.0.0 --port $PORT --workers $WORKERS"]
