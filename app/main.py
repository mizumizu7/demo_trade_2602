from fastapi import FastAPI
from app.database import engine, Base
from app.routers import users, accounts, orders, portfolio


app = FastAPI()

# まだ存在しないテーブルを作成する処理、毎回実行しても安全、
# しかし中〜大規模アプリではあまり使われない(変更を管理できないため？)、実務ではAlembicを使うことが多い?
Base.metadata.create_all(bind=engine)

app.include_router(users.router)
app.include_router(accounts.router)
app.include_router(orders.router)
app.include_router(portfolio.router)

@app.get("/")
def root():
    return {"message": "DB ready"}

