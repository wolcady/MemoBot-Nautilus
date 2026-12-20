from decimal import Decimal
import json
import math
import pandas as pd
from nautilus_trader.backtest.engine import BacktestEngine
from nautilus_trader.config import BacktestEngineConfig, LoggingConfig
from nautilus_trader.examples.strategies.ema_cross import EMACross, EMACrossConfig
from nautilus_trader.model.currencies import ETH, USDT
from nautilus_trader.model.data import BarType
from nautilus_trader.model.enums import AccountType, OmsType
from nautilus_trader.model.objects import Money
from nautilus_trader.persistence.wranglers import BarDataWrangler
from nautilus_trader.test_kit.providers import TestInstrumentProvider

instrument = TestInstrumentProvider.ethusdt_binance()
venue = instrument.id.venue
bar_type = BarType.from_str(f"{instrument.id}-1-MINUTE-LAST-EXTERNAL")
prices = [round(2000 + 100 * math.sin(i / 15), 2) for i in range(300)]
frame = pd.DataFrame({
    "open": prices, "high": [p + 2 for p in prices],
    "low": [p - 2 for p in prices], "close": prices,
    "volume": [100.0] * len(prices),
}, index=pd.date_range("2026-01-01", periods=len(prices), freq="min", tz="UTC"))
engine = BacktestEngine(config=BacktestEngineConfig(logging=LoggingConfig(bypass_logging=True)))
try:
    engine.add_venue(venue=venue, oms_type=OmsType.NETTING,
                     account_type=AccountType.CASH, base_currency=None,
                     starting_balances=[Money(100000, USDT), Money(10, ETH)],
                     bar_execution=True)
    engine.add_instrument(instrument)
    bars = BarDataWrangler(bar_type, instrument).process(frame)
    assert len(bars) == 300
    engine.add_data(bars)
    engine.add_strategy(EMACross(config=EMACrossConfig(
        instrument_id=instrument.id, bar_type=bar_type, trade_size=Decimal("0.10"),
        fast_ema_period=5, slow_ema_period=20, request_bars=False,
        subscribe_trade_ticks=False, close_positions_on_stop=False)))
    engine.run()
    fills = engine.trader.generate_order_fills_report()
    account = engine.trader.generate_account_report(venue)
    positions = engine.trader.generate_positions_report()
    assert len(fills) > 0, "No simulated fills"
    assert len(account) > 0, "No account report"
    assert len(positions) > 0, "No positions report"
    result = {"synthetic": True, "market": "spot simulation", "bars": len(bars),
              "fills": len(fills), "account_rows": len(account), "position_rows": len(positions)}
    print(json.dumps(result, indent=2))
    with open("backtest-smoke.json", "w") as out:
        json.dump(result, out, indent=2)
finally:
    engine.dispose()
