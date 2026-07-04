import os
import sys
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger

from .api.routes import router
from .core.database import Database

# Настройка логов
logger.remove()

# Вывод в консоль — всегда
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{message}</cyan>",
    level="INFO"
)

# Вывод в файл — только если мы НЕ в тестах и папка logs существует или может быть создана
if not os.environ.get("PYTEST_RUNNING"):
    logs_dir = Path("logs")
    if not logs_dir.exists():
        try:
            logs_dir.mkdir(parents=True, exist_ok=True)
        except PermissionError:
            logger.warning("Не удалось создать папку logs, файловый логгер отключён")
        else:
            logger.add("logs/app.log", rotation="1 day", retention="7 days", level="DEBUG")
    else:
        logger.add("logs/app.log", rotation="1 day", retention="7 days", level="DEBUG")

# Создание приложения
app = FastAPI(
    title="Report Service",
    description="Сервис для построения отчётов и дашбордов",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение роутов
app.include_router(router)


@app.on_event("startup")
async def startup():
    """Инициализация при старте"""
    logger.info("Starting Report Service...")
    db = Database()
    db.create_tables()
    logger.info("Database tables created/verified")


@app.get("/")
async def root():
    return {
        "service": "Report Service",
        "version": "1.0.0",
        "docs": "/docs",
        "status": "running"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )