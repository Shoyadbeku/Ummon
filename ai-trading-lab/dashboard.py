"""Streamlit boshqaruv paneli. Bazani o'qiydi; yozadigan yagona amali — Emergency Stop.

    streamlit run dashboard.py
"""

from __future__ import annotations

import sqlite3
from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from backtest import max_drawdown, trade_statistics
from config import (
    DIP_DROP, DIP_RSI_EXIT, HOUR_MS, INITIAL_BALANCE, RSI_BUY_RANGE, RSI_SELL_RANGE, ASSETS, ConfigError, asset_name, coin, load_settings,
)
from database import Database, now_ms
from logger import setup_logging
from paper_trading import EXIT_LABELS, STRATEGY_LABELS
from risk_manager import sell_fill
from strategy import BUY, SELL, generate_signals

REFRESH_SECONDS = 10
CHART_CANDLES = 168  # 7 kun
MAX_EQUITY_POINTS = 2000

SURFACE, GRID, AXIS = "#191919", "#303030", "#474747"
INK, MUTED = "#efefef", "#9c9c9c"
BLUE, ORANGE, GREEN, RED = "#338ced", "#e76624", "#0aac23", "#eb6263"

CSS = f"""<style>
.block-container {{padding-top:2.2rem; max-width:1320px}}
.tiles {{display:grid; grid-template-columns:repeat(auto-fit,minmax(min(190px,calc(50% - 6px)),1fr)); gap:12px; margin-bottom:12px}}
.tile {{background:{SURFACE}; border:1px solid rgba(255,255,255,.10); border-radius:12px; padding:14px 16px}}
.tile .l {{color:{MUTED}; font-size:.82rem}}
.tile .v {{color:{INK}; font-size:1.45rem; font-weight:600; line-height:1.5; white-space:nowrap}}
.tile .d {{color:{MUTED}; font-size:.8rem}}
.tile.hero .v {{font-size:2.1rem; line-height:1.35}}
.up {{color:#53c556 !important}} .down {{color:{RED} !important}}
.badge {{display:inline-block; border-radius:999px; padding:3px 12px; font-size:.82rem; margin-right:6px;
  border:1px solid {AXIS}; color:{INK}}}
.dot {{display:inline-block; width:8px; height:8px; border-radius:50%; margin-right:7px}}
.scroll {{overflow:auto; max-height:460px; margin-bottom:14px; border:1px solid rgba(255,255,255,.10); border-radius:12px}}
.scroll table {{width:100%; margin:0; border-collapse:collapse; font-size:.86rem; font-variant-numeric:tabular-nums}}
.scroll th {{position:sticky; top:0; background:{SURFACE}; color:{MUTED}; font-weight:500; text-align:left;
  padding:9px 12px; white-space:nowrap}}
.scroll td {{padding:8px 12px; border-top:1px solid {GRID}; white-space:nowrap; color:{INK}}}
.scroll td.wrap {{white-space:normal; min-width:280px}}
.st-key-emergency button {{background:#c62f30; border-color:#c62f30; color:#fff; font-weight:600}}
.st-key-emergency button:hover {{background:#a92526; border-color:#a92526; color:#fff}}
@media (max-width:640px) {{
  .tile {{padding:11px 12px}} .tile .v {{font-size:1.1rem}} .tile.hero .v {{font-size:1.3rem}}
}}
</style>"""


# --- Formatlash ---
def usd(value: float | None, signed: bool = False) -> str:
    if value is None or pd.isna(value):
        return "—"
    sign = "-" if value < 0 else "+" if signed and value > 0 else ""
    return f"{sign}${abs(value):,.2f}"


def coin_price(value: float | None) -> str:
    """Arzon coinlar uchun ko'proq kasr xonasi."""
    if value is None or pd.isna(value):
        return "—"
    return usd(value) if value >= 100 else f"${value:,.4f}" if value >= 1 else f"${value:.6f}"


def percent(value: float | None, signed: bool = False) -> str:
    return "—" if value is None else f"{value:{'+' if signed else ''}.2f}%"


def number(value: float | None) -> str:
    return "—" if value is None or pd.isna(value) else f"{value:.1f}"


def tone(value: float | None) -> str:
    return "" if not value else "up" if value > 0 else "down"


def local_time(ms, tz: str, pattern: str = "%d.%m.%Y %H:%M") -> str:
    return pd.Timestamp(int(ms), unit="ms", tz="UTC").tz_convert(tz).strftime(pattern)


def local_series(ms: pd.Series, tz: str) -> pd.Series:
    return pd.to_datetime(ms, unit="ms", utc=True).dt.tz_convert(tz).dt.tz_localize(None)


# --- HTML bo'laklari ---
def tile(label: str, value: str, detail: str = "", css: str = "", hero: bool = False) -> str:
    return (
        f'<div class="tile{" hero" if hero else ""}"><div class="l">{escape(label)}</div>'
        f'<div class="v {css}">{escape(value)}</div><div class="d">{escape(detail)}&nbsp;</div></div>'
    )


def tiles(*items: str) -> None:
    st.markdown(f'<div class="tiles">{"".join(items)}</div>', unsafe_allow_html=True)


def badge(text: str, color: str) -> str:
    return f'<span class="badge"><span class="dot" style="background:{color}"></span>{escape(text)}</span>'


def table(rows: list[dict], wrap: tuple[str, ...] = (), colored: tuple[str, ...] = ()) -> None:
    def cell(key: str, value: str) -> str:
        css = "wrap" if key in wrap else ""
        if key in colored:
            css += " up" if value.startswith("+") else " down" if value.startswith("-") else ""
        return f'<td class="{css}">{escape(value)}</td>'

    head = "".join(f"<th>{escape(k)}</th>" for k in rows[0])
    body = "".join(f"<tr>{''.join(cell(k, v) for k, v in row.items())}</tr>" for row in rows)
    st.markdown(
        f'<div class="scroll"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>',
        unsafe_allow_html=True,
    )


# --- Grafiklar ---
def show_chart(fig: go.Figure, key: str, height: int, time_format: str = "%d.%m %H:%M") -> None:
    fig.update_layout(
        height=height, margin=dict(l=12, r=64, t=34, b=32), paper_bgcolor=SURFACE, plot_bgcolor=SURFACE,
        font=dict(color=MUTED, family="system-ui, -apple-system, Segoe UI, sans-serif", size=12),
        hovermode="x unified", hoverlabel=dict(bgcolor="#262626", font_color=INK, bordercolor=AXIS),
        legend=dict(orientation="h", x=0, y=1.02, yanchor="bottom"), dragmode=False, separators=".,",
    )
    fig.update_xaxes(gridcolor=GRID, linecolor=AXIS, tickformat=time_format, hoverformat="%d.%m.%Y %H:%M",
                     rangeslider_visible=False, showgrid=False, nticks=8)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, side="right")
    st.plotly_chart(fig, key=key, theme=None, width="stretch", config={"displayModeBar": False})


def reference_line(fig: go.Figure, y: float, label: str) -> None:
    fig.add_hline(y=y, line=dict(color=MUTED, width=1.5, dash="6px,4px"),
                  annotation=dict(text=label, font_color=MUTED, xanchor="left", bgcolor=SURFACE), annotation_position="top left")


def price_chart(symbol: str, data: pd.DataFrame, trade: dict | None, tz: str) -> None:
    x = local_series(data["open_time"], tz)
    fig = go.Figure(go.Candlestick(
        x=x, open=data["open"], high=data["high"], low=data["low"], close=data["close"], name=coin(symbol),
        increasing=dict(line=dict(color=GREEN, width=1), fillcolor=SURFACE),
        decreasing=dict(line=dict(color=RED, width=1), fillcolor=RED), showlegend=False,
        hovertemplate="Ochilish %{open:$,.6~g}<br>Eng yuqori %{high:$,.6~g}<br>Eng past %{low:$,.6~g}"
                      "<br>Yopilish %{close:$,.6~g}<extra></extra>",
    ))
    for column, name, color in (("sma20", "SMA 20", BLUE), ("sma50", "SMA 50", ORANGE)):
        fig.add_scatter(x=x, y=data[column], name=name, mode="lines", line=dict(color=color, width=2),
                        hovertemplate=f"{name}: %{{y:$,.6~g}}<extra></extra>")
    if trade:
        for key, label in (("take_price", "Take-Profit"), ("entry_price", "Kirish"), ("stop_price", "Stop-Loss")):
            reference_line(fig, trade[key], f"{label} {coin_price(trade[key])}")
    levels = [trade["stop_price"], trade["take_price"]] if trade else []
    low, high = min([data["low"].min(), *levels]), max([data["high"].max(), *levels])
    pad = (high - low) * 0.06
    fig.update_yaxes(tickformat="$,.5~g", range=[low - pad, high + pad])
    show_chart(fig, "price", 430)


def rsi_chart(data: pd.DataFrame, tz: str) -> None:
    fig = go.Figure(go.Scatter(x=local_series(data["open_time"], tz), y=data["rsi"], name="RSI 14", mode="lines",
                               line=dict(color=BLUE, width=2), hovertemplate="RSI: %{y:.1f}<extra></extra>"))
    for level in (30, 50, 70):
        fig.add_hline(y=level, line=dict(color=MUTED, width=1.5, dash="6px,4px"))
    fig.update_yaxes(range=[0, 100], showgrid=False, tickvals=[0, 30, 50, 70, 100])
    show_chart(fig, "rsi", 210)


def equity_chart(ts: pd.Series, equity: pd.Series, tz: str, key: str, time_format: str = "%d.%m %H:%M") -> None:
    fig = go.Figure(go.Scatter(x=local_series(ts, tz), y=equity, mode="lines" if len(ts) > 1 else "markers",
                               line=dict(color=BLUE, width=2), marker=dict(size=9, color=BLUE),
                               hovertemplate="Balans: %{y:$,.2f}<extra></extra>", showlegend=False))
    reference_line(fig, INITIAL_BALANCE, f"Boshlang'ich {usd(INITIAL_BALANCE)}")
    low, high = min(equity.min(), INITIAL_BALANCE), max(equity.max(), INITIAL_BALANCE)
    pad = max((high - low) * 0.12, INITIAL_BALANCE * 0.001)
    fig.update_yaxes(tickformat="$,.2f", range=[low - pad, high + pad])
    show_chart(fig, key, 320, time_format)


# --- Panel bo'limlari ---
def status_bar(db: Database, settings) -> bool:
    """Bot holati; True — narx va ma'lumot yangi."""
    heartbeat = int(db.get_state("heartbeat") or 0)
    running = now_ms() - heartbeat < (settings.poll_seconds * 3 + 60) * 1000
    safe_mode = running and db.get_state("safe_mode") == "1"
    emergency = db.emergency_stop()
    items = [badge("DEMO: virtual pul", BLUE)]
    if not running:
        items.append(badge("Bot ishlamayapti", RED))
    elif safe_mode:
        items.append(badge("Xavfsiz holat", ORANGE))
    else:
        items.append(badge("Bot ishlamoqda", GREEN))
    if emergency:
        items.append(badge("Emergency Stop yoqilgan", RED))
    st.markdown("".join(items), unsafe_allow_html=True)
    if not running:
        st.warning("Bot ishlamayapti, quyidagi ma'lumotlar eskirgan bo'lishi mumkin. Ishga tushirish: python main.py")
    elif safe_mode:
        st.warning(f"Xavfsiz holat: savdo qarorlari to'xtatilgan. Sabab: {db.get_state('safe_mode_reason')}")
    else:
        broken = [coin(s) for s in ASSETS if db.get_state(f"error:{s}")]
        if broken:
            st.warning(f"Ma'lumot kelmayotgan coinlar vaqtincha o'tkazib yuborilmoqda: {', '.join(broken)}")
    return running and not safe_mode


def emergency_control(db: Database) -> None:
    if not db.emergency_stop():
        if st.button("EMERGENCY STOP", type="primary", key="emergency", width="stretch", icon=":material/dangerous:",
                     help="Yangi savdolar darhol to'xtaydi. Ochiq pozitsiya SL/TP himoyasi bilan saqlanadi."):
            db.set_emergency_stop(True)
            log_event(db, "WARNING", "EMERGENCY STOP bosildi: yangi savdolar to'xtatildi")
            st.rerun()
        return
    with st.popover("Savdoni davom ettirish", width="stretch"):
        st.write("Yangi demo savdolarga yana ruxsat berilsinmi?")
        if st.button("Ha, davom ettirish"):
            db.set_emergency_stop(False)
            log_event(db, "WARNING", "Emergency Stop o'chirildi: yangi savdolarga ruxsat berildi")
            st.rerun()


def log_event(db: Database, level: str, message: str) -> None:
    setup_logging(load_settings().log_dir, "dashboard.log", console=False).warning(message)
    db.add_event(level, message)


def overview(db: Database, settings, fresh: bool) -> None:
    tz = settings.display_tz
    account, trades, closed = db.account(), db.open_trades(), db.closed_trades()
    prices, curve = db.prices(), db.equity_curve()
    signals = {symbol: db.last_signal(symbol) for symbol in ASSETS}
    if not prices or not any(signals.values()):
        st.info("Hali ma'lumot yo'q. Botni ishga tushiring: python main.py")
        return

    invested = sum(t["quantity"] * prices.get(t["symbol"], t["entry_price"]) for t in trades)
    equity = account["cash"] + invested
    pnl = equity - account["initial_balance"]
    stats = trade_statistics(closed["pnl"])
    price_time = local_time(db.get_state("price_time"), tz, "%d.%m %H:%M:%S")

    tiles(
        tile("Virtual hisob balansi", usd(equity), f"Naqd: {usd(account['cash'])}", hero=True),
        tile("Umumiy foyda/zarar (P/L)", usd(pnl, True), percent(pnl / account["initial_balance"] * 100, True),
             tone(round(pnl, 2)), hero=True),
        tile("BTC/USDT joriy narxi", usd(prices.get("BTCUSDT")),
             f"{'Yangilandi' if fresh else 'Eskirgan narx'}: {price_time}", hero=True),
        tile("Ochiq pozitsiyalar", str(len(trades)), f"Qiymati: {usd(invested)}", hero=True),
    )
    tiles(
        tile("Win Rate", percent(stats["win_rate"]), f"Foydali {stats['wins']}, zararli {stats['losses']}"),
        tile("Jami savdolar", str(stats["trades"] + len(trades)), f"Ochiq: {len(trades)}, yopilgan: {stats['trades']}"),
        tile("Eng katta foydali savdo", usd(stats["best"], True), css=tone(stats["best"])),
        tile("Eng katta zararli savdo", usd(stats["worst"], True), css=tone(stats["worst"])),
        tile("Maksimal pasayish", percent(max_drawdown(curve["equity"]))),
    )

    st.subheader("Ochiq pozitsiyalar")
    if trades:
        table([position_row(t, prices.get(t["symbol"], t["entry_price"]), settings) for t in trades],
              colored=("Hozir yopilsa P/L",))
    else:
        st.caption("Ochiq pozitsiya yo'q.")

    st.subheader("Aktivlar va signallar")
    marks = {BUY: "▲ ", SELL: "▼ "}
    table([{
        "Aktiv": asset_name(symbol), "Narx": coin_price(prices.get(symbol)),
        "Signal": marks.get(row["signal"], "● ") + row["signal"],
        "SMA 20": coin_price(row["sma20"]), "SMA 50": coin_price(row["sma50"]), "RSI 14": number(row["rsi"]),
        "Izoh": row["reason"],
    } for symbol, row in signals.items() if row])
    st.caption(f"Tushganda olish: 24 soatda {DIP_DROP:.0%} va undan ko'p tushsa BUY, RSI {DIP_RSI_EXIT:.0f} dan oshsa "
               f"yopiladi. Trend tasdig'i: BUY uchun RSI {RSI_BUY_RANGE[0]:.0f}–{RSI_BUY_RANGE[1]:.0f}, "
               f"SELL uchun {RSI_SELL_RANGE[0]:.0f}–{RSI_SELL_RANGE[1]:.0f}.")

    st.subheader("Equity Curve: hisob balansining o'zgarishi")
    if curve.empty:
        st.caption("Hali nuqta yo'q.")
    else:
        step = len(curve) // MAX_EQUITY_POINTS + 1
        points = curve.iloc[::-step].iloc[::-1]  # oxirgi nuqta doim qoladi
        equity_chart(points["ts"], points["equity"], tz, "equity")

    st.subheader("Narx va o'rtachalar, 1 soatlik shamlar")
    symbol = st.selectbox("Aktiv", list(ASSETS), format_func=asset_name, key="chart_symbol")
    data = generate_signals(db.load_candles(symbol, limit=CHART_CANDLES + 300)).tail(CHART_CANDLES)
    if data.empty:
        st.caption("Bu coin uchun hali ma'lumot yo'q.")
        return
    price_chart(symbol, data, next((t for t in trades if t["symbol"] == symbol), None), tz)
    st.subheader("RSI 14")
    rsi_chart(data, tz)


def position_row(trade: dict, price: float, settings) -> dict:
    exit_value = trade["quantity"] * sell_fill(price, settings) * (1 - settings.fee_rate)
    unrealized = exit_value - trade["quantity"] * trade["entry_price"] - trade["entry_fee"]
    return {
        "Aktiv": asset_name(trade["symbol"]), "Usul": STRATEGY_LABELS[trade["strategy"]], "Ochilgan": local_time(trade["entry_time"], settings.display_tz),
        "Miqdor": f"{trade['quantity']:g}", "Kirish narxi": coin_price(trade["entry_price"]),
        "Joriy narx": coin_price(price), "Stop-Loss": coin_price(trade["stop_price"]),
        "Take-Profit": coin_price(trade["take_price"]), "Xavf": usd(trade["risk_amount"]),
        "Hozir yopilsa P/L": usd(unrealized, True),
    }


def trades_tab(db: Database, tz: str) -> None:
    closed = db.closed_trades()
    st.subheader("Yopilgan savdolar tarixi")
    if closed.empty:
        st.caption("Hali yopilgan savdo yo'q.")
    else:
        table([{
            "№": str(t.id), "Aktiv": asset_name(t.symbol), "Usul": STRATEGY_LABELS[t.strategy], "Ochilgan": local_time(t.entry_time, tz), "Yopilgan": local_time(t.exit_time, tz),
            "Miqdor": f"{t.quantity:g}", "Kirish": coin_price(t.entry_price), "Chiqish": coin_price(t.exit_price),
            "Komissiya": usd(t.entry_fee + t.exit_fee), "Sabab": EXIT_LABELS.get(t.exit_reason, t.exit_reason),
            "P/L": usd(t.pnl, True),
        } for t in closed.itertuples()], colored=("P/L",))
        st.download_button("CSV yuklab olish", closed.to_csv(index=False), "demo_savdolar.csv", "text/csv")
    st.subheader("Oxirgi signallar")
    signals = db.recent_signals()
    if signals.empty:
        st.caption("Hali BUY yoki SELL signali bo'lmagan.")
    else:
        table([{
            "Sham yopilgan": local_time(s.candle_time + HOUR_MS, tz), "Aktiv": asset_name(s.symbol), "Signal": s.signal, "Narx": coin_price(s.close),
            "RSI": number(s.rsi), "Natija": s.action,
        } for s in signals.itertuples()], wrap=("Natija",))


