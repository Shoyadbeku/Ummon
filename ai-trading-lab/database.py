"""SQLite qatlami: shamlar, virtual hisob, savdolar, signallar, equity va hodisalar."""

from __future__ import annotations

import json
import sqlite3
import time
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import numpy as np
import pandas as pd

from config import INITIAL_BALANCE

# Adaptersiz SQLite numpy butun sonini baytlar (BLOB) sifatida saqlab qo'yadi
sqlite3.register_adapter(np.int64, int)
sqlite3.register_adapter(np.float64, float)

SCHEMA = """
CREATE TABLE IF NOT EXISTS candles (
    symbol TEXT NOT NULL, open_time INTEGER NOT NULL,
    open REAL NOT NULL, high REAL NOT NULL, low REAL NOT NULL,
    close REAL NOT NULL, volume REAL NOT NULL,
    PRIMARY KEY (symbol, open_time)
) WITHOUT ROWID;
CREATE TABLE IF NOT EXISTS account (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    initial_balance REAL NOT NULL,
    cash REAL NOT NULL CHECK (cash >= 0),
    created_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS trades (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    status TEXT NOT NULL CHECK (status IN ('OPEN', 'CLOSED')),
    symbol TEXT NOT NULL, signal_candle INTEGER NOT NULL,
    strategy TEXT NOT NULL DEFAULT 'TREND',
    quantity REAL NOT NULL CHECK (quantity > 0),
    entry_time INTEGER NOT NULL,
    entry_price REAL NOT NULL,
    entry_fee REAL NOT NULL,
    stop_price REAL NOT NULL,
    take_price REAL NOT NULL,
    risk_amount REAL NOT NULL,
    checked_until INTEGER NOT NULL,
    exit_time INTEGER, exit_price REAL, exit_fee REAL, exit_reason TEXT, pnl REAL,
    UNIQUE (symbol, signal_candle)
);
CREATE UNIQUE INDEX IF NOT EXISTS one_open_trade ON trades(symbol) WHERE status = 'OPEN';
CREATE TABLE IF NOT EXISTS signals (
    symbol TEXT NOT NULL, candle_time INTEGER NOT NULL,
    signal TEXT NOT NULL, reason TEXT NOT NULL,
    close REAL NOT NULL, sma20 REAL, sma50 REAL, rsi REAL,
    action TEXT NOT NULL,
    PRIMARY KEY (symbol, candle_time)
);
CREATE TABLE IF NOT EXISTS equity (
    ts INTEGER PRIMARY KEY,
    equity REAL NOT NULL, cash REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS state (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ts INTEGER NOT NULL, level TEXT NOT NULL, message TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS backtests (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at INTEGER NOT NULL, report TEXT NOT NULL
);
"""


def now_ms() -> int:
    return time.time_ns() // 1_000_000


