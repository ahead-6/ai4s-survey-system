# 前端镜像 / Frontend image（开发期用 Vite dev server；P6 改为 nginx 静态托管）
FROM node:20-alpine

WORKDIR /app

COPY frontend/package.json ./
RUN npm install

COPY frontend ./

EXPOSE 5173

CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]
