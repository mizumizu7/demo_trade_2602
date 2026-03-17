from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import models
from app import schemas
from app.database import get_db
from app.price_service import get_current_price


router = APIRouter(
    prefix="/portfolio",
    tags=["portfolio"],
)


@router.get("/{user_id}", response_model=schemas.PortfolioResponse)
def get_portfolio(user_id: int, db: Session = Depends(get_db)):
    account = db.query(models.Account).filter(models.Account.user_id == user_id).first()
    if not account:
        raise HTTPException(status_code=404, detail="Account not found")
    
    positions = db.query(models.Position).filter(models.Position.user_id == user_id).all()

    positions_value = 0
    for pos in positions:
        current_price = get_current_price(pos.symbol)

        # 現在の価格 x 保有数で、現在の評価額を出す。損益率はここではいらない。
        positions_value += current_price * pos.quantity

    total_value = account.cash + positions_value

    return {
        "cash" : account.cash,
        "positions_value" : positions_value,
        "total_value" : total_value,
    }


# schemas.pyで設定した型、response_modelでlist型指定
@router.get("/positions/{user_id}", response_model=list[schemas.PositionResponse])
def get_positions(user_id: int, db: Session = Depends(get_db)):
    # ③ 既存ポジション確認 sql文の代わりテープルを見ている
    positions = db.query(models.Position).filter(models.Position.user_id == user_id).all()

    return positions


@router.get("/pnl/{user_id}", response_model=list[schemas.PnLResponse])
def get_pnls(user_id: int, db: Session = Depends(get_db)):
    # TODO: 取得平均単価の表示丸める
    positions = db.query(models.Position).filter(models.Position.user_id == user_id).all()

    results = []

    for pos in positions:
        current_price = get_current_price(pos.symbol)

        pnl = (current_price - pos.average_price) * pos.quantity

        results.append({
            "symbol": pos.symbol,
            "quantity": pos.quantity,
            "average_price": pos.average_price,
            "current_price": current_price,
            "pnl": pnl
        })
    
    return results

