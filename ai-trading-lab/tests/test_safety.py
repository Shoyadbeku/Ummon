"""Haqiqiy savdo imkoniyati yo'qligini manba kodining o'zidan tekshiradi."""

import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = sorted(ROOT.glob("*.py"))
NETWORK_MODULES = {"requests", "urllib", "http", "httpx", "aiohttp", "socket", "websocket", "websockets"}
TRADING_SDKS = {"ccxt", "binance", "pybit", "okx", "krakenex", "hmac"}


def imports(path):
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            yield from (alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            yield node.module.split(".")[0]


def test_no_trading_sdk_and_single_network_module():
    assert len(SOURCES) >= 11
    for path in SOURCES:
        found = set(imports(path))
        assert not found & TRADING_SDKS, path.name
        if path.name != "market_data.py":
            assert not found & NETWORK_MODULES, path.name


def test_market_module_only_uses_get():
    tree = ast.parse((ROOT / "market_data.py").read_text(encoding="utf-8"))
    attributes = {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    assert not attributes & {"post", "put", "delete", "patch", "request", "send"}


def test_no_credentials_anywhere():
    for path in [*SOURCES, ROOT / ".env.example"]:
        text = path.read_text(encoding="utf-8").lower()
        for word in ("api_key=", "api_secret", "secret_key", "x-mbx-apikey", "/api/v3/order"):
            assert word not in text, f"{path.name}: {word}"
