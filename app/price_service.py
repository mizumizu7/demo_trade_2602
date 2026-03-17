# 現在価格(仮)

CURRENT_PRICES = {
    "7203": 3800.0,
    # "7974": 1200.0, # 価格変更テスト
    "7974": 1300.0,
    "8591": 5500.0,
}

def get_current_price(symbol: str) -> float:
    return CURRENT_PRICES.get(symbol, 0)

