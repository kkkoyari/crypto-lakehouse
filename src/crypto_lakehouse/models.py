from decimal import Decimal

from pydantic import BaseModel, Field, model_validator


class Kline(BaseModel):
    open_time: int = Field(gt=0)
    open: Decimal = Field(gt=0)
    high: Decimal = Field(gt=0)
    low: Decimal = Field(gt=0)
    close: Decimal = Field(gt=0)
    volume: Decimal = Field(ge=0)
    close_time: int = Field(gt=0)
    quote_asset_volume: Decimal = Field(ge=0)
    number_of_trades: int = Field(ge=0)
    taker_buy_base_asset_volume: Decimal = Field(ge=0)
    taker_buy_quote_asset_volume: Decimal = Field(ge=0)
    # ignore: str   # index 11 "ignore" is not used by Binance, skipped

    @model_validator(mode="after")
    def check_consistency(self):
        if not self.low <= self.open <= self.high:
            raise ValueError(f"open {self.open} outside low {self.low} - high {self.high}")
        
        if not self.low <= self.close <= self.high:
            raise ValueError(f"close {self.close} outside low {self.low} - high {self.high}")
        
        if not self.taker_buy_base_asset_volume <= self.volume:
            raise ValueError(f"taker buy base {self.taker_buy_base_asset_volume} > volume {self.volume}")
        
        if not self.taker_buy_quote_asset_volume <= self.quote_asset_volume:
            raise ValueError(
                f"taker buy quote {self.taker_buy_quote_asset_volume} > quote volume {self.quote_asset_volume}"
            )
        
        if self.close_time - self.open_time != 59999:
            raise ValueError(f"interval {self.close_time - self.open_time} ms, expected 59999")

        return self

# data = dict(zip(Kline.model_fields, row))
# kline = Kline(**data)
