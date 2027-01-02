import json

from conftest import T0
from database import Database
from paper_trading import PaperBroker
from watch import export_state, restore_state


def test_state_round_trip(db, settings, tmp_path):
    broker = PaperBroker(db, settings)
    broker.open_long("BTCUSDT", 50_000, T0, T0)
    broker.close_long("BTCUSDT", 51_000, "SELL_SIGNAL", T0 + 1)
    broker.open_long("BTCUSDT", 50_000, T0 + 2, T0 + 2)
    db.set_emergency_stop(True)
    copy = Database(tmp_path / "copy.db")
    restore_state(copy, json.loads(json.dumps(export_state(db), allow_nan=False)))
    assert copy.account() == db.account() and copy.open_trades() == db.open_trades()
    assert copy.closed_trades().equals(db.closed_trades()) and copy.emergency_stop()
