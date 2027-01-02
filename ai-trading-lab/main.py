"""AI Trading Lab — DEMO savdo botining kirish nuqtasi.

    python main.py                bot
    python main.py --dashboard    bot + boshqaruv paneli
    python main.py --once         bitta tekshiruv va chiqish
"""

from __future__ import annotations

import argparse
import signal
import sqlite3
import subprocess
import sys
import threading

from config import BASE_DIR, SYMBOLS, ConfigError, coin, load_settings
from database import Database, InstanceLock
from logger import setup_logging
from market_data import MarketData
from paper_trading import PaperTradingEngine


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="AI Trading Lab: kripto demo savdo boti (virtual pul)")
    parser.add_argument("--dashboard", action="store_true", help="boshqaruv panelini ham ochish")
    parser.add_argument("--once", action="store_true", help="bir marta tekshirib, chiqish")
    parser.add_argument("--buy", metavar="COIN", type=str.upper, choices=[coin(s) for s in SYMBOLS],
                        help="demo hisobda hozirgi narxda sotib olish (virtual pul)")
    args = parser.parse_args(argv)

    try:
        settings = load_settings()
        log = setup_logging(settings.log_dir)
        lock = InstanceLock(settings.data_dir / "bot.lock")
        if not lock.acquire():
            log.error("Bot allaqachon ishlab turibdi. Ikkinchi nusxa ishga tushirilmadi.")
            return 1
        db = Database(settings.db_path)
    except (ConfigError, OSError, sqlite3.Error) as exc:
        print(f"Ishga tushmadi: {exc}", file=sys.stderr)
        return 1

    engine = PaperTradingEngine(db, MarketData(db), settings)
    engine.record(
        "INFO",
        f"Bot ishga tushdi: {', '.join(map(coin, SYMBOLS))}, DEMO rejim, virtual naqd ${db.account()['cash']:,.2f}",
    )
    panel = None
    try:
        if args.buy:
            print(engine.manual_buy(f"{args.buy}USDT"))
            return 0
        if args.once:
            return 0 if engine.tick() else 2
        stop = threading.Event()
        for name in ("SIGINT", "SIGTERM"):
            signal.signal(getattr(signal, name), lambda *_: stop.set())
        if args.dashboard:
            panel = subprocess.Popen(
                [sys.executable, "-m", "streamlit", "run", str(BASE_DIR / "dashboard.py")], cwd=BASE_DIR
            )
        while not stop.is_set():
            engine.tick()
            stop.wait(settings.poll_seconds)
        return 0
    finally:
        if panel and panel.poll() is None:
            panel.terminate()
        engine.record("INFO", "Bot to'xtadi. Balans va pozitsiyalar saqlandi.")
        lock.release()


if __name__ == "__main__":
    sys.exit(main())
