from datetime import datetime, timedelta, date
import random
from ..models.db_models import Sale, Visit, Training
from ..core.database import Database
from loguru import logger


class DataGenerator:
    def __init__(self):
        self.db = Database()
        self.categories = ["Электроника", "Одежда", "Продукты", "Книги", "Спорт"]
        self.regions = ["Москва", "СПб", "Казань", "Новосибирск", "Екатеринбург"]
        self.products = {
            "Электроника": ["Телефон", "Ноутбук", "Планшет", "Наушники"],
            "Одежда": ["Футболка", "Джинсы", "Куртка", "Кроссовки"],
            "Продукты": ["Хлеб", "Молоко", "Мясо", "Овощи"],
            "Книги": ["Роман", "Учебник", "Детектив"],
            "Спорт": ["Мяч", "Фитнес-браслет", "Гантели"]
        }
        self.training_types = ["Групповая", "Индивидуальная", "Кардио", "Силовая"]

    def generate_sales(self, days: int = 365, records_per_day: int = 20):
        """Генерация продаж"""
        session = self.db.get_session()
        count = 0
        base_date = date.today() - timedelta(days=days)

        for i in range(days):
            current_date = base_date + timedelta(days=i)
            for _ in range(records_per_day):
                category = random.choice(self.categories)
                product = random.choice(self.products[category])
                quantity = random.randint(1, 5)
                price = round(random.uniform(100, 50000), 2)
                revenue = round(price * quantity, 2)

                sale = Sale(
                    sale_date=current_date,
                    category=category,
                    region=random.choice(self.regions),
                    product_name=product,
                    quantity=quantity,
                    price=price,
                    revenue=revenue,
                    manager_id=random.randint(1, 20),
                    client_id=random.randint(1, 100)
                )
                session.add(sale)
                count += 1

            if i % 30 == 0:
                session.commit()
                logger.info(f"Сгенерировано {count} продаж")

        session.commit()
        logger.info(f"Всего сгенерировано {count} продаж")
        session.close()

    def generate_visits(self, days: int = 365):
        """Генерация посещаемости"""
        session = self.db.get_session()
        count = 0
        base_date = date.today() - timedelta(days=days)

        for i in range(days):
            current_date = base_date + timedelta(days=i)
            for region in self.regions:
                # По 1-5 записи на регион в день
                for _ in range(random.randint(1, 3)):
                    visit = Visit(
                        visit_date=current_date,
                        region=region,
                        location=f"{region} Центр",
                        visitor_count=random.randint(10, 200),
                        avg_duration_minutes=round(random.uniform(15, 120), 1)
                    )
                    session.add(visit)
                    count += 1

            if i % 30 == 0:
                session.commit()
                logger.info(f"Сгенерировано {count} посещений")

        session.commit()
        logger.info(f"Всего сгенерировано {count} посещений")
        session.close()

    def generate_trainings(self, days: int = 365):
        """Генерация тренировок"""
        session = self.db.get_session()
        count = 0
        base_date = date.today() - timedelta(days=days)

        for i in range(days):
            current_date = base_date + timedelta(days=i)
            # 3-10 тренировок в день
            for _ in range(random.randint(3, 10)):
                training = Training(
                    training_date=current_date,
                    trainer_id=random.randint(1, 10),
                    training_type=random.choice(self.training_types),
                    participants_count=random.randint(3, 25),
                    duration_minutes=random.choice([30, 45, 60, 90]),
                    rating=round(random.uniform(3.0, 5.0), 1)
                )
                session.add(training)
                count += 1

            if i % 30 == 0:
                session.commit()
                logger.info(f"Сгенерировано {count} тренировок")

        session.commit()
        logger.info(f"Всего сгенерировано {count} тренировок")
        session.close()

    def generate_all(self, days: int = 365):
        """Генерация всех данных"""
        logger.info("Начинаем генерацию данных...")
        self.db.create_tables()
        self.generate_sales(days)
        self.generate_visits(days)
        self.generate_trainings(days)
        logger.info("Генерация завершена!")