def backtest_tab(db: Database, tz: str) -> None:
    report = db.last_backtest()
    if not report:
        st.info("Backtest hali o'tkazilmagan. Ishga tushirish: python backtest.py --days 1825")
        return
    st.subheader("Tarixiy sinov natijasi")
    st.caption(
        f"{local_time(report['start'], tz, '%d.%m.%Y')} – {local_time(report['end'], tz, '%d.%m.%Y')}, "
        f"har ijroda komissiya {report['fee_rate']:.2%}, slippage {report['slippage_rate']:.2%}"
    )
    st.warning(report["verdict"])
    tiles(
        tile("Natija", percent(report["return_pct"], True), usd(report["final_balance"]), tone(report["return_pct"])),
        tile("Shunchaki BTC ushlash", percent(report["buy_hold_pct"], True), "Taqqoslash uchun"),
        tile("Maksimal pasayish", percent(report["max_drawdown_pct"])),
        tile("Win Rate", percent(report["win_rate"]), f"Foydali {report['wins']}, zararli {report['losses']}"),
        tile("Profit Factor", "—" if report["profit_factor"] is None else f"{report['profit_factor']:.2f}",
             "1 dan past: zarar"),
    )
    curve = pd.DataFrame(report["equity"], columns=["ts", "equity"])
    equity_chart(curve["ts"], curve["equity"], tz, "bt_equity", "%m.%Y")
    for name, key, rows in (("Yil", "year", report["by_year"]), ("Coin", "symbol", report.get("by_symbol"))):
        if rows:
            table([{name: coin(str(r[key])), "Savdolar": str(r["trades"]), "Win Rate": percent(r["win_rate"]),
                    "P/L": usd(r["pnl"], True)} for r in rows], colored=("P/L",))


def events_tab(db: Database, tz: str) -> None:
    levels = {"INFO": "Ma'lumot", "WARNING": "Ogohlantirish", "ERROR": "Xato"}
    events = db.recent_events()
    st.subheader("Muhim hodisalar")
    if events.empty:
        st.caption("Hali hodisa yo'q.")
        return
    table([{"Vaqt": local_time(e.ts, tz, "%d.%m.%Y %H:%M:%S"), "Turi": levels.get(e.level, e.level),
            "Hodisa": e.message} for e in events.itertuples()], wrap=("Hodisa",))


@st.fragment(run_every=REFRESH_SECONDS)
def live_view(db: Database, settings) -> None:
    """Har bir necha soniyada yangilanadi; baza vaqtincha band bo'lsa panel qulamaydi."""
    try:
        fresh = status_bar(db, settings)
        tabs = st.tabs(["Umumiy ko'rinish", "Savdolar", "Backtest", "Hodisalar"])
        with tabs[0]:
            overview(db, settings, fresh)
        with tabs[1]:
            trades_tab(db, settings.display_tz)
        with tabs[2]:
            backtest_tab(db, settings.display_tz)
        with tabs[3]:
            events_tab(db, settings.display_tz)
    except sqlite3.Error as exc:
        st.error(f"Bazani o'qib bo'lmadi, qayta urinilmoqda: {exc}")


def main() -> None:
    st.set_page_config(page_title="AI Trading Lab", page_icon=":material/monitoring:", layout="wide")
    st.markdown(CSS, unsafe_allow_html=True)
    try:
        settings = load_settings()
        db = Database(settings.db_path)
    except (ConfigError, OSError, sqlite3.Error) as exc:
        st.error(f"Panel ishga tushmadi: {exc}")
        st.stop()
    title, control = st.columns([4, 1], vertical_alignment="center")
    title.title("AI Trading Lab")
    with control:
        emergency_control(db)
    live_view(db, settings)
    st.caption("Faqat demo savdo simulyatori. Haqiqiy pul ishlatilmaydi, natijalar foydaga kafolat bermaydi.")


main()
