from sqlalchemy import Column, Integer, String, Float, DateTime, Date, ForeignKey, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class Sale(Base):
    """Таблица продаж"""
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sale_date = Column(Date, nullable=False, index=True)
    category = Column(String(50), nullable=False, index=True)
    region = Column(String(50), nullable=False, index=True)
    product_name = Column(String(100), nullable=False)
    quantity = Column(Integer, nullable=False)
    price = Column(Float, nullable=False)
    revenue = Column(Float, nullable=False)
    manager_id = Column(Integer, nullable=False, index=True)
    client_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.now)


class Visit(Base):
    """Таблица посещаемости"""
    __tablename__ = "visits"

    id = Column(Integer, primary_key=True, autoincrement=True)
    visit_date = Column(Date, nullable=False, index=True)
    region = Column(String(50), nullable=False, index=True)
    location = Column(String(100), nullable=False)
    visitor_count = Column(Integer, nullable=False)
    avg_duration_minutes = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.now)


class Training(Base):
    """Таблица тренировок (для спортивной сферы)"""
    __tablename__ = "trainings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    training_date = Column(Date, nullable=False, index=True)
    trainer_id = Column(Integer, nullable=False, index=True)
    training_type = Column(String(50), nullable=False)
    participants_count = Column(Integer, nullable=False)
    duration_minutes = Column(Integer, nullable=False)
    rating = Column(Float, nullable=True)
    created_at = Column(DateTime, default=datetime.now)