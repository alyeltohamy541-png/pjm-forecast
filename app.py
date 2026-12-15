import json
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Demand Forecast", page_icon="⚡", layout="wide",
                   initial_sidebar_state="collapsed")

ART = Path(__file__).parent / "artifacts"

# ------------------------------------------------------------------ texts (EN / 中文)
TXT = {
    "EN": dict(
        platform="Energy Management Platform", title="Demand Forecast",
        subtitle="Monitor and forecast electricity demand in real time to improve energy management efficiency",
        peak="Forecast peak (MW)", acc="Forecast accuracy (%)", lf="Load factor (%)", hrs="Hours above warning",
        cap_ref="Capacity", vs_week="vs previous week", avg_peak="Avg ÷ peak demand",
        chart_today="24-hour demand forecast", chart_other="Demand forecast",
        actual="Actual demand (MW)", pred="Predicted demand (MW)", cap="Capacity (MW)", warn="Warning level 1 (MW)",
        warn2="Warning level 2 (MW)",
        today="Today", tomorrow="Tomorrow", d7="7D", d30="30D",
        settings="Alert settings", capacity="Capacity (MW)", l1="Level 1 warning (% of capacity)",
        l2="Level 2 warning (% of capacity)", show_lines="Show threshold lines on chart", model="Forecast model",
        language="Language", alerts="Peak-hour alerts", none_over="No hours above the warning level in this window",
        top="Top predicted peak hours", level="Level", ok="OK", note7="7D / 30D show recent history plus the forecast ahead.",
        trial="Trial version",
    ),
    "中文": dict(
        platform="能源管理平台", title="需量預測",
        subtitle="即時監控與預測未來需量，提升能源管理效率",
        peak="預測尖峰 (MW)", acc="預測準確度 (%)", lf="負載因數 (%)", hrs="超過預警時數",
        cap_ref="契約容量", vs_week="比上週", avg_peak="平均 ÷ 尖峰需量",
        chart_today="24小時需量預測", chart_other="需量預測",
        actual="實際需量 (MW)", pred="預測需量 (MW)", cap="契約容量 (MW)", warn="預警閾值 (MW)",
        warn2="二級預警 (MW)",
        today="今日", tomorrow="明日", d7="7日", d30="30日",
        settings="預警設定", capacity="契約容量 (MW)", l1="第一級預警閾值 (% 容量)",
        l2="第二級預警閾值 (% 容量)", show_lines="在圖表顯示閾值線", model="預測模型",
        language="語言", alerts="尖峰時段警示", none_over="此區間沒有超過預警閾值的時段",
        top="預測尖峰時段", level="級別", ok="正常", note7="7日 / 30日 顯示近期歷史與未來預測。",
        trial="Trial version",
    ),
}
lang = st.session_state.get("lang", "EN")
T = TXT[lang]

