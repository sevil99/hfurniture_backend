from datetime import timedelta
from typing import List, Optional
from typing_extensions import Annotated

from fastapi import Depends, HTTPException, status

from app.auth import ACCESS_TOKEN_EXPIRE_MINUTES, authenticate_user, create_access_token, get_current_active_user, get_password_hash, verify_password
from app.database import DbDependency
from app.schemas import (
    CategoryOut,
    CategoryCreate,
    ProductOut,
    ProductCreate,
    ProductUpdate,
    OrderOut,
    OrderCreate,
    UserOut,
    UserCreate,
    Token,
    LoginRequest,
)
from .main import app
from .models import Category, Product, Order, OrderItem, User,  Favorite

from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database import get_db


@app.get("/")
def root():
    return {
        "status": "ok",
        "hint": "Hello world!"
    }

@app.post("/orders", response_model=OrderOut)
def create_order(order: OrderCreate, db: DbDependency):
    
    # Проверяем существование пользователя
    user = db.query(User).filter(User.id == order.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Проверяем, что есть хотя бы одна позиция в заказе
    if not order.items or len(order.items) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order must contain at least one item"
        )
    
    # Создаем заказ
    new_order = Order(
        user_id=order.user_id,
        status="new"
    )
    db.add(new_order)
    db.flush()  # Получаем ID заказа без коммита
    
    # Добавляем позиции заказа
    for item in order.items:
        # Проверяем существование товара
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product:
            db.rollback()
            raise HTTPException(
                status_code=404, 
                detail=f"Product with id {item.product_id} not found"
            )
        
        # Проверяем достаточность остатков
        if product.stock < item.quantity:
            db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Not enough stock for product '{product.name}'. Available: {product.stock}, requested: {item.quantity}"
            )
        
        # Создаем позицию заказа с ценой на момент покупки
        order_item = OrderItem(
            order_id=new_order.id,
            product_id=item.product_id,
            quantity=item.quantity,
            price_at_purchase=product.price
        )
        db.add(order_item)
        
        # Уменьшаем остаток товара на складе
        product.stock -= item.quantity
    
    # Сохраняем все изменения
    db.commit()
    db.refresh(new_order)
    
    return new_order


@app.get("/categories", response_model=List[CategoryOut])
def get_categories(db: DbDependency):
    return db.query(Category).order_by(Category.id).all()


@app.post("/categories", response_model=CategoryOut)
def create_category(category: CategoryCreate, db: DbDependency):
    """Создать новую категорию"""
    
    # Проверяем, что категория с таким названием не существует
    existing_category = db.query(Category).filter(Category.name == category.name).first()
    if existing_category:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Category with name '{category.name}' already exists"
        )
    
    # Создаем новую категорию
    new_category = Category(name=category.name)
    db.add(new_category)
    db.commit()
    db.refresh(new_category)
    
    return new_category


# Получение продуктов по категории
@app.get("/categories/{category_id}", response_model=List[ProductOut])
def get_category_products(category_id: int, db: DbDependency):
    category = db.query(Category).filter(Category.id == category_id).first()
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    
    products = db.query(Product).filter(Product.category_id == category_id).order_by(Product.id).all()
    return products


