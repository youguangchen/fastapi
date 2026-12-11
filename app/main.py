# 创建一个fastapi实例(整个后端干活靠它)
from fastapi import FastAPI
from app.core.logger import logger
from app.core.config import settings

app= FastAPI(title="My First API")

@app.get("/")
def Hello():
    logger.info(f"有人访问了后端:{settings.db_host}")
    return {"Hello": "World"}