# ------------------------------------------------------------------ style
st.markdown("""
<style>
:root{--bg:#0b1120;--card:#111a2e;--panel:#0f2036;--line:#1e3a5f;--cyan:#22d3ee;--pink:#ec4899;
      --orange:#f59e0b;--green:#10b981;--red:#f87171;--muted:#64748b;}
.stApp{background:radial-gradient(circle at 20% 0%,#10192f 0%,#0b1120 55%);}
header[data-testid="stHeader"],[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"],
[data-testid="stToolbar"],footer{display:none !important;}
.block-container{padding:92px 36px 40px 96px !important;max-width:100% !important;}
/* top bar + left rail */
.topbar{position:fixed;top:0;left:0;right:0;height:62px;background:#0a0f1e;border-bottom:1px solid #12394f;
        display:flex;align-items:center;justify-content:space-between;padding:0 28px 0 0;z-index:9999;}
.topbar .l{display:flex;align-items:center;gap:14px;}
.topbar .logo{width:70px;text-align:center;font-weight:800;font-size:26px;color:var(--cyan);}
.topbar .name{font-size:20px;font-weight:700;color:#e0f2fe;}
.topbar .badge{background:#15803d;color:#fff;font-size:11px;font-weight:700;padding:2px 8px;border-radius:4px;}
.topbar .r{display:flex;gap:26px;align-items:center;color:#cbd5e1;font-size:14px;}
.rail{position:fixed;top:62px;left:0;bottom:0;width:70px;background:#0a1226;border-right:1px solid #12233f;
      display:flex;flex-direction:column;align-items:center;gap:26px;padding-top:26px;z-index:9998;font-size:20px;opacity:.85;}
/* headings */
.ptitle{display:flex;align-items:center;gap:12px;font-size:36px;font-weight:800;color:var(--cyan);line-height:1.1;}
.psub{color:var(--muted);font-size:14px;margin:6px 0 22px;}
/* kpi cards */
.kpi{background:var(--card);border-radius:12px;padding:20px 22px;border:1px solid;height:132px;position:relative;}
.kpi .v{font-size:32px;font-weight:700;line-height:1.1;}
.kpi .t{color:#94a3b8;font-size:13px;margin-top:6px;}
.kpi .s{color:#64748b;font-size:12px;margin-top:8px;}
.kpi .i{position:absolute;right:22px;top:22px;font-size:26px;}
.k1{border-color:#7f1d3a;}.k1 .v,.k1 .i{color:var(--pink);}
.k2{border-color:#7c4a0b;}.k2 .v,.k2 .i{color:var(--orange);}
.k3{border-color:#0e5a72;}.k3 .v,.k3 .i{color:var(--cyan);}
.k4{border-color:#0c5a45;}.k4 .v,.k4 .i{color:var(--green);}
.up{color:#34d399 !important;}.down{color:#f87171 !important;}
/* panels */
.st-key-chartpanel,.st-key-setpanel,.st-key-alertpanel{background:var(--panel);border:1px solid #12395a;border-radius:12px;padding:0 !important;}
.phead{color:var(--cyan);font-weight:700;font-size:16px;padding:14px 24px;border-bottom:1px solid #12395a;background:#0d2a45;
       border-radius:12px 12px 0 0;}
.pbody{padding:14px 24px;}
.st-key-setbody{padding:6px 24px 18px;}
.st-key-chartpanel [data-testid="stVerticalBlock"]{gap:0.4rem;}
/* pill buttons (segmented control) */
[data-testid="stButtonGroup"] button{border-radius:999px !important;border:1px solid var(--cyan) !important;
   background:transparent !important;color:var(--cyan) !important;font-weight:700;padding:2px 14px;}
[data-testid="stButtonGroup"] button[aria-checked="true"],[data-testid="stButtonGroup"] button[kind$="Active"]{
   background:var(--cyan) !important;color:#00212b !important;}
/* alert items */
.al{display:flex;justify-content:space-between;align-items:center;background:#0b1a2e;border:1px solid #16395c;
    border-radius:10px;padding:10px 16px;margin-bottom:10px;}
.al b{color:#e2e8f0;}.al small{color:#64748b;display:block;margin-top:2px;}
.pill{border:1px solid;border-radius:999px;padding:3px 14px;font-size:12px;font-weight:700;}
.pill.ok{color:var(--green);border-color:var(--green);}
.pill.l1{color:var(--orange);border-color:var(--orange);}
.pill.l2{color:var(--red);border-color:var(--red);}
</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------------ data
@st.cache_data
def load():
    meta = json.loads((ART / "meta.json").read_text())
    hist = pd.read_csv(ART / "history.csv", parse_dates=["Datetime"], index_col="Datetime")["demand_mw"]
    test = pd.read_csv(ART / "test_predictions.csv", parse_dates=["Datetime"], index_col="Datetime")
    fut = pd.read_csv(ART / "future_forecast.csv", parse_dates=["Datetime"], index_col="Datetime")
    return meta, hist, test, fut


try:
    meta, hist, test, fut = load()
except FileNotFoundError:
    st.error("Missing files in `artifacts/`. Run the notebook first, then put its `artifacts` folder next to `app.py`.")
    st.stop()

MODELS = {"XGBoost": "xgboost", "Prophet": "prophet"}
model_name = st.session_state.get("model", meta.get("best_model", "XGBoost"))
mk = MODELS[model_name]

default_cap = float(np.ceil(hist.max() / 1000.0) * 1000)
cap = float(st.session_state.get("cap", default_cap))
l1p = float(st.session_state.get("l1", 80))
l2p = float(st.session_state.get("l2", 90))
show_lines = st.session_state.get("show_lines", True)
rng_key = st.session_state.get("rng", "today")
if rng_key not in ("today", "tomorrow", "d7", "d30"):
    rng_key = "today"
warn1, warn2 = cap * l1p / 100, cap * l2p / 100

# window selection ---------------------------------------------------------
last_ts = hist.index.max()
today = last_ts.normalize()
H = pd.Timedelta(hours=1)
D = pd.Timedelta(days=1)
fut_end = fut.index.max()
if rng_key == "today":
    s, e = today, today + D - H
elif rng_key == "tomorrow":
    s, e = today + D, today + 2 * D - H
elif rng_key == "d7":
    s, e = today - 3 * D, today + 4 * D - H
else:
    s, e = today - 14 * D, today + 16 * D - H
e = min(e, fut_end)

pred_all = pd.concat([test[mk], fut[mk]])
pred_all = pred_all[~pred_all.index.duplicated(keep="last")].sort_index()
actual_w = hist.loc[s:e]
pred_w = pred_all.loc[s:e]

# KPIs ---------------------------------------------------------------------
def acc(a, p):
    j = pd.concat([a, p], axis=1).dropna()
    return 100 - float(np.mean(np.abs((j.iloc[:, 0] - j.iloc[:, 1]) / j.iloc[:, 0])) * 100) if len(j) else np.nan

t_end = test.index.max()
acc_now = acc(test["actual"].loc[t_end - 7 * D:], test[mk].loc[t_end - 7 * D:])
acc_prev = acc(test["actual"].loc[t_end - 14 * D:t_end - 7 * D], test[mk].loc[t_end - 14 * D:t_end - 7 * D])
acc_delta = acc_now - acc_prev if not np.isnan(acc_prev) else 0.0

peak_v = float(pred_w.max()) if len(pred_w) else np.nan
peak_t = pred_w.idxmax() if len(pred_w) else None
lf_v = float(pred_w.mean() / pred_w.max() * 100) if len(pred_w) else np.nan
over_h = int((pred_w > warn1).sum())

# ------------------------------------------------------------------ top bar / rail
now = datetime.now().strftime("%Y/%m/%d %H:%M")
st.markdown(f"""
<div class="topbar">
  <div class="l"><div class="logo">E</div><span class="name">⚡ {T['platform']}</span><span class="badge">{T['trial']}</span></div>
  <div class="r"><span>🟢 {now}</span><span>🔔</span><span>👤 Admin ▾</span></div>
</div>
<div class="rail"><span>🎛</span><span>⚙️</span><span>📈</span><span>📊</span><span>❗</span><span>☀️</span><span>🍃</span><span>🔋</span><span>🏢</span><span>🥧</span><span>🛡</span></div>
""", unsafe_allow_html=True)

st.markdown(f'<div class="ptitle">⚡ {T["title"]}</div><div class="psub">{T["subtitle"]}</div>', unsafe_allow_html=True)

# ------------------------------------------------------------------ KPI cards
fmt = lambda x: "–" if x is None or np.isnan(x) else f"{x:,.0f}"
cls = "up" if acc_delta >= 0 else "down"
arrow = "↑" if acc_delta >= 0 else "↓"
over_cls = "down" if over_h > 0 else "up"
peak_when = f"{peak_t:%d %b %H:00}" if peak_t is not None else ""
c = st.columns(4, gap="medium")
c[0].markdown(f'<div class="kpi k1"><div class="i">📈</div><div class="v">{fmt(peak_v)}</div>'
              f'<div class="t">{T["peak"]}</div><div class="s">{peak_when} · {T["cap_ref"]}: {cap:,.0f} MW</div></div>', unsafe_allow_html=True)
c[1].markdown(f'<div class="kpi k2"><div class="i">🎯</div><div class="v">{acc_now:.1f}</div>'
              f'<div class="t">{T["acc"]}</div><div class="s {cls}">{arrow} {T["vs_week"]} {acc_delta:+.1f}%</div></div>', unsafe_allow_html=True)
c[2].markdown(f'<div class="kpi k3"><div class="i">％</div><div class="v">{lf_v:.1f}</div>'
              f'<div class="t">{T["lf"]}</div><div class="s">{T["avg_peak"]}</div></div>', unsafe_allow_html=True)
c[3].markdown(f'<div class="kpi k4"><div class="i">⏱</div><div class="v">{over_h}</div>'
              f'<div class="t">{T["hrs"]}</div><div class="s {over_cls}">≥ {warn1:,.0f} MW ({l1p:.0f}%)</div></div>', unsafe_allow_html=True)

st.write("")

# ------------------------------------------------------------------ chart panel
with st.container(key="chartpanel"):
    h1, h2 = st.columns([6, 3.2])
    title = T["chart_today"] if rng_key in ("today", "tomorrow") else T["chart_other"]
    h1.markdown(f'<div style="padding:14px 24px;color:#22d3ee;font-weight:700;font-size:16px;">{title}</div>', unsafe_allow_html=True)
    with h2:
        st.write("")
        opts = {"today": T["today"], "tomorrow": T["tomorrow"], "d7": T["d7"], "d30": T["d30"]}
        st.segmented_control("range", list(opts), format_func=lambda k: opts[k], default="today", key="rng",
                             label_visibility="collapsed")
    daily = rng_key in ("today", "tomorrow")
    mode = "lines+markers" if daily else "lines"
    mk_actual = dict(size=7, color="#e0f2fe", line=dict(color="#22d3ee", width=2))
    mk_pred = dict(size=7, color="#fdf2f8", line=dict(color="#ec4899", width=2))
    fig = go.Figure()
    if len(actual_w):
        fig.add_trace(go.Scatter(x=actual_w.index, y=actual_w, name=T["actual"], mode=mode,
                                 line=dict(color="#22d3ee", width=3, shape="spline" if daily else "linear"),
                                 marker=mk_actual))
    fig.add_trace(go.Scatter(x=pred_w.index, y=pred_w, name=T["pred"], mode=mode,
                             line=dict(color="#ec4899", width=2.5, dash="dot", shape="spline" if daily else "linear"),
                             marker=mk_pred))
    if show_lines and len(pred_w):
        xs = [pred_w.index.min(), pred_w.index.max()]
        fig.add_trace(go.Scatter(x=xs, y=[cap, cap], name=T["cap"], mode="lines",
                                 line=dict(color="#f87171", width=2)))
        fig.add_trace(go.Scatter(x=xs, y=[warn1, warn1], name=T["warn"], mode="lines",
                                 line=dict(color="#facc15", width=2, dash="dash")))
    fig.update_layout(
        height=440, margin=dict(l=20, r=20, t=50, b=20), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#cbd5e1"), hovermode="x unified",
        legend=dict(orientation="h", x=0.5, xanchor="center", y=1.12),
        yaxis=dict(gridcolor="rgba(255,255,255,0.12)", zeroline=False, title="MW"),
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)", tickformat="%H:%M" if daily else "%d %b",
                   dtick=3600000 * 1 if daily else None, range=[s - H * 0.3, e + H * 0.3] if daily else None),
    )
    st.plotly_chart(fig, width="stretch")
    if not daily:
        st.caption(T["note7"])

st.write("")

# ------------------------------------------------------------------ bottom panels
left, right = st.columns([1.55, 1], gap="medium")

with left:
    with st.container(key="setpanel"):
        st.markdown(f'<div class="phead">⚠️ {T["settings"]}</div>', unsafe_allow_html=True)
        with st.container(key="setbody"):
            a, b = st.columns(2, gap="large")
            with a:
                st.number_input(T["capacity"], min_value=1000.0, value=default_cap, step=1000.0, key="cap")
                st.number_input(T["l1"], min_value=1.0, max_value=100.0, value=80.0, step=1.0, key="l1")
                st.number_input(T["l2"], min_value=1.0, max_value=100.0, value=90.0, step=1.0, key="l2")
            with b:
                st.radio(T["model"], list(MODELS), index=list(MODELS).index(model_name), key="model", horizontal=True)
                st.radio(T["language"], list(TXT), index=list(TXT).index(lang), key="lang", horizontal=True)
                st.toggle(T["show_lines"], value=True, key="show_lines")

with right:
    with st.container(key="alertpanel"):
        st.markdown(f'<div class="phead">🔔 {T["alerts"]}</div>', unsafe_allow_html=True)
        st.write("")
        over = pred_w[pred_w > warn1].sort_values(ascending=False)
        if over.empty:
            st.markdown(f'<div class="pbody" style="padding-bottom:0"><span class="up">✔ {T["none_over"]}</span></div>',
                        unsafe_allow_html=True)
        top = pred_w.sort_values(ascending=False).head(5)
        st.markdown(f'<div class="pbody" style="padding-bottom:4px;color:#94a3b8;font-size:13px;">{T["top"]}</div>',
                    unsafe_allow_html=True)
        html = '<div class="pbody" style="padding-top:4px">'
        for ts, v in top.items():
            lvl, txt = ("l2", "L2") if v >= warn2 else (("l1", "L1") if v >= warn1 else ("ok", T["ok"]))
            html += (f'<div class="al"><div><b>{ts:%a %d %b · %H:00}</b>'
                     f'<small>{v:,.0f} MW · {v / cap * 100:.0f}% {T["cap_ref"].lower() if lang == "EN" else T["cap_ref"]}</small></div>'
                     f'<span class="pill {lvl}">{txt}</span></div>')
        html += "</div>"
        st.markdown(html, unsafe_allow_html=True)
