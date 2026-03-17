from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import models
from app import schemas
from app.database import get_db
from app.price_service import get_current_price


router = APIRouter(
    prefix="/oreders",
    tags=["oreders"],
)


# Postリクエストが/ordersに来た時に、下記の関数を実行する
@router.post("/")
def create_order(request: schemas.OrderRequest, db: Session = Depends(get_db)):    
    if request.side.upper() == "BUY":
        return buy_stock(request, db)
    elif request.side.upper() == "SELL":
        return sell_stock(request, db)
    else:
        return {"error": "invalid side"}


def buy_stock(request, db):
    # アカウント取得
    account = db.query(models.Account).filter(models.Account.user_id == request.user_id).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    # 現在価格取得、買合計額取得、残高チェック
    current_price = get_current_price(request.symbol)
    buy_amount = current_price * request.quantity
    if account.cash < buy_amount:
        raise HTTPException(status_code=400, detail="Insufficient funds")

    # 既存ポジション確認、ユーザIDと銘柄コードで検索して最初に一致したレコードを取得する
    position = db.query(models.Position).filter(
        models.Position.user_id == request.user_id,
        models.Position.symbol == request.symbol
    ).first()

    # 更新 or 新規
    if position:
        # 平均取得単価計算
        total_quantity = position.quantity + request.quantity # 合計数量
        position.average_price = (
            (position.average_price * position.quantity + buy_amount) / total_quantity
        )
        position.quantity = total_quantity
    else:
        position = models.Position(
            user_id       = request.user_id,
            symbol        = request.symbol,
            quantity      = request.quantity,
            average_price = current_price
        )
        db.add(position)

    # 残高減算
    account.cash -= buy_amount

    # 注文履歴更新
    order = models.Order(
        user_id=request.user_id,
        symbol=request.symbol,
        side=request.side,
        quantity=request.quantity,
        price=current_price
    )
    db.add(order)

    # 保存
    db.commit()
    # db.refresh(position) 必要かどうか不明

    return {"message": "buy completed"}


def sell_stock(request, db):
    # アカウント取得
    account = db.query(models.Account).filter(models.Account.user_id == request.user_id).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    # position取得
    position = db.query(models.Position).filter(
        models.Position.user_id == request.user_id,
        models.Position.symbol == request.symbol
    ).first()

    if position is None:
        # return {"error": "position not found"} APIはエラー形式を統一するのが重要
        raise HTTPException(status_code=404, detail="Position not found")

    # 保有株数チェック
    if position.quantity < request.quantity:
        return {"error": "not enough shares"}

    # 現在価格取得、売合計額取得
    current_price = get_current_price(request.symbol)
    sell_amount = current_price * request.quantity

    # 口座残高追加
    account.cash += sell_amount

    # 株数減らす
    position.quantity -= request.quantity

    # 0株なら削除
    if position.quantity == 0:
        db.delete(position)

    order = models.Order(
        user_id=request.user_id,
        symbol=request.symbol,
        side=request.side,
        quantity=request.quantity,
        price=current_price
    )
    db.add(order)

    db.commit()

    return {"message": "sell completed"}

