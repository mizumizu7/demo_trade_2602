from pydantic import BaseModel

# APIで受け取るデータ形式、バリデーション等を行う

class UserCreate(BaseModel):
    name: str

class UserResponse(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True

class AccountResponse(BaseModel):
    user_id: int
    cash: float

    class Config:
        from_attributes = True

class DepositRequest(BaseModel):
    amount: float

# # フロント側からRequestBodyに下記のjsonを入れて送る、buyとsellをorderに統一
class OrderRequest(BaseModel):
    user_id: int
    symbol: str
    side: str # BUY or SELL
    quantity: int

class PositionResponse(BaseModel):
    user_id: int
    symbol: str # 銘柄コード
    quantity: int
    average_price: float

    class Config:
        from_attributes = True

class PnLResponse(BaseModel):
    symbol: str
    quantity: int
    average_price: float
    current_price: float
    pnl: float


class PortfolioResponse(BaseModel):
    cash: float
    positions_value: float
    total_value: float



