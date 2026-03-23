# 设备管理服务 Dockerfile
FROM python:3.11-slim

WORKDIR /app

# 安装依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 复制代码
COPY common/ ./common/
COPY services/device/ ./services/device/

# 暴露端口
EXPOSE 8000

# 启动命令
CMD ["python", "-m", "uvicorn", "services.device.main:app", "--host", "0.0.0.0", "--port", "8000"]
