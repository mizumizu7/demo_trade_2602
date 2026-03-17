from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from datetime import datetime
from app.database import Base
from sqlalchemy import Numeric # 将来的には、より厳密に誤差がないようにする

# DBの設計図
# idは自動で生成されたものが入るインクリメント
class User(Base):
    __tablename__ = "users"

    id   = Column(Integer, primary_key=True, index=True)
    name = Column(String)

class Account(Base):
    __tablename__ = "accounts"

    id      = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    cash    = Column(Float, default=1000000)
    # cash    = Column(Numeric(12, 2), default=1000000) # いずれ使う

class Position(Base):
    __tablename__ = "positions"

    id            = Column(Integer, primary_key=True, index=True)
    user_id       = Column(Integer, ForeignKey("users.id"))
    symbol        = Column(String, index=True)
    quantity      = Column(Integer, default=0)
    average_price = Column(Float)

class Order(Base):
    __tablename__ = "orders"

    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, ForeignKey("users.id"), index=True)
    symbol     = Column(String, index=True)
    side       = Column(String)  # BUY or SELL
    quantity   = Column(Integer, default=0)
    price      = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
