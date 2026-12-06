# 前端镜像 / Frontend image（多阶段：Vite 构建 → Nginx 托管）
#
#   docker build -f frontend/Dockerfile -t ai4s-frontend .
#
# 构建期注入 `VITE_API_BASE=/api`：页面里所有 REST 走 `/api/...`，
# WebSocket 走 `ws://<host>/api/ws/timeline`，由同容器的 Nginx 反代到 backend:8000。
# 这样浏览器只访问一个端口，不存在跨域与「前端容器地址写死」的问题。

FROM node:24-alpine AS build

WORKDIR /app

COPY frontend/package.json ./
RUN npm install --no-audit --no-fund

COPY frontend/ ./

ARG VITE_API_BASE=/api
ENV VITE_API_BASE=$VITE_API_BASE
RUN npm run build


FROM nginx:1.28-alpine AS runtime

# 静态资源与反代规则
COPY frontend/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD wget -qO- http://127.0.0.1/ >/dev/null || exit 1

CMD ["nginx", "-g", "daemon off;"]
