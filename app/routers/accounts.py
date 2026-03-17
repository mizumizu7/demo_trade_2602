from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import models
from app import schemas
from app.database import get_db


router = APIRouter(
    prefix="/accounts",
    tags=["accounts"],
)


@router.get("/{user_id}", response_model=schemas.AccountResponse)
def get_account(user_id: int, db: Session = Depends(get_db)):
    # アカウント詳細情報取得
    account = db.query(models.Account).filter(models.Account.user_id == user_id).first()

    if account is None:
        raise HTTPException(status_code=404, detail="Account not found")
        # return {"error": "account not found"} この書き方だとよくない

    return account


# 入金
@router.post("/deposit/{user_id}")
def deposit(user_id: int, request: schemas.DepositRequest, db: Session = Depends(get_db)):

    account = db.query(models.Account).filter(models.Account.user_id == user_id).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    account.cash += request.amount

    db.commit()
    # db.refresh(account) # DB側で値が変わる場合に使う、一旦不要

    return {
        "user_id": user_id,
        "new_balance": account.cash
    }

