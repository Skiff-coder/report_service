from fastapi import APIRouter, HTTPException, Query, Body
from fastapi.responses import FileResponse, JSONResponse
from typing import Optional, List
from datetime import date

from ..models.schemas import FilterParams, Period, ReportRequest
from ..services.report_service import ReportService
from ..services.data_generator import DataGenerator
from loguru import logger

router = APIRouter(prefix="/api/v1", tags=["reports"])
report_service = ReportService()


@router.get("/health")
async def health_check():
    """Проверка работоспособности"""
    return {"status": "ok", "service": "report_service"}


@router.post("/generate-data")
async def generate_data(days: int = Query(90, ge=1, le=730)):
    """Генерация тестовых данных"""
    generator = DataGenerator()
    generator.generate_all(days=days)
    return {"status": "success", "message": f"Generated data for {days} days"}


@router.post("/sales")
async def get_sales_report(
    filters: Optional[FilterParams] = None,
    period: Period = Period.MONTH
):
    """Получение отчёта по продажам"""
    try:
        result = report_service.get_sales_report(filters, period)
        return {
            "status": "success",
            "data": result
        }
    except Exception as e:
        logger.error(f"Error generating sales report: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/sales/summary")
async def get_sales_summary(
    date_from: Optional[date] = None,
    date_to: Optional[date] = None,
    category: Optional[str] = None,
    region: Optional[str] = None,
    manager_id: Optional[int] = None,
):
    """Сводка по продажам"""
    filters = FilterParams(
        date_from=date_from,
        date_to=date_to,
        category=category,
        region=region,
        manager_id=manager_id
    )

    try:
        result = report_service.get_sales_summary(filters)
        return {
            "status": "success",
            "data": result
        }
    except Exception as e:
        logger.error(f"Error generating sales summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/export/excel")
async def export_to_excel(data: List[dict] = Body(...)):
    """Экспорт данных в Excel"""
    try:
        filename = f"report_{date.today().isoformat()}"
        filepath = report_service.export_to_excel(data, filename)
        return FileResponse(
            filepath,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            filename=f"{filename}.xlsx"
        )
    except Exception as e:
        logger.error(f"Error exporting to Excel: {e}")
        raise HTTPException(status_code=500, detail=str(e))