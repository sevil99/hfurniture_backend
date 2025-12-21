from app.database import engine, SessionLocal, Base
from app.models import Category, Product, User, Order, OrderItem, ProductAttribute, Favorite
from app.auth import get_password_hash


def init_db():
    """
    Инициализация базы данных с тестовыми данными
    Создает категории, продукты, тестового пользователя и пример заказа
    """
    # 1 Создаём все таблицы
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    # 2 Проверяем, инициализирована ли БД
    if db.query(Category).count() > 0:
        print("⚠ Database already initialized")
        print("  Если хотите пересоздать БД, удалите файл furniture.db")
        db.close()
        return

    # 3 Категории
    print("Creating categories...")
    categories = [
        Category(name="Стулья"),
        Category(name="Столы"),
        Category(name="Диваны"),
        Category(name="Шкафы"),
    ]
    db.add_all(categories)
    db.commit()
    print(f"  ✓ Created {len(categories)} categories")

    # Удобно получить категории по имени
    category_map = {c.name: c for c in db.query(Category).all()}

    # 4 Товары
    print("Creating products...")
    products = [
        Product(
            name="Стул деревянный",
            description="Классический деревянный стул",
            price=2500,
            stock=10,
            category_id=category_map["Стулья"].id,
            images=["https://example.com/images/chair1.jpg", "https://example.com/images/chair1_2.jpg"]
        ),
        Product(
            name="Обеденный стол",
            description="Большой стол из массива",
            price=12000,
            stock=5,
            category_id=category_map["Столы"].id,
            images=["https://example.com/images/table1.jpg"]
        ),
        Product(
            name="Диван угловой",
            description="Мягкий угловой диван",
            price=45000,
            stock=2,
            category_id=category_map["Диваны"].id,
            images=["https://example.com/images/sofa1.jpg", "https://example.com/images/sofa1_2.jpg"]
        ),
        Product(
            name="Книжный шкаф",
            description="Шкаф для книг",
            price=18000,
            stock=4,
            category_id=category_map["Шкафы"].id,
            images=["https://example.com/images/bookcase1.jpg"]
        ),
    ]
    db.add_all(products)
    db.commit()
    print(f"  ✓ Created {len(products)} products")
    
    # 4.1 Добавляем характеристики для товаров
    print("Creating product attributes...")
    attributes = [
        # Характеристики для стула
        ProductAttribute(product_id=products[0].id, attribute_name="Высота", attribute_value="90", unit="см"),
        ProductAttribute(product_id=products[0].id, attribute_name="Ширина", attribute_value="45", unit="см"),
        ProductAttribute(product_id=products[0].id, attribute_name="Материал", attribute_value="Дерево"),
        ProductAttribute(product_id=products[0].id, attribute_name="Цвет", attribute_value="Коричневый"),
        
        # Характеристики для стола
        ProductAttribute(product_id=products[1].id, attribute_name="Длина", attribute_value="180", unit="см"),
        ProductAttribute(product_id=products[1].id, attribute_name="Ширина", attribute_value="90", unit="см"),
        ProductAttribute(product_id=products[1].id, attribute_name="Высота", attribute_value="75", unit="см"),
        ProductAttribute(product_id=products[1].id, attribute_name="Материал", attribute_value="Массив дуба"),
        ProductAttribute(product_id=products[1].id, attribute_name="Цвет", attribute_value="Натуральный"),
        
        # Характеристики для дивана
        ProductAttribute(product_id=products[2].id, attribute_name="Длина", attribute_value="250", unit="см"),
        ProductAttribute(product_id=products[2].id, attribute_name="Глубина", attribute_value="150", unit="см"),
        ProductAttribute(product_id=products[2].id, attribute_name="Высота", attribute_value="85", unit="см"),
        ProductAttribute(product_id=products[2].id, attribute_name="Материал обивки", attribute_value="Ткань"),
        ProductAttribute(product_id=products[2].id, attribute_name="Цвет", attribute_value="Серый"),
        
        # Характеристики для шкафа
        ProductAttribute(product_id=products[3].id, attribute_name="Высота", attribute_value="200", unit="см"),
        ProductAttribute(product_id=products[3].id, attribute_name="Ширина", attribute_value="120", unit="см"),
        ProductAttribute(product_id=products[3].id, attribute_name="Глубина", attribute_value="40", unit="см"),
        ProductAttribute(product_id=products[3].id, attribute_name="Материал", attribute_value="ДСП"),
        ProductAttribute(product_id=products[3].id, attribute_name="Цвет", attribute_value="Белый"),
    ]
    db.add_all(attributes)
    db.commit()
    print(f"  ✓ Created {len(attributes)} product attributes")

    # 5 Тестовые пользователи с правильно захешированными паролями
    print("Creating test users...")
    
    # Проверяем, нет ли уже пользователей
    existing_user = db.query(User).filter(User.email == "test@example.com").first()
    if not existing_user:
        user = User(
            email="test@example.com",
            phone="+79001234567",
            name="Иван",
            surname="Иванов",
            password_hash=get_password_hash("password123") 
        )
        db.add(user)
        db.commit()
        print(f"  ✓ Created user: {user.email} (password: password123)")
    else:
        user = existing_user
        print(f"  ✓ User already exists: {user.email}")
    
    # Создаем дополнительного пользователя
    admin_user = db.query(User).filter(User.email == "admin@example.com").first()
    if not admin_user:
        admin_user = User(
            email="admin@example.com",
            phone="+79009876543",
            name="Петр",
            surname="Петров",
            password_hash=get_password_hash("admin123")
        )
        db.add(admin_user)
        db.commit()
        print(f"  ✓ Created admin: {admin_user.email} (password: admin123)")
    
    # Создаем пользователя только с телефоном
    phone_user = db.query(User).filter(User.phone == "+79111234567").first()
    if not phone_user:
        phone_user = User(
            phone="+79111234567",
            name="Мария",
            surname="Сидорова",
            password_hash=get_password_hash("phone123")
        )
        db.add(phone_user)
        db.commit()
        print(f"  ✓ Created phone user: {phone_user.phone} (password: phone123)")

    # 6 Заказ
    print("Creating sample order...")
    order = Order(
        user_id=user.id,
        status="new"
    )
    db.add(order)
    db.commit()

    # 7 Позиции заказа
    order_items = [
        OrderItem(
            order_id=order.id,
            product_id=products[0].id,
            quantity=2,
            price_at_purchase=products[0].price
        ),
        OrderItem(
            order_id=order.id,
            product_id=products[1].id,
            quantity=1,
            price_at_purchase=products[1].price
        ),
    ]
    db.add_all(order_items)
    db.commit()
    print(f"  ✓ Created sample order with {len(order_items)} items")

    # 8 Избранное 
    print("Creating favorites...")

    existing_favorite = db.query(Favorite).first()
    if not existing_favorite:
        favorites = [
            Favorite(user_id=user.id, product_id=products[0].id),
            Favorite(user_id=user.id, product_id=products[2].id),
        ]
        db.add_all(favorites)
        db.commit()
        print(f"  ✓ Created {len(favorites)} favorite items")
    else:
        print("  ✓ Favorites already exist")

    db.close()
    print("\n" + "=" * 60)
    print("✓ Database initialized successfully!")
    print("=" * 60)
    print("\nТестовые пользователи:")
    print("  1. Email: test@example.com / Phone: +79001234567")
    print("     Password: password123")
    print("\n  2. Email: admin@example.com / Phone: +79009876543")
    print("     Password: admin123")
    print("\n  3. Phone only: +79111234567")
    print("     Password: phone123")
    print("\nДля запуска сервера:")
    print("  uvicorn app.main:app --reload")
    print("\nДля авторизации используйте эндпоинт:")
    print("  POST /login")
    print('  Body: {"login": "test@example.com", "password": "password123"}')
    print('  или:  {"login": "+79001234567", "password": "password123"}')
    print("\nНовые возможности:")
    print("  - Регистрация по email или телефону")
    print("  - Продукты с изображениями и характеристиками")
    print("  - Фильтрация продуктов: GET /products/filter?category_id=1&min_price=1000")
    print("  - Поиск продуктов: GET /products/search?q=стул")
    print("=" * 60)

if __name__ == "__main__":
    init_db()

