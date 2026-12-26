from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.db.models import Base, Order

engine = create_engine(settings.database_url, pool_pre_ping=True)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(Order).count() == 0:
            sample_orders = [
                Order(
                    order_id="ORD-1001",
                    user_id="cust_101",
                    item_name="Noise-Cancelling Headphones",
                    amount=149.99,
                    status="DELIVERED",
                    delivered_at=datetime.utcnow() - timedelta(days=5),
                ),
                Order(
                    order_id="ORD-1002",
                    user_id="cust_101",
                    item_name="USB-C Fast Charger",
                    amount=29.99,
                    status="DELIVERED",
                    delivered_at=datetime.utcnow() - timedelta(days=10),
                ),
                Order(
                    order_id="ORD-1003",
                    user_id="cust_102",
                    item_name="Mechanical Keyboard",
                    amount=110.00,
                    status="DELIVERED",
                    delivered_at=datetime.utcnow() - timedelta(days=45),
                ),
            ]
            db.add_all(sample_orders)
            db.commit()
    finally:
        db.close()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
