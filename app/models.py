from sqlalchemy import Column, Integer, String, ForeignKey, Numeric, DateTime, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .database import Base

# ======================
# Категории товаров
# ======================
class Category(Base):
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False, unique=True)

    products = relationship("Product", back_populates="category")


# ======================
# Товары (мебель)
# ======================
class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(String)
    price = Column(Numeric(10, 2), nullable=False)
    stock = Column(Integer, default=0)
    images = Column(JSON, default=list)  # Массив ссылок на картинки ["url1", "url2", ...]

    category_id = Column(Integer, ForeignKey("categories.id"), nullable=False)

    category = relationship("Category", back_populates="products")
    order_items = relationship("OrderItem", back_populates="product")
    attributes = relationship("ProductAttribute", back_populates="product", cascade="all, delete-orphan")


# ======================
# Пользователи
# ======================
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    email = Column(String, nullable=True, unique=True)  # Необязательное, если регистрация по телефону
    phone = Column(String, nullable=True, unique=True)  # Для регистрации по телефону
    name = Column(String, nullable=True)  # Имя
    surname = Column(String, nullable=True)  # Фамилия
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime, server_default=func.now())

    orders = relationship("Order", back_populates="user")


# ======================
# Заказы
# ======================
class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(String, default="new")
    created_at = Column(DateTime, server_default=func.now())

    user = relationship("User", back_populates="orders")
    items = relationship(
        "OrderItem",
        back_populates="order",
        cascade="all, delete"
    )


# ======================
# Позиции заказа
# ======================
class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    quantity = Column(Integer, nullable=False)
    price_at_purchase = Column(Numeric(10, 2), nullable=False)

    order = relationship("Order", back_populates="items")
    product = relationship("Product", back_populates="order_items")


# ======================
# Характеристики товаров (фильтры)
# ======================
class ProductAttribute(Base):
    """
    Таблица для хранения характеристик товаров (ширина, высота, цвет и т.д.)
    Гибкая структура: key-value для любых атрибутов
    """
    __tablename__ = "product_attributes"

    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)
    
    # Название характеристики (например: "Ширина", "Высота", "Цвет", "Материал")
    attribute_name = Column(String, nullable=False)
    
    # Значение характеристики (например: "120", "80", "Белый", "Дерево")
    attribute_value = Column(String, nullable=False)
    
    # Единица измерения (опционально: "см", "кг", и т.д.)
    unit = Column(String, nullable=True)

    product = relationship("Product", back_populates="attributes")

# ======================
# Избранное
# ======================
class Favorite(Base):
    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False)

    user = relationship("User")
    product = relationship("Product")
