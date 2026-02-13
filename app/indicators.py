"""Technical indicators: EMA, mid prices, MACD."""


def get_ema(prices: list[float], period: int) -> list[float]:
    if len(prices) < period:
        raise ValueError("Not enough prices provided")
    multiplier = 2.0 / (period + 1)
    sma = sum(prices[:period]) / period
    emas = [sma]
    for i in range(period, len(prices)):
        ema = emas[-1] * (1 - multiplier) + prices[i] * multiplier
        emas.append(ema)
    return emas


def get_mid_prices(candlesticks: list[dict]) -> list[float]:
    """Candlestick: {open, close} or similar."""
    return [
        round((float(c["open"]) + float(c["close"])) / 2, 3)
        for c in candlesticks
    ]


def get_macd(prices: list[float]) -> list[float]:
    ema26 = get_ema(prices, 26)
    ema12 = get_ema(prices, 12)
    ema12 = ema12[-len(ema26) :]
    return [ema12[i] - ema26[i] for i in range(len(ema26))]
