from importlib.metadata import version
from nautilus_trader.backtest.engine import BacktestEngine
from nautilus_trader.adapters.binance import BINANCE
assert version('nautilus_trader') == '1.231.0'
print('Nautilus', version('nautilus_trader'), 'imports OK', BINANCE)
