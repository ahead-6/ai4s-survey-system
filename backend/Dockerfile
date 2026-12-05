# 后端镜像 / Backend image（构建上下文为仓库根目录）
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# 先装依赖以利用镜像层缓存
COPY pyproject.toml ./
RUN pip install --upgrade pip && pip install -e . || pip install fastapi uvicorn[standard] pydantic pydantic-settings

COPY agents ./agents
COPY tools ./tools
COPY ledger ./ledger
COPY backend ./backend
COPY data ./data

EXPOSE 8000

# step 2：单文件应用（backend/main.py）；P2 拆分路由后仍走同一入口
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
