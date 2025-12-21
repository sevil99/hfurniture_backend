from pydantic import BaseModel, ConfigDict, EmailStr
from typing import List, Optional
from decimal import Decimal
from datetime import datetime


# ======================
# Категории
# ======================
class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class CategoryCreate(BaseModel):
    name: str


# ======================
# Характеристики товаров
# ======================
class ProductAttributeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    attribute_name: str
    attribute_value: str
    unit: Optional[str] = None


class ProductAttributeCreate(BaseModel):
    attribute_name: str
    attribute_value: str
    unit: Optional[str] = None


# ======================
# Товары
# ======================
class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: Optional[str] = None
    price: Decimal
    stock: int
    category_id: int
    images: Optional[List[str]] = []
    attributes: Optional[List[ProductAttributeOut]] = []


class ProductCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: Decimal
    stock: int = 0
    category_id: int
    images: Optional[List[str]] = []
    attributes: Optional[List[ProductAttributeCreate]] = []


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[Decimal] = None
    stock: Optional[int] = None
    category_id: Optional[int] = None
    images: Optional[List[str]] = None


class OrderItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_id: int
    product_id: int
    quantity: int
    price_at_purchase: Decimal


class OrderItemCreate(BaseModel):
    product_id: int
    quantity: int


# ======================
# Заказы
# ======================
class OrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    status: str
    items: List[OrderItemOut] = []


class OrderCreate(BaseModel):
    user_id: int
    items: List[OrderItemCreate]


# ======================
# Пользователи
# ======================
class UserOut(BaseModel):
    """Схема для вывода информации о пользователе"""
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: Optional[str] = None
    phone: Optional[str] = None
    name: Optional[str] = None
    surname: Optional[str] = None
    created_at: datetime


class UserCreate(BaseModel):
    """Схема для регистрации пользователя"""
    email: Optional[str] = None
    phone: Optional[str] = None
    name: Optional[str] = None
    surname: Optional[str] = None
    password: str


class UserUpdate(BaseModel):
    """Схема для обновления данных пользователя"""
    email: Optional[str] = None
    phone: Optional[str] = None
    name: Optional[str] = None
    surname: Optional[str] = None
    password: Optional[str] = None


# ======================
# Авторизация
# ======================
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: str | None = None


class UserAuth(BaseModel):
    username: str
    email: str | None = None
    full_name: str | None = None
    disabled: bool | None = None


class LoginRequest(BaseModel):
    """Схема для логина через JSON (email или phone)"""
    login: str  # Email или телефон
    password: str

# ======================
# Избранное
# ======================
class FavoriteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product: ProductOut
