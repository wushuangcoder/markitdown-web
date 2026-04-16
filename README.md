# markitdown-web

为 [markitdown](https://github.com/microsoft/markitdown) 封装的 HTTP 服务，通过 REST API 将 PDF、Word、Excel、PPT、HTML 等格式转换为 Markdown。

## 接口

| 方法     | 路径              | 说明                      |
|--------|-----------------|-------------------------|
| `GET`  | `/health`       | 健康检查                    |
| `POST` | `/convert/file` | 上传文件转换为 Markdown        |
| `POST` | `/convert/url`  | 从 URL 抓取内容并转换为 Markdown |

交互式文档：`http://localhost:8000/docs`

### 请求示例

```bash
# 文件转换
curl -X POST http://localhost:8000/convert/file \
  -F "file=@report.pdf"

# URL 转换
curl -X POST http://localhost:8000/convert/url \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
```

### 响应格式

```json
{
  "code": 200,
  "message": "success",
  "data": {
    "content": "# 转换后的 Markdown 内容...",
    "source": "report.pdf"
  }
}
```

错误响应：

| HTTP 状态码 | code | 场景            |
|----------|------|---------------|
| 500      | 500  | 转换失败 / 参数校验错误 |
| 408      | 500  | 转换超时          |
| 413      | 500  | 文件超过大小限制      |

## 本地开发

**前置条件**：Python 3.12+、[uv](https://docs.astral.sh/uv/)

```bash
# 安装依赖
uv sync

# 启动开发服务器（热重载）
uv run uvicorn app.main:app --reload
```

## Docker 部署

```bash
# 构建镜像
docker build -t markitdown-web .

# 启动容器
docker run -p 8000:8000 markitdown-web
```

### 环境变量

| 变量                      | 默认值          | 说明                                      |
|-------------------------|--------------|-----------------------------------------|
| `WORKERS`               | `4`          | uvicorn worker 进程数，建议设为 CPU 核心数 × 2 + 1 |
| `PORT`                  | `8000`       | 监听端口                                    |
| `MAX_FILE_SIZE`         | `1073741824` | 上传文件大小上限（字节），默认 1 GB                    |
| `CONVERTER_MAX_WORKERS` | `8`          | 转换线程池大小                                 |
| `CONVERTER_TIMEOUT`     | `180`        | 单次转换超时时间（秒）                             |

```bash
docker run -p 8000:8000 \
  -e WORKERS=8 \
  -e CONVERTER_TIMEOUT=300 \
  markitdown-web
```

## 项目结构

```
markitdown-web/
├── app/
│   ├── main.py          # FastAPI app、日志、异常处理、路由注册
│   ├── converter.py     # MarkItDown 异步封装（线程池 + 超时）
│   ├── models.py        # Pydantic 请求/响应模型
│   └── routers/
│       ├── health.py    # GET /health
│       └── convert.py  # POST /convert/file  POST /convert/url
├── pyproject.toml
├── Dockerfile
└── .dockerignore
```

## 支持格式

PDF、Word（.docx）、Excel（.xlsx/.xls）、PowerPoint（.pptx）、HTML、纯文本等。完整列表见 [markitdown 文档](https://github.com/microsoft/markitdown)。
