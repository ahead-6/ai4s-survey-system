# 后端镜像 / Backend image（构建上下文 = 仓库根目录）
#
#   docker build -f backend/Dockerfile -t ai4s-backend .
#
# 设计要点：
# 1. 依赖与源码分两次 COPY：先 pyproject + 源码再 `pip install -e .`，
#    避免「先装依赖后拷代码」导致 editable 安装找不到包目录；
# 2. 运行期源码就在 /app，与本地 `uvicorn backend.main:app` 行为一致；
# 3. data/ 只「预置」不「唯一依赖」——compose 会把宿主机 ./data 挂进来，
#    数据库、账本、产物因此不会随容器删除而丢失。

FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app \
    TZ=Asia/Shanghai

WORKDIR /app

# 系统时区（账本时间戳要能对上北京时间）
RUN apt-get update \
 && apt-get install -y --no-install-recommends tzdata \
 && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml ./
COPY agents ./agents
COPY tools ./tools
COPY ledger ./ledger
COPY llm ./llm
COPY backend ./backend

# 主路径：按 pyproject 安装（editable，源码即运行代码）；失败时退到最小依赖集
RUN pip install --upgrade pip \
 && (pip install -e . || pip install fastapi "uvicorn[standard]" pydantic pydantic-settings)

# 首次启动时的种子数据（挂载 ./data 后以宿主机为准）
COPY data ./data

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/healthz', timeout=3).status==200 else 1)"

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
