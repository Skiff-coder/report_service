import pytest
from datetime import date, timedelta
from src.services.report_service import ReportService
from src.services.data_generator import DataGenerator
from src.models.schemas import FilterParams, Period


def test_report_service_init():
    """Проверка инициализации ReportService"""
    service = ReportService()
    assert service.db is not None
    assert isinstance(service.cache, dict)


def test_data_generator_init():
    """Проверка инициализации DataGenerator"""
    generator = DataGenerator()
    assert generator.categories is not None
    assert len(generator.categories) > 0
    assert generator.regions is not None
    assert len(generator.regions) > 0


def test_generate_cache_key():
    """Проверка генерации ключа кэша"""
    service = ReportService()
    key1 = service._get_cache_key("sales", {"date_from": "2024-01-01"}, "month")
    key2 = service._get_cache_key("sales", {"date_from": "2024-01-01"}, "month")
    key3 = service._get_cache_key("sales", {"date_from": "2024-02-01"}, "month")

    # Одинаковые параметры дают одинаковый ключ
    assert key1 == key2
    # Разные параметры дают разные ключи
    assert key1 != key3
    assert isinstance(key1, str)
    assert len(key1) == 32  # MD5 хеш


def test_filter_params_defaults():
    """Проверка модели FilterParams со значениями по умолчанию"""
    params = FilterParams()
    assert params.date_from is None
    assert params.date_to is None
    assert params.category is None
    assert params.region is None
    assert params.manager_id is None


def test_filter_params_with_values():
    """Проверка модели FilterParams с переданными значениями"""
    date_from = date(2024, 1, 1)
    date_to = date(2024, 12, 31)
    params = FilterParams(
        date_from=date_from,
        date_to=date_to,
        category="Электроника",
        region="Москва",
        manager_id=5
    )
    assert params.date_from == date_from
    assert params.date_to == date_to
    assert params.category == "Электроника"
    assert params.region == "Москва"
    assert params.manager_id == 5


def test_period_enum():
    """Проверка перечисления периодов"""
    assert Period.DAY.value == "day"
    assert Period.WEEK.value == "week"
    assert Period.MONTH.value == "month"
    assert Period.QUARTER.value == "quarter"
    assert Period.YEAR.value == "year"