from app.database import engine, SessionLocal, Base
from app.models import Category, Product, User, Order, OrderItem


def init_db():
    # 1 Создаём все таблицы
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    # 2 Проверяем, инициализирована ли БД
    if db.query(Category).count() > 0:
        print("Database already initialized")
        db.close()
        return

    # 3 Категории
    categories = [
        Category(name="Стулья"),
        Category(name="Столы"),
        Category(name="Диваны"),
        Category(name="Шкафы"),
    ]
    db.add_all(categories)
    db.commit()

    # Удобно получить категории по имени
    category_map = {c.name: c for c in db.query(Category).all()}

    # 4 Товары
    products = [
        Product(
            name="Стул деревянный",
            description="Классический деревянный стул",
            price=2500,
            stock=10,
            category_id=category_map["Стулья"].id
        ),
        Product(
            name="Обеденный стол",
            description="Большой стол из массива",
            price=12000,
            stock=5,
            category_id=category_map["Столы"].id
        ),
        Product(
            name="Диван угловой",
            description="Мягкий угловой диван",
            price=45000,
            stock=2,
            category_id=category_map["Диваны"].id
        ),
        Product(
            name="Книжный шкаф",
            description="Шкаф для книг",
            price=18000,
            stock=4,
            category_id=category_map["Шкафы"].id
        ),
    ]
    db.add_all(products)
    db.commit()

    # 5 Пользователь
    user = User(
        email="test@example.com",
        password_hash="hashed_password_example"
    )
    db.add(user)
    db.commit()

    # 6 Заказ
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

    db.close()
    print("Database initialized successfully")


if __name__ == "__main__":
    init_db()

