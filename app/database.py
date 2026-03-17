from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, Session

DATABASE_URL = "sqlite:///./app/trade.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} # sqlite特有の同一スレッドのみ使用という制限を解除するための設定
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# pythonのclassをそのままDBのテーブルとして扱う。Baseを継承してテーブル（class）を作成する
Base = declarative_base()
