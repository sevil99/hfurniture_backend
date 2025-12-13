from app.database import engine, SessionLocal, Base
from app.models import Furniture

def init_db():
    # создаём таблицы
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    # если таблица не пустая — ничего не делаем
    if db.query(Furniture).count() > 0:
        print("Database already initialized")
        db.close()
        return

    items = [
        Furniture(name="Стул деревянный", category="Стул", price=2500, in_stock=10),
        Furniture(name="Обеденный стол", category="Стол", price=12000, in_stock=5),
        Furniture(name="Диван угловой", category="Диван", price=45000, in_stock=2),
        Furniture(name="Книжный шкаф", category="Шкаф", price=18000, in_stock=4),
    ]

    db.add_all(items)
    db.commit()
    db.close()

    print("Database initialized successfully")

if __name__ == "__main__":
    init_db()
