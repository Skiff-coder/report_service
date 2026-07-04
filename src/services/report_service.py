from datetime import date, timedelta
from typing import List, Dict, Any, Optional
from sqlalchemy import func, and_
from ..core.database import Database
from ..models.db_models import Sale, Visit, Training
from ..models.schemas import FilterParams, Period
from loguru import logger
import pandas as pd
import json
import hashlib


class ReportService:
    def __init__(self):
        self.db = Database()
        self.cache = {}  # Простой кэш в памяти

    def _get_cache_key(self, report_type: str, filters: dict, period: str) -> str:
        """Генерация ключа для кэша"""
        data = f"{report_type}_{period}_{json.dumps(filters, sort_keys=True)}"
        return hashlib.md5(data.encode()).hexdigest()

    def _apply_filters(self, query, model, filters: FilterParams):
        """Применение фильтров к запросу"""
        if filters:
            if filters.date_from:
                query = query.filter(model.sale_date >= filters.date_from)
            if filters.date_to:
                query = query.filter(model.sale_date <= filters.date_to)
            if filters.category:
                query = query.filter(model.category == filters.category)
            if filters.region:
                query = query.filter(model.region == filters.region)
            if filters.manager_id:
                query = query.filter(model.manager_id == filters.manager_id)
        return query

    def get_sales_report(
        self,
        filters: Optional[FilterParams] = None,
        period: Period = Period.MONTH
    ) -> Dict[str, Any]:
        """Получение отчёта по продажам"""
        session = self.db.get_session()

        try:
            query = session.query(Sale)
            query = self._apply_filters(query, Sale, filters)

            # Агрегация по периодам
            if period == Period.DAY:
                date_trunc = func.date_trunc('day', Sale.sale_date)
            elif period == Period.WEEK:
                date_trunc = func.date_trunc('week', Sale.sale_date)
            elif period == Period.MONTH:
                date_trunc = func.date_trunc('month', Sale.sale_date)
            elif period == Period.QUARTER:
                date_trunc = func.date_trunc('quarter', Sale.sale_date)
            else:
                date_trunc = func.date_trunc('year', Sale.sale_date)

            # Группировка
            result = (
                session.query(
                    date_trunc.label('period'),
                    func.count(Sale.id).label('sales_count'),
                    func.sum(Sale.revenue).label('total_revenue'),
                    func.avg(Sale.revenue).label('avg_revenue'),
                    func.sum(Sale.quantity).label('total_quantity'),
                )
                .filter(query._criterion)
                .group_by('period')
                .order_by('period')
                .all()
            )

            data = [
                {
                    'period': row.period.strftime('%Y-%m-%d'),
                    'sales_count': int(row.sales_count),
                    'total_revenue': float(row.total_revenue or 0),
                    'avg_revenue': float(row.avg_revenue or 0),
                    'total_quantity': int(row.total_quantity or 0),
                }
                for row in result
            ]

            return {
                'data': data,
                'total': len(data),
                'filters': filters.dict() if filters else {},
                'period': period.value,
            }

        finally:
            session.close()

    def get_sales_summary(self, filters: Optional[FilterParams] = None) -> Dict[str, Any]:
        """Сводка по продажам"""
        session = self.db.get_session()

        try:
            query = session.query(Sale)
            query = self._apply_filters(query, Sale, filters)

            total_revenue = query.with_entities(func.sum(Sale.revenue)).scalar() or 0
            total_sales = query.with_entities(func.count(Sale.id)).scalar() or 0
            avg_check = total_revenue / total_sales if total_sales > 0 else 0

            # Топ-категории
            top_categories = (
                session.query(
                    Sale.category,
                    func.sum(Sale.revenue).label('revenue')
                )
                .filter(query._criterion)
                .group_by(Sale.category)
                .order_by(func.sum(Sale.revenue).desc())
                .limit(5)
                .all()
            )

            # Топ-регионы
            top_regions = (
                session.query(
                    Sale.region,
                    func.sum(Sale.revenue).label('revenue')
                )
                .filter(query._criterion)
                .group_by(Sale.region)
                .order_by(func.sum(Sale.revenue).desc())
                .limit(5)
                .all()
            )

            return {
                'total_revenue': float(total_revenue),
                'total_sales': int(total_sales),
                'avg_check': float(avg_check),
                'top_categories': [
                    {'category': c, 'revenue': float(r)}
                    for c, r in top_categories
                ],
                'top_regions': [
                    {'region': r, 'revenue': float(rev)}
                    for r, rev in top_regions
                ],
            }

        finally:
            session.close()

    def export_to_excel(self, data: List[Dict], filename: str) -> str:
        """Экспорт данных в Excel"""
        import openpyxl
        from openpyxl.styles import Font, Alignment, PatternFill

        df = pd.DataFrame(data)
        filepath = f"exports/{filename}.xlsx"

        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Report', index=False)

            # Стилизация
            workbook = writer.book
            worksheet = writer.sheets['Report']

            # Заголовки жирным
            for cell in worksheet[1]:
                cell.font = Font(bold=True)
                cell.alignment = Alignment(horizontal='center')

            # Автоширина колонок
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width

        return filepath