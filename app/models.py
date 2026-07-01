from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey
from sqlalchemy.crm import relationship, declarative_base
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)


class Product(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    serial_nuber = Column(String, index=True, nullable=False)
    name = Column(String, nullable=False)
    check_code = Column(String, nullable=True)
    asin = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Invoice(Base):
   __tablename__ = "invoices"
   id = Column(Integer, primary_key=True)
   user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
   product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
   purchase_date = Column(DateTime, nullable=False)
   price = Column(Float, nullable=False)
   currency = Column(String(3), default="USD")
   notes = Column(Text, nullable=True)
   pdf_path = Column(String, nullable=True)


class  PriceHistory(Base):
    __tablename__ = "price_history"
    id = Column(Integer, primary_key=True)
    property_name = Column(String, index=True, nullable=False)
    date = Column(DateTime, nullable=False)
    msrp = Column(Float, nullable=True)
    retail = Column(Float, nullable=True)
    source = Column(String, nullable=True)



class EmailLog(Base):
    __tablename__ = "email_log"
    id = Column(Integer, primary_key=True)
    user_id = Column(Intereger, ForeignKey("users.id"), nullable=False)
    uid = Column(String, unique=True)
    subject = Column(String)
    from_addr = Column(String) # Исправлено DateTime -> String (от кого письмо - это текст)
    received_at = Column(DateTime) # Добавлено!
    processed = Column(Boolean, default=False)
    body = Column(Text)



class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    gpu_info = Column(Text, nullable=True)   