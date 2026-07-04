from pydantic import BaseModel, Field
from datetime import datetime, date
from typing import Optional, List
from enum import Enum


class Period(str, Enum):
    """Периоды агрегации"""
    DAY = "day"
    WEEK = "week"
    MONTH = "month"
    QUARTER = "quarter"
    YEAR = "year"


class FilterParams(BaseModel):
    """Параметры фильтрации для отчёта"""
    date_from: Optional[date] = Field(None, description="Начальная дата")
    date_to: Optional[date] = Field(None, description="Конечная дата")
    category: Optional[str] = Field(None, description="Категория товара/услуги")
    region: Optional[str] = Field(None, description="Регион")
    manager_id: Optional[int] = Field(None, description="ID менеджера")


class ReportRequest(BaseModel):
    """Запрос на построение отчёта"""
    report_type: str = Field(..., description="Тип отчёта: sales, visits, training")
    period: Period = Field(Period.MONTH, description="Период агрегации")
    filters: Optional[FilterParams] = Field(None, description="Фильтры")
    export_format: Optional[str] = Field("json", description="Формат: json, excel, pdf")


class SalesRow(BaseModel):
    """Строка отчёта по продажам"""
    date: date
    category: str
    region: str
    sales_count: int
    revenue: float
    avg_check: float
    manager_id: int


class ReportResponse(BaseModel):
    """Ответ на запрос отчёта"""
    report_id: str
    generated_at: datetime
    period: str
    filters: Optional[dict]
    total_rows: int
    data: List[dict]
    cache_hit: bool = False