@app.get("/products/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: DbDependency):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.get("/orders/{order_id}", response_model=OrderOut)
def get_order(order_id: int, db: DbDependency):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    # Подтягиваем items (если lazy загрузка)
    _ = order.items
    return order


@app.get("/users/{user_id}/orders", response_model=List[OrderOut])
def get_user_orders(user_id: int, db: DbDependency):
    """Получить все заказы пользователя"""
    
    # Проверяем существование пользователя
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Получаем все заказы пользователя
    orders = db.query(Order).filter(Order.user_id == user_id).order_by(Order.created_at.desc()).all()
    return orders


# ============== Регистрация и авторизация ==============

@app.post("/register", response_model=UserOut)
def register_user(user_data: UserCreate, db: DbDependency):
    """Регистрация нового пользователя (по email или телефону)"""
    
    # Проверяем что указан хотя бы email или телефон
    if not user_data.email and not user_data.phone:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Either email or phone must be provided"
        )
    
    # Проверяем, что пользователь с таким email не существует
    if user_data.email:
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this email already exists"
            )
    
    # Проверяем, что пользователь с таким телефоном не существует
    if user_data.phone:
        existing_user = db.query(User).filter(User.phone == user_data.phone).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="User with this phone already exists"
            )
    
    # Создаем нового пользователя
    hashed_password = get_password_hash(user_data.password)
    new_user = User(
        email=user_data.email,
        phone=user_data.phone,
        name=user_data.name,
        surname=user_data.surname,
        password_hash=hashed_password
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return new_user


@app.post("/login", response_model=Token)
async def login_with_json(
    credentials: LoginRequest,
    db: DbDependency
) -> Token:
    """Авторизация пользователя (по email или телефону)"""
    user = authenticate_user(db, credentials.login, credentials.password)
    print(f"Login attempt - login: {credentials.login}")
    print(f"Authenticated user: {user}")
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect login or password",
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    # В токен записываем email или phone (что есть у пользователя)
    login_identifier = user.email if user.email else user.phone
    access_token = create_access_token(
        data={"sub": login_identifier}, expires_delta=access_token_expires
    )
    return Token(access_token=access_token, token_type="bearer")


# ============== Управление продуктами ==============

@app.post("/products", response_model=ProductOut)
def create_product(product: ProductCreate, db: DbDependency):
    """Создать новый продукт с характеристиками"""
    from app.models import ProductAttribute
    
    # Создаем продукт
    new_product = Product(
        name=product.name,
        description=product.description,
        price=product.price,
        stock=product.stock,
        category_id=product.category_id,
        images=product.images or []
    )
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    
    # Добавляем характеристики если есть
    if product.attributes:
        for attr in product.attributes:
            new_attr = ProductAttribute(
                product_id=new_product.id,
                attribute_name=attr.attribute_name,
                attribute_value=attr.attribute_value,
                unit=attr.unit
            )
            db.add(new_attr)
        db.commit()
        db.refresh(new_product)
    
    return new_product


@app.get("/products/{product_id}/full", response_model=ProductOut)
def get_product_with_attributes(product_id: int, db: DbDependency):
    """Получить продукт со всеми характеристиками"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@app.put("/products/{product_id}", response_model=ProductOut)
def update_product(product_id: int, product_update: ProductUpdate, db: DbDependency):
    """Обновить продукт"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    # Обновляем только переданные поля
    if product_update.name is not None:
        product.name = product_update.name
    if product_update.description is not None:
        product.description = product_update.description
    if product_update.price is not None:
        product.price = product_update.price
    if product_update.stock is not None:
        product.stock = product_update.stock
    if product_update.category_id is not None:
        product.category_id = product_update.category_id
    if product_update.images is not None:
        product.images = product_update.images
    
    db.commit()
    db.refresh(product)
    return product


@app.delete("/products/{product_id}")
def delete_product(product_id: int, db: DbDependency):
    """Удалить продукт"""
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    
    db.delete(product)
    db.commit()
    return {"message": "Product deleted successfully"}


# ============== Фильтрация продуктов ==============

@app.get("/products/filter", response_model=List[ProductOut])
def filter_products(
    db: DbDependency,
    category_id: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    attribute_name: Optional[str] = None,
    attribute_value: Optional[str] = None,
):
    """
    Фильтрация продуктов по различным параметрам
    - category_id: фильтр по категории
    - min_price, max_price: ценовой диапазон
    - attribute_name, attribute_value: фильтр по характеристикам
    """
    from app.models import ProductAttribute
    
    query = db.query(Product)
    
    # Фильтр по категории
    if category_id:
        query = query.filter(Product.category_id == category_id)
    
    # Фильтр по цене
    if min_price:
        query = query.filter(Product.price >= min_price)
    if max_price:
        query = query.filter(Product.price <= max_price)
    
    # Фильтр по характеристикам
    if attribute_name and attribute_value:
        query = query.join(ProductAttribute).filter(
            ProductAttribute.attribute_name == attribute_name,
            ProductAttribute.attribute_value == attribute_value
        )
    
    products = query.order_by(Product.id).all()
    return products


@app.get("/products/search", response_model=List[ProductOut])
def search_products(
    db: DbDependency,
    q: str,
):
    """Поиск продуктов по названию или описанию"""
    products = db.query(Product).filter(
        (Product.name.ilike(f"%{q}%")) | (Product.description.ilike(f"%{q}%"))
    ).all()
    return products

@app.post("/favorites/{product_id}", response_model=dict)
def add_to_favorites(
    product_id: int,
    db: DbDependency,
    current_user=Depends(get_current_active_user),
):
    # Проверяем товар
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    # Проверяем, не добавлен ли уже
    existing = db.query(Favorite).filter(
        Favorite.user_id == current_user.id,
        Favorite.product_id == product_id
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Already in favorites")

    favorite = Favorite(
        user_id=current_user.id,
        product_id=product_id
    )

    db.add(favorite)
    db.commit()

    return {"message": "Added to favorites"}

@app.get("/favorites", response_model=list[ProductOut])
def get_favorites(
    db: DbDependency,
    current_user=Depends(get_current_active_user),
):
    favorites = (
        db.query(Product)
        .join(Favorite, Favorite.product_id == Product.id)
        .filter(Favorite.user_id == current_user.id)
        .all()
    )

    return favorites

@app.delete("/favorites/{product_id}")
def remove_from_favorites(
    product_id: int,
    db: DbDependency,
    current_user=Depends(get_current_active_user),
):
    favorite = db.query(Favorite).filter(
        Favorite.user_id == current_user.id,
        Favorite.product_id == product_id
    ).first()

    if not favorite:
        raise HTTPException(status_code=404, detail="Not in favorites")

    db.delete(favorite)
    db.commit()

    return {"message": "Removed from favorites"}

@app.post("/token")
def login_for_access_token(
    db: DbDependency,
    form_data: OAuth2PasswordRequestForm = Depends(),
):
    user = db.query(User).filter(
        (User.email == form_data.username) |
        (User.phone == form_data.username)
    ).first()

    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
        )

    login_identifier = user.email if user.email else user.phone
    access_token = create_access_token({"sub": login_identifier})


    return {
        "access_token": access_token,
        "token_type": "bearer"
    }