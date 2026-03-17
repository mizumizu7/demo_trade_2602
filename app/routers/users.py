from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import models
from app import schemas
from app.database import get_db


router = APIRouter(
    prefix="/users",
    tags=["users"],
)


# @app.post("/users")
@router.post("/")
def create_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    # users テーブルに追加
    new_user = models.User(name=user.name)
    db.add(new_user)

    db.flush() # insert実行されnew_userのIDが取得される

    # account 自動作成（初期資金100万円）
    account = models.Account(
        user_id=new_user.id,
        cash=1000000
    )

    db.add(account)
    db.commit() # コミットは1回だけにする

    return {
        "user_id": new_user.id,
        "name": new_user.name,
        "cash": account.cash
    }


@router.get("/", response_model=list[schemas.UserResponse])
def get_users(db: Session = Depends(get_db)):
    users = db.query(models.User).all()
    return users