class Database:
    """Har bir amal uchun qisqa ulanish ochiladi: bot va panel bir vaqtda ishlay oladi."""

    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.execute("PRAGMA journal_mode = WAL")
            self._migrate_single_coin(conn)
            conn.executescript(SCHEMA)
            if "strategy" not in [r["name"] for r in conn.execute("PRAGMA table_info(trades)")]:
                conn.execute("ALTER TABLE trades ADD COLUMN strategy TEXT NOT NULL DEFAULT 'TREND'")
            # Hisob faqat birinchi marta yaratiladi: keyin balans bazadan tiklanadi
            conn.execute(
                "INSERT OR IGNORE INTO account VALUES (1, ?, ?, ?)",
                (INITIAL_BALANCE, INITIAL_BALANCE, now_ms()),
            )

    @staticmethod
    def _migrate_single_coin(conn: sqlite3.Connection) -> None:
        """Faqat BTC bilan ishlagan eski bazani ma'lumotini saqlab yangi ko'rinishga o'tkazadi."""
        def columns(table: str) -> list[str]:
            return [r["name"] for r in conn.execute(f"PRAGMA table_info({table})")]

        old = [t for t in ("candles", "trades", "signals") if columns(t) and "symbol" not in columns(t)]
        if not old:
            return
        script = ["BEGIN IMMEDIATE;", "DROP INDEX IF EXISTS one_open_trade;"]
        script += [f"ALTER TABLE {t} RENAME TO old_{t};" for t in old]
        script.append(SCHEMA)
        for table in old:
            names = ", ".join(columns(table))
            script.append(f"INSERT INTO {table} (symbol, {names}) SELECT 'BTCUSDT', {names} FROM old_{table};")
            script.append(f"DROP TABLE old_{table};")
        script.append("ALTER TABLE equity DROP COLUMN price;")
        script.append("DELETE FROM state WHERE key IN ('price', 'history_floor');")
        script.append("COMMIT;")
        conn.executescript("\n".join(script))

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(self.path, timeout=30, isolation_level=None)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    @contextmanager
    def transaction(self) -> Iterator[sqlite3.Connection]:
        """Yozish tranzaksiyasi: yo hammasi saqlanadi, yo hech narsa."""
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            try:
                yield conn
            except BaseException:
                conn.rollback()
                raise
            conn.commit()

    def _one(self, sql: str, params: tuple = ()) -> dict | None:
        with self._connect() as conn:
            row = conn.execute(sql, params).fetchone()
        return dict(row) if row else None

    def _frame(self, sql: str, params: tuple = ()) -> pd.DataFrame:
        with self._connect() as conn:
            cursor = conn.execute(sql, params)
            columns = [c[0] for c in cursor.description]
            return pd.DataFrame([tuple(r) for r in cursor.fetchall()], columns=columns)

    # --- Shamlar ---
    def save_candles(self, symbol: str, candles) -> None:
        with self.transaction() as conn:
            conn.executemany(
                "INSERT OR REPLACE INTO candles VALUES (?, ?, ?, ?, ?, ?, ?)", ((symbol, *c) for c in candles)
            )

    def candle_range(self, symbol: str) -> tuple[int | None, int | None]:
        row = self._one("SELECT MIN(open_time) AS first, MAX(open_time) AS last FROM candles WHERE symbol = ?",
                        (symbol,))
        return row["first"], row["last"]

    def load_candles(self, symbol: str, limit: int | None = None, since: int = 0) -> pd.DataFrame:
        """Vaqt bo'yicha o'sish tartibida; `limit` berilsa, eng oxirgilari."""
        return self._frame(
            "SELECT * FROM (SELECT open_time, open, high, low, close, volume FROM candles "
            "WHERE symbol = ? AND open_time >= ? "
            "ORDER BY open_time DESC LIMIT ?) ORDER BY open_time",
            (symbol, since, -1 if limit is None else limit),
        )

    # --- Hisob va savdolar ---
    def account(self) -> dict:
        return self._one("SELECT * FROM account WHERE id = 1")

    def open_trades(self) -> list[dict]:
        return self._frame("SELECT * FROM trades WHERE status = 'OPEN' ORDER BY id").to_dict("records")

    def open_trade(self, symbol: str) -> dict | None:
        return self._one("SELECT * FROM trades WHERE status = 'OPEN' AND symbol = ?", (symbol,))

    def closed_trades(self) -> pd.DataFrame:
        return self._frame("SELECT * FROM trades WHERE status = 'CLOSED' ORDER BY exit_time DESC, id DESC")

    def set_checked_until(self, trade_id: int, ts: int) -> None:
        with self.transaction() as conn:
            conn.execute("UPDATE trades SET checked_until = ? WHERE id = ?", (ts, trade_id))

    # --- Signallar ---
    def save_signal(self, row: dict) -> None:
        with self.transaction() as conn:
            conn.execute(
                "INSERT OR IGNORE INTO signals VALUES "
                "(:symbol, :candle_time, :signal, :reason, :close, :sma20, :sma50, :rsi, :action)", row,
            )

    def last_signal(self, symbol: str) -> dict | None:
        return self._one("SELECT * FROM signals WHERE symbol = ? ORDER BY candle_time DESC LIMIT 1", (symbol,))

    def recent_signals(self, limit: int = 20) -> pd.DataFrame:
        return self._frame(
            "SELECT * FROM signals WHERE signal != 'WAIT' ORDER BY candle_time DESC, symbol LIMIT ?", (limit,)
        )

    # --- Equity ---
    def save_equity(self, ts: int, equity: float, cash: float) -> None:
        with self.transaction() as conn:
            conn.execute("INSERT OR REPLACE INTO equity VALUES (?, ?, ?)", (ts, equity, cash))

    def last_equity_time(self) -> int:
        return self._one("SELECT COALESCE(MAX(ts), 0) AS ts FROM equity")["ts"]

    def equity_curve(self) -> pd.DataFrame:
        return self._frame("SELECT * FROM equity ORDER BY ts")

    # --- Holat ---
    def get_state(self, key: str) -> str | None:
        row = self._one("SELECT value FROM state WHERE key = ?", (key,))
        return row["value"] if row else None

    def set_state(self, key: str, value: str) -> None:
        with self.transaction() as conn:
            conn.execute("INSERT OR REPLACE INTO state VALUES (?, ?)", (key, value))

    def prices(self) -> dict[str, float]:
        """Har bir coinning oxirgi ma'lum narxi."""
        rows = self._frame("SELECT key, value FROM state WHERE key LIKE 'price:%'")
        return {k.removeprefix("price:"): float(v) for k, v in zip(rows["key"], rows["value"])}

    def emergency_stop(self) -> bool:
        return self.get_state("emergency_stop") == "1"

    def set_emergency_stop(self, active: bool) -> None:
        self.set_state("emergency_stop", "1" if active else "0")

    # --- Hodisalar va backtest ---
    def add_event(self, level: str, message: str) -> None:
        with self.transaction() as conn:
            conn.execute(
                "INSERT INTO events (ts, level, message) VALUES (?, ?, ?)", (now_ms(), level, message)
            )

    def recent_events(self, limit: int = 100) -> pd.DataFrame:
        return self._frame("SELECT * FROM events ORDER BY id DESC LIMIT ?", (limit,))

    def save_backtest(self, report: dict) -> None:
        with self.transaction() as conn:
            conn.execute(
                "INSERT INTO backtests (created_at, report) VALUES (?, ?)", (now_ms(), json.dumps(report))
            )

    def last_backtest(self) -> dict | None:
        row = self._one("SELECT report FROM backtests ORDER BY id DESC LIMIT 1")
        return json.loads(row["report"]) if row else None


class InstanceLock:
    """Ikkinchi bot nusxasini ishga tushirmaydi. Jarayon tugasa, qulf o'zi yechiladi."""

    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(path, timeout=0, isolation_level=None)

    def acquire(self) -> bool:
        try:
            self._conn.execute("BEGIN EXCLUSIVE")
            return True
        except sqlite3.OperationalError:
            return False

    def release(self) -> None:
        self._conn.close()
