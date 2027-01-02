"""Bulutdagi soatlik kuzatuv: bitta tekshiruv, qisqa hisobot va holat nusxasi.

    python watch.py

Baza yo'qolgan bo'lsa, demo hisob `cloud_state.json` dan tiklanadi (shamlar qayta
yuklanadi). Nusxa savdo ochilganda/yopilganda va kuniga bir marta yangilanadi.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import main as bot
from config import BASE_DIR, ASSETS, asset_name, coin, load_settings
from database import Database, now_ms

STATE_FILE = BASE_DIR / "cloud_state.json"
TABLES = ("account", "trades", "signals", "equity", "state")
DAY_MS = 86_400_000


def export_state(db: Database) -> dict:
    tables = {t: db._frame(f"SELECT * FROM {t}").to_dict("records") for t in TABLES}
    # Shamlar nusxaga kirmaydi, shuning uchun ularning holati ham saqlanmaydi
    tables["state"] = [r for r in tables["state"] if not r["key"].startswith("history_floor")]
    for rows in tables.values():
        for row in rows:
            row.update({k: None for k, v in row.items() if v != v})  # NaN -> NULL
    return {"saved_at": now_ms(), **tables}


def restore_state(db: Database, saved: dict) -> None:
    with db.transaction() as conn:
        for table in TABLES:
            conn.execute(f"DELETE FROM {table}")
            for row in saved[table]:
                columns = ", ".join(row)
                marks = ", ".join("?" * len(row))
                conn.execute(f"INSERT INTO {table} ({columns}) VALUES ({marks})", tuple(row.values()))


def trade_key(rows: list[dict]) -> list[tuple]:
    return [(r["id"], r["status"]) for r in rows]


def main(state_file: Path = STATE_FILE) -> int:
    settings = load_settings()
    saved = json.loads(state_file.read_text(encoding="utf-8")) if state_file.exists() else None
    missing = not settings.db_path.exists()
    db = Database(settings.db_path)
    if missing and saved:
        restore_state(db, saved)
        print("Demo hisob nusxadan tiklandi")

    code = bot.main(["--once"])
    current = export_state(db)
    changed = saved is None or trade_key(saved["trades"]) != trade_key(current["trades"])
    if code == 0 and (changed or now_ms() - saved["saved_at"] > DAY_MS):
        state_file.write_text(json.dumps(current, indent=1) + "\n", encoding="utf-8")
        print("SAQLASH_KERAK")

    prices, trades = db.prices(), db.open_trades()
    equity = db.account()["cash"] + sum(t["quantity"] * prices.get(t["symbol"], t["entry_price"]) for t in trades)
    print(f"NATIJA kod={code} xavfsiz_holat={db.get_state('safe_mode') or 0} savdo_ozgardi={int(changed and bool(saved))}")
    print(f"Balans {equity:,.2f} | Ochiq pozitsiyalar: {len(trades)} | Yopilgan savdolar: {len(db.closed_trades())}")
    for t in trades:
        print(f"  {asset_name(t['symbol'])}: kirish {t['entry_price']:.6g}, hozir {prices.get(t['symbol'], 0):.6g}, "
              f"SL {t['stop_price']:.6g}, TP {t['take_price']:.6g}")
    for symbol in ASSETS:
        signal = db.last_signal(symbol)
        error = db.get_state(f"error:{symbol}")
        print(f"  {coin(symbol):5} {prices.get(symbol, 0):>10.6g}  {signal['signal'] if signal else '-':4}  {error or ''}")
    return code


if __name__ == "__main__":
    sys.exit(main())
