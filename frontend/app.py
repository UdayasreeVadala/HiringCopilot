import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
import json
import os
import sys

# ─── Page Configuration ───────────────────────────────────────────────────────
st.set_page_config(
    page_title="HireCopilot · AI Recruitment Intelligence",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="collapsed"
)

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

# ─── Premium CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

    /* ── Root overrides ── */
    html, body, [class*="css"], .stMarkdown, .stText, p, span, div, h1, h2, h3, h4, h5, h6 {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
    }
    .stApp > header { background: transparent; }
    [data-testid="stSidebar"] { display: none !important; }
    .block-container { padding-top: 1.5rem !important; max-width: 1400px !important; }

    /* ── Hero ── */
    .hero-wrap {
        text-align: center;
        padding: 60px 20px 30px 20px;
    }
    .hero-badge {
        display: inline-block;
        background: linear-gradient(135deg, rgba(99,102,241,0.15), rgba(168,85,247,0.15));
        border: 1px solid rgba(129,140,248,0.25);
        border-radius: 9999px;
        padding: 6px 18px;
        font-size: 0.78em;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #a78bfa;
        margin-bottom: 18px;
    }
    .hero-title {
        font-size: 3.6em;
        font-weight: 900;
        line-height: 1.08;
        margin: 0 0 14px 0;
        background: linear-gradient(135deg, #818cf8 0%, #a78bfa 30%, #c084fc 55%, #f472b6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    .hero-sub {
        font-size: 1.18em;
        color: #94a3b8;
        max-width: 680px;
        margin: 0 auto 30px auto;
        line-height: 1.65;
        font-weight: 400;
    }

    /* ── Nav Tabs (pill style) ── */
    .nav-bar {
        display: flex;
        justify-content: center;
        gap: 8px;
        margin: 0 auto 35px auto;
        padding: 6px;
        background: rgba(30,41,59,0.55);
        border: 1px solid rgba(99,102,241,0.12);
        border-radius: 14px;
        width: fit-content;
        backdrop-filter: blur(12px);
    }
    .nav-pill {
        padding: 10px 22px;
        border-radius: 10px;
        font-size: 0.88em;
        font-weight: 600;
        cursor: pointer;
        transition: all 0.2s ease;
        text-decoration: none;
        color: #94a3b8;
        border: none;
        background: transparent;
    }
    .nav-pill:hover { background: rgba(99,102,241,0.1); color: #c4b5fd; }
    .nav-pill.active {
        background: linear-gradient(135deg, #6366f1, #8b5cf6);
        color: white !important;
        box-shadow: 0 4px 15px rgba(99,102,241,0.35);
    }

    /* ── Section Headers ── */
    .sec-hdr {
        font-size: 1.35em;
        font-weight: 700;
        margin: 28px 0 16px 0;
        padding-left: 14px;
        border-left: 4px solid #8b5cf6;
        color: #e2e8f0;
    }

    /* ── Candidate Cards ── */
    .cand-card {
        background: linear-gradient(135deg, rgba(30,41,59,0.7), rgba(15,23,42,0.85));
        border: 1px solid rgba(99,102,241,0.15);
        border-radius: 16px;
        padding: 22px 26px;
        margin-bottom: 14px;
        transition: all 0.25s ease;
        backdrop-filter: blur(8px);
    }
    .cand-card:hover {
        border-color: rgba(139,92,246,0.45);
        box-shadow: 0 8px 30px rgba(99,102,241,0.12);
        transform: translateY(-2px);
    }
    .cand-name {
        font-size: 1.18em;
        font-weight: 700;
        color: #f1f5f9;
        margin: 0 0 2px 0;
    }
    .cand-persona {
        font-size: 0.82em;
        font-weight: 500;
        color: #a78bfa;
        letter-spacing: 0.02em;
    }
    .cand-meta {
        font-size: 0.78em;
        color: #64748b;
        margin-top: 4px;
    }
    .score-pill {
        display: inline-block;
        padding: 5px 14px;
        border-radius: 8px;
        font-size: 0.82em;
        font-weight: 700;
    }
    .score-high { background: rgba(16,185,129,0.15); color: #34d399; border: 1px solid rgba(16,185,129,0.25); }
    .score-mid  { background: rgba(245,158,11,0.15); color: #fbbf24; border: 1px solid rgba(245,158,11,0.25); }
    .score-low  { background: rgba(239,68,68,0.15);  color: #f87171; border: 1px solid rgba(239,68,68,0.25); }

    .rank-circle {
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 44px;
        height: 44px;
        border-radius: 12px;
        font-weight: 800;
        font-size: 1.1em;
    }
    .rank-gold   { background: linear-gradient(135deg, #fbbf24, #f59e0b); color: #1e293b; }
    .rank-silver { background: linear-gradient(135deg, #94a3b8, #64748b); color: #f8fafc; }
    .rank-bronze { background: linear-gradient(135deg, #d97706, #b45309); color: #fefce8; }
    .rank-normal { background: rgba(51,65,85,0.6); color: #cbd5e1; border: 1px solid rgba(100,116,139,0.3); }

    /* ── Gem Card ── */
    .gem-card {
        background: linear-gradient(135deg, rgba(99,102,241,0.08), rgba(168,85,247,0.08));
        border: 1px solid rgba(139,92,246,0.25);
        border-radius: 16px;
        padding: 24px 28px;
        margin-bottom: 18px;
    }
    .gem-delta {
        font-size: 2.2em;
        font-weight: 900;
        background: linear-gradient(135deg, #34d399, #22d3ee);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    /* ── Status Badges ── */
    .badge { display: inline-block; padding: 4px 12px; border-radius: 8px; font-size: 0.78em; font-weight: 600; }
    .badge-pending { background: rgba(245,158,11,0.15); color: #fbbf24; border: 1px solid rgba(245,158,11,0.2); }
    .badge-accept  { background: rgba(16,185,129,0.15); color: #34d399; border: 1px solid rgba(16,185,129,0.2); }
    .badge-review  { background: rgba(59,130,246,0.15); color: #60a5fa; border: 1px solid rgba(59,130,246,0.2); }
    .badge-reject  { background: rgba(239,68,68,0.15);  color: #f87171; border: 1px solid rgba(239,68,68,0.2); }

    /* ── Stat Cards ── */
    .stat-card {
        background: rgba(30,41,59,0.5);
        border: 1px solid rgba(99,102,241,0.12);
        border-radius: 14px;
        padding: 20px 22px;
        text-align: center;
    }
    .stat-val { font-size: 2em; font-weight: 800; color: #e2e8f0; margin: 0; }
    .stat-lbl { font-size: 0.8em; color: #64748b; font-weight: 500; margin-top: 4px; }

    /* ── Hide Streamlit hamburger + footer ── */
    #MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; }
    .stDeployButton { display: none; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<style>
    html { scroll-behavior: smooth; }
    .stApp {
        background:
            radial-gradient(circle at 8% 10%, rgba(124,58,237,.34), transparent 28%),
            radial-gradient(circle at 82% 16%, rgba(6,182,212,.22), transparent 30%),
            radial-gradient(circle at 48% 88%, rgba(217,70,239,.14), transparent 26%),
            #050712 !important;
        animation: meshDrift 18s ease-in-out infinite alternate;
    }
    .stApp:after {
        content:"";
        position:fixed;
        inset:0;
        pointer-events:none;
        background-image:
            radial-gradient(circle, rgba(255,255,255,.34) 1px, transparent 1.4px),
            radial-gradient(circle, rgba(34,211,238,.24) 1px, transparent 1.8px);
        background-size: 90px 90px, 140px 140px;
        background-position: 0 0, 40px 70px;
        opacity:.18;
        animation: particles 32s linear infinite;
        z-index:0;
    }
    .main .block-container { position:relative; z-index:1; }
    @keyframes meshDrift {
        0% { background-position: 0 0, 0 0, 0 0; }
        100% { background-position: 60px -40px, -80px 40px, 20px 80px; }
    }
    @keyframes particles {
        from { transform: translate3d(0,0,0); }
        to { transform: translate3d(-120px,-160px,0); }
    }
    @keyframes revealUp {
        from { opacity:0; transform: translateY(26px) scale(.985); filter: blur(8px); }
        to { opacity:1; transform: translateY(0) scale(1); filter: blur(0); }
    }
    @keyframes rankReveal {
        0% { opacity:0; transform: translateY(14px); }
        45% { opacity:.45; transform: translateY(0); }
        100% { opacity:1; transform: translateY(0); }
    }
    @keyframes counterPop {
        0% { transform: translateY(12px); opacity:0; }
        100% { transform: translateY(0); opacity:1; }
    }
    @keyframes aiLoad {
        from { background-position: 0% 50%; }
        to { background-position: 200% 50%; }
    }
    section, .element-container, .stPlotlyChart, div[data-testid="stMetric"], .stDataFrame {
        animation: revealUp .7s cubic-bezier(.16,1,.3,1) both;
    }
    .hero-wrap { padding-top: 90px !important; padding-bottom: 58px !important; }
    .hero-title {
        font-size: clamp(4rem, 8vw, 8rem) !important;
        line-height:.88 !important;
        letter-spacing:-.04em !important;
    }
    .hero-sub { font-size:1.25rem !important; line-height:1.7 !important; max-width:720px !important; }
    .hero-wrap:after {
        transform: perspective(900px) rotateY(-12deg) rotateX(8deg);
        animation: parallaxFloat 8s ease-in-out infinite alternate;
    }
    @keyframes parallaxFloat {
        from { translate: 0 0; }
        to { translate: 0 -18px; }
    }
    .pipeline-strip, .journey-grid { gap:18px !important; margin:36px 0 !important; }
    .pipe-node, .journey-stat, .candidate-card, .gem-card, .dna-hero, div[data-testid="stMetric"] {
        backdrop-filter: blur(22px) saturate(150%);
        -webkit-backdrop-filter: blur(22px) saturate(150%);
        box-shadow: 0 30px 100px rgba(0,0,0,.28), inset 0 1px 0 rgba(255,255,255,.08) !important;
    }
    .pipe-node:hover, .journey-stat:hover, .candidate-card:hover, .gem-card:hover, .dna-hero:hover {
        transform: translateY(-6px) scale(1.01);
        border-color: rgba(34,211,238,.38) !important;
        box-shadow: 0 40px 130px rgba(34,211,238,.13), inset 0 1px 0 rgba(255,255,255,.12) !important;
    }
    .journey-value, .metric-value, .dna-score-value, .gem-delta {
        animation: counterPop .9s cubic-bezier(.16,1,.3,1) both;
    }
    .candidate-card {
        grid-template-columns: 72px 1.6fr .8fr .8fr .85fr !important;
        padding:24px !important;
        margin:18px 0 !important;
    }
    .rank-flow {
        display:flex;
        align-items:center;
        gap:10px;
        color:#cbd5e1;
        font-size:.78rem;
        font-weight:900;
        margin-top:10px;
    }
    .rank-flow span { animation: rankReveal .8s ease both; }
    .rank-flow .arrow { color:#22d3ee; animation-delay:.2s; }
    .rank-flow .ai { color:#a7f3d0; animation-delay:.35s; }
    .ai-loader {
        height:6px;
        border-radius:999px;
        background: linear-gradient(90deg, #8b5cf6, #22d3ee, #a78bfa, #8b5cf6);
        background-size:200% 100%;
        animation: aiLoad 1.4s linear infinite;
        box-shadow:0 0 34px rgba(34,211,238,.35);
    }
    .stButton > button {
        min-height:48px;
        font-weight:800 !important;
        letter-spacing:0 !important;
    }
    .stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] {
        border-radius:16px !important;
        background:rgba(15,23,42,.62) !important;
        border-color:rgba(148,163,184,.16) !important;
    }
    .block-container { padding-top: .75rem !important; }
    div[data-testid="stVerticalBlock"] { gap: .7rem !important; }
    .candidate-card { min-height: 118px !important; }
    .candidate-title { font-size: 1rem !important; }
    .metric-block .metric-value { font-size: 1.22rem !important; }
    .metric-block .metric-caption, .candidate-meta { font-size: .7rem !important; }
    div[data-testid="stPopover"] button { display: none !important; }
</style>
""", unsafe_allow_html=True)

# ─── Session State ────────────────────────────────────────────────────────────
st.markdown("""
<style>
    :root {
        --hc-bg: #070a12;
        --hc-panel: rgba(13, 18, 32, 0.74);
        --hc-border: rgba(148, 163, 184, 0.14);
        --hc-border-hot: rgba(139, 92, 246, 0.38);
        --hc-text: #f8fafc;
        --hc-muted: #94a3b8;
        --hc-faint: #64748b;
        --hc-purple: #8b5cf6;
        --hc-cyan: #22d3ee;
        --hc-green: #34d399;
        --hc-red: #fb7185;
        --hc-amber: #fbbf24;
    }

    .stApp {
        background:
            radial-gradient(circle at 18% 0%, rgba(139,92,246,0.23), transparent 34%),
            radial-gradient(circle at 85% 12%, rgba(34,211,238,0.14), transparent 30%),
            linear-gradient(180deg, #070a12 0%, #0b1020 45%, #060914 100%);
        color: var(--hc-text);
    }
    .stApp::before {
        content: "";
        position: fixed;
        inset: 0;
        pointer-events: none;
        background-image:
            linear-gradient(rgba(255,255,255,0.035) 1px, transparent 1px),
            linear-gradient(90deg, rgba(255,255,255,0.035) 1px, transparent 1px);
        background-size: 56px 56px;
        mask-image: linear-gradient(to bottom, rgba(0,0,0,0.65), transparent 70%);
    }
    .block-container { padding-top: 1.1rem !important; padding-bottom: 4rem !important; }

    @keyframes hcFadeUp {
        from { opacity: 0; transform: translateY(18px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes hcScan {
        from { transform: translateX(-40%); opacity: 0; }
        35% { opacity: 1; }
        to { transform: translateX(180%); opacity: 0; }
    }

    .hero-wrap {
        position: relative;
        text-align: left;
        padding: 64px 0 26px 0;
        animation: hcFadeUp .65s ease both;
    }
    .hero-wrap::after {
        content: "";
        position: absolute;
        right: 3%;
        top: 24px;
        width: min(420px, 36vw);
        height: 280px;
        border-radius: 28px;
        background:
            linear-gradient(135deg, rgba(139,92,246,0.20), rgba(34,211,238,0.08)),
            repeating-linear-gradient(90deg, rgba(255,255,255,0.09) 0 1px, transparent 1px 18px);
        border: 1px solid rgba(148,163,184,0.12);
        box-shadow: 0 30px 110px rgba(34,211,238,0.10);
        opacity: .8;
        z-index: -1;
    }
    .hero-badge {
        border-radius: 999px;
        background: rgba(15,23,42,0.72);
        color: #c4b5fd;
        border: 1px solid rgba(139,92,246,0.28);
        box-shadow: inset 0 1px 0 rgba(255,255,255,0.08), 0 12px 40px rgba(139,92,246,0.12);
    }
    .hero-title {
        max-width: 860px;
        font-size: clamp(3rem, 7vw, 6.6rem);
        letter-spacing: 0;
        line-height: .93;
        margin-bottom: 22px;
        background: linear-gradient(135deg, #ffffff 0%, #dbeafe 35%, #a78bfa 66%, #22d3ee 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .hero-sub {
        max-width: 780px;
        margin: 0 0 30px 0;
        color: #b6c2d4;
        font-size: 1.14rem;
    }
    .hero-actions {
        display: flex;
        flex-wrap: wrap;
        gap: 12px;
        margin: 20px 0 30px;
        animation: hcFadeUp .72s ease both;
    }
    .hero-cta {
        display: inline-flex;
        align-items: center;
        gap: 10px;
        padding: 13px 18px;
        border-radius: 14px;
        font-weight: 800;
        border: 1px solid rgba(255,255,255,0.12);
        background: linear-gradient(135deg, rgba(139,92,246,0.92), rgba(34,211,238,0.80));
        color: white;
        box-shadow: 0 18px 60px rgba(139,92,246,0.24);
    }
    .hero-cta.secondary {
        background: rgba(15,23,42,0.68);
        color: #dbeafe;
        box-shadow: none;
    }
    .pipeline-strip {
        display: grid;
        grid-template-columns: repeat(5, minmax(120px, 1fr));
        gap: 10px;
        margin: 18px 0 34px;
        animation: hcFadeUp .78s ease both;
    }
    .pipe-node {
        position: relative;
        min-height: 92px;
        padding: 14px;
        border-radius: 18px;
        background: linear-gradient(180deg, rgba(15,23,42,0.76), rgba(15,23,42,0.42));
        border: 1px solid var(--hc-border);
        overflow: hidden;
    }
    .pipe-node::before {
        content: "";
        position: absolute;
        top: 0;
        left: -60%;
        width: 45%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(34,211,238,0.18), transparent);
        animation: hcScan 4.2s ease-in-out infinite;
        animation-delay: var(--delay, 0s);
    }
    .pipe-kicker { color: var(--hc-cyan); font-size: .72rem; font-weight: 800; text-transform: uppercase; letter-spacing: .08em; }
    .pipe-title { color: var(--hc-text); font-size: .98rem; font-weight: 800; margin-top: 8px; }
    .pipe-copy { color: var(--hc-muted); font-size: .78rem; margin-top: 5px; line-height: 1.35; }
    .journey-grid {
        display: grid;
        grid-template-columns: repeat(4, minmax(0, 1fr));
        gap: 12px;
        margin: 12px 0 22px;
        animation: hcFadeUp .82s ease both;
    }
    .journey-stat, .stat-card {
        border-radius: 18px;
        background: linear-gradient(180deg, rgba(15,23,42,0.72), rgba(15,23,42,0.38));
        border: 1px solid var(--hc-border);
        box-shadow: inset 0 1px 0 rgba(255,255,255,0.06);
    }
    .journey-stat { padding: 18px 20px; }
    .journey-value { color: white; font-size: 2rem; font-weight: 900; line-height: 1; }
    .journey-label { color: var(--hc-muted); font-size: .78rem; font-weight: 700; margin-top: 8px; }
    .sec-hdr {
        border-left: 0;
        padding-left: 0;
        font-size: 1.08rem;
        letter-spacing: 0;
    }
    .sec-hdr::before {
        content: "";
        display: inline-block;
        width: 9px;
        height: 22px;
        margin-right: 12px;
        vertical-align: -5px;
        border-radius: 999px;
        background: linear-gradient(180deg, var(--hc-purple), var(--hc-cyan));
        box-shadow: 0 0 24px rgba(139,92,246,.45);
    }
    .candidate-card {
        position: relative;
        display: grid;
        grid-template-columns: 64px 1.45fr .85fr .85fr .8fr;
        gap: 18px;
        align-items: center;
        margin: 12px 0;
        padding: 18px;
        border-radius: 18px;
        background:
            linear-gradient(135deg, rgba(15,23,42,0.86), rgba(15,23,42,0.50)),
            radial-gradient(circle at top left, rgba(139,92,246,0.16), transparent 42%);
        border: 1px solid var(--hc-border);
        box-shadow: 0 18px 70px rgba(0,0,0,0.18);
        transition: transform .22s ease, border-color .22s ease, box-shadow .22s ease;
        overflow: hidden;
        animation: hcFadeUp .5s ease both;
    }
    .candidate-card:hover {
        transform: translateY(-3px);
        border-color: var(--hc-border-hot);
        box-shadow: 0 22px 90px rgba(139,92,246,0.14);
    }
    .candidate-avatar, .dna-avatar {
        display: grid;
        place-items: center;
        border-radius: 18px;
        background: linear-gradient(135deg, rgba(139,92,246,0.95), rgba(34,211,238,0.78));
        color: white;
        font-weight: 900;
        box-shadow: 0 12px 34px rgba(34,211,238,0.14);
    }
    .candidate-avatar { width: 52px; height: 52px; font-size: 1.05rem; }
    .candidate-title { color: var(--hc-text); font-size: 1.08rem; font-weight: 850; margin: 0 0 4px; }
    .candidate-sub { color: #c4b5fd; font-size: .82rem; font-weight: 750; margin: 0; }
    .candidate-meta { color: var(--hc-faint); font-size: .76rem; margin-top: 6px; }
    .candidate-stack { display: flex; flex-wrap: wrap; gap: 6px; margin-top: 10px; }
    .tiny-chip {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 4px 8px;
        border-radius: 999px;
        color: #cbd5e1;
        background: rgba(148,163,184,0.08);
        border: 1px solid rgba(148,163,184,0.10);
        font-size: .70rem;
        font-weight: 800;
    }
    .metric-block .metric-label { color: var(--hc-faint); font-size: .70rem; font-weight: 800; text-transform: uppercase; letter-spacing: .08em; }
    .metric-block .metric-value { color: white; font-size: 1.55rem; font-weight: 900; margin-top: 4px; }
    .metric-block .metric-caption { color: var(--hc-muted); font-size: .74rem; margin-top: 2px; }
    .gem-badge, .risk-badge {
        display: inline-flex;
        padding: 5px 10px;
        border-radius: 999px;
        font-size: .72rem;
        font-weight: 900;
    }
    .gem-badge { color: #a7f3d0; background: rgba(16,185,129,0.12); border: 1px solid rgba(16,185,129,0.22); }
    .risk-badge { color: #fecdd3; background: rgba(244,63,94,0.12); border: 1px solid rgba(244,63,94,0.18); }
    .dna-hero {
        display: grid;
        grid-template-columns: 92px 1fr auto;
        gap: 22px;
        align-items: center;
        padding: 24px;
        border-radius: 22px;
        border: 1px solid var(--hc-border);
        background:
            radial-gradient(circle at 12% 20%, rgba(139,92,246,0.22), transparent 38%),
            linear-gradient(135deg, rgba(15,23,42,0.88), rgba(15,23,42,0.48));
        box-shadow: 0 24px 90px rgba(0,0,0,0.20);
        margin-bottom: 18px;
        animation: hcFadeUp .55s ease both;
    }
    .dna-avatar { width: 78px; height: 78px; border-radius: 24px; font-size: 1.55rem; }
    .dna-name { color: white; font-size: 2rem; font-weight: 900; margin: 0; }
    .dna-persona { color: #c4b5fd; font-size: .95rem; font-weight: 800; margin-top: 5px; }
    .dna-meta { color: var(--hc-muted); font-size: .82rem; margin-top: 7px; }
    .dna-score { text-align: right; }
    .dna-score-value { color: white; font-size: 2.8rem; line-height: 1; font-weight: 950; }
    .dna-score-label { color: var(--hc-muted); font-size: .76rem; font-weight: 800; text-transform: uppercase; letter-spacing: .08em; margin-top: 6px; }
    .gem-card {
        border-radius: 22px;
        background:
            radial-gradient(circle at top left, rgba(34,211,238,0.15), transparent 42%),
            linear-gradient(135deg, rgba(15,23,42,0.82), rgba(17,24,39,0.54));
        border: 1px solid rgba(34,211,238,0.18);
    }
    .gem-delta { font-size: 2.6rem; }
    .stButton > button {
        border-radius: 12px !important;
        border: 1px solid rgba(148,163,184,0.14) !important;
        background: rgba(15,23,42,0.44) !important;
        color: #dbeafe !important;
        transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease !important;
    }
    .stButton > button[kind="primary"], .stButton > button[data-testid="baseButton-primary"] {
        background: linear-gradient(135deg, rgba(139,92,246,0.94), rgba(34,211,238,0.80)) !important;
        color: white !important;
        border-color: rgba(255,255,255,0.16) !important;
        box-shadow: 0 14px 44px rgba(139,92,246,0.22) !important;
    }
    .stButton > button:hover {
        transform: translateY(-1px);
        border-color: rgba(139,92,246,0.45) !important;
        box-shadow: 0 12px 36px rgba(139,92,246,0.16) !important;
    }
    div[data-testid="stMetric"] {
        border: 1px solid var(--hc-border);
        background: rgba(15,23,42,0.54);
        border-radius: 16px;
        padding: 14px 16px;
    }
    div[data-testid="stDataFrame"] {
        border-radius: 16px;
        overflow: hidden;
        border: 1px solid var(--hc-border);
    }
    hr { border-color: rgba(148,163,184,0.10) !important; }
    @media (max-width: 900px) {
        .pipeline-strip, .journey-grid, .candidate-card, .dna-hero { grid-template-columns: 1fr; }
        .dna-score { text-align: left; }
        .hero-wrap::after { display: none; }
    }
</style>
""", unsafe_allow_html=True)

for key, default in [
    ("active_job_id", None), ("active_job_title", None),
    ("selected_candidate_id", None), ("benchmark_candidate_id", None),
    ("current_page", "home"),
    ("weights", {
        "semantic_fit": 0.25, "skill_fit": 0.20, "credibility_fit": 0.15,
        "growth_fit": 0.15, "intent_fit": 0.10, "goal_fit": 0.10,
        "hidden_gem_fit": 0.05, "diversity_enabled": True
    })
]:
    if key not in st.session_state:
        st.session_state[key] = default

# ─── Helpers ──────────────────────────────────────────────────────────────────
def fetch_candidates(skill=None, persona=None, max_risk=None, benchmark_id=None):
    if not st.session_state.active_job_id:
        return []
    params = {}
    if skill: params["skill"] = skill
    if persona: params["persona"] = persona
    if max_risk is not None: params["max_risk"] = max_risk
    if benchmark_id: params["benchmark_id"] = benchmark_id
    try:
        r = requests.get(f"{BACKEND_URL}/jobs/{st.session_state.active_job_id}/candidates", params=params, timeout=10)
        return r.json() if r.status_code == 200 else []
    except Exception:
        return []

def clamp_score(value):
    try:
        return max(0.0, min(100.0, float(value)))
    except (TypeError, ValueError):
        return 0.0

def initials(name):
    parts = [p for p in str(name).replace(".", " ").split() if p]
    if not parts:
        return "AI"
    return "".join(p[0].upper() for p in parts[:2])

def top_skill_chips(skills, limit=3):
    if not isinstance(skills, dict):
        return ""
    ranked = sorted(skills.items(), key=lambda item: item[1], reverse=True)[:limit]
    return "".join(f"<span class='tiny-chip'>{skill}</span>" for skill, _ in ranked)

def risk_summary(c):
    risks = []
    if c.get("job_hopping_risk", 0) > 0:
        risks.append("Job hopping")
    if c.get("skill_inflation_risk", 0) >= 50:
        risks.append("Skill inflation")
    if c.get("seniority_mismatch_risk", 0) > 0:
        risks.append("Title mismatch")
    return risks

def score_class(val):
    if val >= 75: return "score-high"
    if val >= 50: return "score-mid"
    return "score-low"

def rank_class(rank):
    if rank == 1: return "rank-gold"
    if rank == 2: return "rank-silver"
    if rank == 3: return "rank-bronze"
    return "rank-normal"

def go_to(page, **kwargs):
    st.session_state.current_page = page
    for k, v in kwargs.items():
        st.session_state[k] = v

def get_badge_html(status):
    cls = {"Accept": "badge-accept", "Review Later": "badge-review", "Reject": "badge-reject"}.get(status, "badge-pending")
    lbl = status if status != "Pending" else "Pending"
    return f"<span class='badge {cls}'>{lbl}</span>"

# ─── Navigation Bar ───────────────────────────────────────────────────────────
def render_nav():
    pages = [
        ("home", "Home"),
        ("job_intent", "Job DNA"),
        ("rankings", "Rankings"),
        ("gems", "Hidden Gems"),
    ]
    has_job = st.session_state.active_job_id is not None
    cols = st.columns(len(pages))
    for i, (key, label) in enumerate(pages):
        with cols[i]:
            disabled = not has_job and key != "home"
            is_active = st.session_state.current_page in (key,) or (key == "rankings" and st.session_state.current_page == "candidate_detail")
            btn_type = "primary" if is_active else "secondary"
            if st.button(label, key=f"nav_{key}", use_container_width=True, type=btn_type, disabled=disabled):
                go_to(key)
                st.rerun()

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: HOME
# ═══════════════════════════════════════════════════════════════════════════════
def page_home():
    # Hero
    st.markdown("""
    <div class="hero-wrap">
        <div class="hero-badge">AI Hiring Intelligence Platform</div>
        <h1 class="hero-title">Find the talent everyone else misses.</h1>
        <p class="hero-sub">
            AI that understands hiring intent, verifies candidate capability, and uncovers hidden potential beyond keywords.
        </p>
        <div class="hero-actions">
            <span class="hero-cta">Upload Job Description</span>
            <span class="hero-cta secondary">Upload Candidate Pool</span>
        </div>
    </div>
    <div class="pipeline-strip">
        <div class="pipe-node" style="--delay:0s;"><div class="pipe-kicker">Step 01</div><div class="pipe-title">Job Description</div><div class="pipe-copy">Capture role context, outcomes, and must-have signals.</div></div>
        <div class="pipe-node" style="--delay:.25s;"><div class="pipe-kicker">Step 02</div><div class="pipe-title">Job DNA</div><div class="pipe-copy">Decode archetypes, hidden intent, and skill priorities.</div></div>
        <div class="pipe-node" style="--delay:.5s;"><div class="pipe-kicker">Step 03</div><div class="pipe-title">Candidate DNA</div><div class="pipe-copy">Parse resumes into capability, growth, credibility, and risk.</div></div>
        <div class="pipe-node" style="--delay:.75s;"><div class="pipe-kicker">Step 04</div><div class="pipe-title">Hidden Gems</div><div class="pipe-copy">Find adjacent-skill candidates keyword systems miss.</div></div>
        <div class="pipe-node" style="--delay:1s;"><div class="pipe-kicker">Step 05</div><div class="pipe-title">Ranked Shortlist</div><div class="pipe-copy">Explainable recommendations for recruiter review.</div></div>
    </div>
    <div class="journey-grid">
        <div class="journey-stat"><div class="journey-value">9</div><div class="journey-label">AI analysis engines</div></div>
        <div class="journey-stat"><div class="journey-value">100+</div><div class="journey-label">resumes in demo mode</div></div>
        <div class="journey-stat"><div class="journey-value">5</div><div class="journey-label">guided hiring stages</div></div>
        <div class="journey-stat"><div class="journey-value">0</div><div class="journey-label">keyword-only decisions</div></div>
    </div>
    """, unsafe_allow_html=True)

    # ── Job Description Upload ──
    st.markdown("<div class='sec-hdr'>📄 Step 1 · Define the Role</div>", unsafe_allow_html=True)
    col1, col2 = st.columns([2, 1], gap="large")
    with col1:
        jd_title = st.text_input("Job Title", value="AI Product Engineer", placeholder="e.g. Senior AI Product Engineer", label_visibility="collapsed")
        jd_text = st.text_area("Job Description", height=220, value="""We are seeking a Senior AI Product Engineer to design and deploy our enterprise-grade RAG and search pipelines.

Must-have requirements:
- Expert level Python coding skills.
- Direct building of RAG structures, LLM pipelines, and Vector DB integrations.
- Experience with Embeddings models and similarity search matching.

Nice-to-have capabilities:
- Deployed production architectures on AWS using Docker or Kubernetes containers.
- Backend API styling using FastAPI and Postgres.

Primary Goals:
- Deploy production AI systems scaling to millions of requests.
- Build enterprise search systems.
- Optimize LLM latency and prompt costs.""", label_visibility="collapsed")

    with col2:
        st.markdown("")
        st.markdown("")
        st.markdown("##### 🎯 Quick Actions")
        if st.button("⚡ Initialize Job Session", use_container_width=True, type="primary"):
            if jd_title and jd_text:
                with st.spinner("Analyzing job intent & mapping to Knowledge Base..."):
                    try:
                        res = requests.post(f"{BACKEND_URL}/jobs", json={"title": jd_title, "description": jd_text})
                        if res.status_code == 200:
                            data = res.json()
                            st.session_state.active_job_id = data["job_id"]
                            st.session_state.active_job_title = data["title"]
                            st.rerun()
                    except Exception as e:
                        st.error(f"Connection error: {e}")
            else:
                st.warning("Please fill in both title and description.")

        if st.session_state.active_job_id:
            st.success(f"✅ Active: **{st.session_state.active_job_title}**")
            if st.button("🗑️ Clear Session", use_container_width=True):
                for k in ["active_job_id", "active_job_title", "selected_candidate_id", "benchmark_candidate_id"]:
                    st.session_state[k] = None
                st.session_state.current_page = "home"
                st.rerun()

    # ── Resume Upload ──
    if st.session_state.active_job_id:
        st.markdown("")
        st.markdown("<div class='sec-hdr'>📁 Step 2 · Upload Candidate Resumes</div>", unsafe_allow_html=True)
        col_a, col_b = st.columns(2, gap="large")
        with col_a:
            st.markdown("**🚀 Demo Mode** — Load 100 pre-generated resumes with hidden gems, job hoppers, and skill-inflated profiles to showcase the AI.")
            if st.button("Load Demo Dataset (100 Resumes)", use_container_width=True, type="primary"):
                demo_zip = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "candidates.zip")
                if not os.path.exists(demo_zip):
                    try:
                        import subprocess
                        subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.dirname(__file__)), "scripts", "generate_demo_data.py")], check=True)
                    except Exception as e:
                        st.error(f"Could not generate demo data: {e}")
                if os.path.exists(demo_zip):
                    with open(demo_zip, 'rb') as f:
                        files = {"file": ("candidates.zip", f.read(), "application/zip")}
                    res = requests.post(f"{BACKEND_URL}/jobs/{st.session_state.active_job_id}/upload", files=files)
                    if res.status_code == 200:
                        st.info("✅ Demo resumes uploaded! Processing started...")
                else:
                    st.error("Demo file not found.")

        with col_b:
            st.markdown("**📤 Upload Your Own** — ZIP file containing PDF resumes.")
            uploaded = st.file_uploader("Upload ZIP", type=["zip"], label_visibility="collapsed")
            if uploaded and st.button("Process Uploaded ZIP", use_container_width=True):
                files = {"file": (uploaded.name, uploaded.getvalue(), "application/zip")}
                res = requests.post(f"{BACKEND_URL}/jobs/{st.session_state.active_job_id}/upload", files=files)
                if res.status_code == 200:
                    st.success("ZIP uploaded! Processing started.")

        # ── Processing status ──
        try:
            status = requests.get(f"{BACKEND_URL}/jobs/{st.session_state.active_job_id}/status", timeout=5).json()
        except Exception:
            status = {"status": "idle", "progress": 0, "total_resumes": 0}

        if status["status"] == "processing":
            st.markdown("")
            prog = status["progress"]
            st.markdown("<div class='ai-loader'></div>", unsafe_allow_html=True)
            st.progress(prog / 100.0)
            st.info(f"⏳ Processing... **{prog}%** ({int(status['total_resumes'] * prog / 100)}/{status['total_resumes']} resumes)")
            time.sleep(2)
            st.rerun()
        elif status["status"] == "completed":
            st.markdown("")
            st.balloons()
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown(f"<div class='stat-card'><p class='stat-val'>{status['total_resumes']}</p><p class='stat-lbl'>Candidates Analyzed</p></div>", unsafe_allow_html=True)
            with c2:
                st.markdown(f"<div class='stat-card'><p class='stat-val'>~{round(status['total_resumes']*0.4,1)} hrs</p><p class='stat-lbl'>Recruiter Hours Saved</p></div>", unsafe_allow_html=True)
            with c3:
                st.markdown("<div class='stat-card'><p class='stat-val'>9 Engines</p><p class='stat-lbl'>AI Modules Executed</p></div>", unsafe_allow_html=True)
            st.markdown("")
            if st.button("🚀 View Candidate Rankings →", use_container_width=True, type="primary"):
                go_to("rankings")
                st.rerun()

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: JOB DNA
# ═══════════════════════════════════════════════════════════════════════════════
def page_job_intent():
    st.markdown("<h2 style='margin-bottom:4px;'>🧬 Job Intent DNA</h2>", unsafe_allow_html=True)
    st.caption("What the company *actually* wants — extracted from the JD and enriched by the Role Knowledge Base.")
    st.divider()
    try:
        job = requests.get(f"{BACKEND_URL}/jobs/{st.session_state.active_job_id}").json()
    except Exception:
        st.error("Cannot connect to backend.")
        return

    col1, col2 = st.columns([1, 1], gap="large")
    with col1:
        st.markdown("<div class='sec-hdr'>Role Archetype Breakdown</div>", unsafe_allow_html=True)
        archs = job["role_archetypes"]
        fig = px.pie(names=list(archs.keys()), values=list(archs.values()), hole=0.45,
                     color_discrete_sequence=["#818cf8","#a78bfa","#c084fc","#f472b6","#fb923c","#34d399"])
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#e2e8f0",
                          legend=dict(orientation="h", y=-0.15), margin=dict(t=10, b=20))
        fig.update_traces(textinfo="label+percent", textfont_size=12)
        st.plotly_chart(fig, use_container_width=True)

        st.markdown("<div class='sec-hdr'>Hidden Hiring Intent</div>", unsafe_allow_html=True)
        intent = job["hidden_intent"]
        sorted_intent = dict(sorted(intent.items(), key=lambda x: x[1]))
        fig2 = px.bar(x=list(sorted_intent.values()), y=list(sorted_intent.keys()), orientation="h",
                      color=list(sorted_intent.values()), color_continuous_scale=["#334155","#6366f1","#a78bfa"])
        fig2.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="#e2e8f0",
                           coloraxis_showscale=False, margin=dict(t=10, b=10), xaxis_title="Weight %", yaxis_title="")
        st.plotly_chart(fig2, use_container_width=True)

    with col2:
        st.markdown("<div class='sec-hdr'>Business Goals & Outcomes</div>", unsafe_allow_html=True)
        for g in job["goals"]:
            st.markdown(f"""<div style="background:rgba(99,102,241,0.08); border:1px solid rgba(99,102,241,0.18); border-radius:10px; padding:14px 18px; margin-bottom:10px;">
                <span style="color:#a78bfa; font-weight:600;">🎯 Goal</span><br><span style="color:#e2e8f0;">{g}</span></div>""", unsafe_allow_html=True)

        st.markdown("<div class='sec-hdr'>Skills DNA</div>", unsafe_allow_html=True)
        sc1, sc2 = st.columns(2)
        with sc1:
            st.markdown("##### ✅ Must-Have")
            for s in job["must_have"]:
                st.markdown(f"<span style='display:inline-block; background:rgba(16,185,129,0.12); color:#34d399; border:1px solid rgba(16,185,129,0.2); border-radius:8px; padding:5px 14px; margin:3px 4px; font-size:0.88em; font-weight:600;'>{s}</span>", unsafe_allow_html=True)
        with sc2:
            st.markdown("##### 💡 Nice-To-Have")
            for s in job["nice_to_have"]:
                st.markdown(f"<span style='display:inline-block; background:rgba(99,102,241,0.12); color:#818cf8; border:1px solid rgba(99,102,241,0.2); border-radius:8px; padding:5px 14px; margin:3px 4px; font-size:0.88em; font-weight:600;'>{s}</span>", unsafe_allow_html=True)

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: RANKINGS
# ═══════════════════════════════════════════════════════════════════════════════
def page_rankings():
    st.markdown("<h2 style='margin:0 0 8px 0;'>Candidate Rankings</h2>", unsafe_allow_html=True)

    # ── Preset buttons ──
    pc = st.columns(4)
    presets = [
        ("Balanced", {"semantic_fit":0.25,"skill_fit":0.20,"credibility_fit":0.15,"growth_fit":0.15,"intent_fit":0.10,"goal_fit":0.10,"hidden_gem_fit":0.05,"diversity_enabled":True}),
        ("Skills First", {"semantic_fit":0.10,"skill_fit":0.50,"credibility_fit":0.10,"growth_fit":0.05,"intent_fit":0.10,"goal_fit":0.10,"hidden_gem_fit":0.05,"diversity_enabled":True}),
        ("Growth", {"semantic_fit":0.15,"skill_fit":0.10,"credibility_fit":0.10,"growth_fit":0.35,"intent_fit":0.05,"goal_fit":0.05,"hidden_gem_fit":0.20,"diversity_enabled":True}),
        ("Intent", {"semantic_fit":0.15,"skill_fit":0.15,"credibility_fit":0.15,"growth_fit":0.05,"intent_fit":0.40,"goal_fit":0.05,"hidden_gem_fit":0.05,"diversity_enabled":True}),
    ]
    for i, (label, w) in enumerate(presets):
        with pc[i]:
            if st.button(label, use_container_width=True):
                st.session_state.weights = w
                requests.post(f"{BACKEND_URL}/jobs/{st.session_state.active_job_id}/recompute_rankings", json=w)
                st.rerun()
    # ── Filters ──
    all_candidates = fetch_candidates()
    fc1, fc2, fc3, fc4 = st.columns(4)
    with fc1:
        skill_filter = st.text_input("Skill", placeholder="Docker, RAG")
    with fc2:
        persona_options = ["All"] + sorted({c["persona"] for c in all_candidates if c.get("persona")})
        persona_filter = st.selectbox("Persona", persona_options)
    with fc3:
        risk_filter = st.slider("Max Risk", 0, 100, 100)
    with fc4:
        risk_focus = st.selectbox(
            "Risk Type",
            ["All", "Job Hopping", "Skill Inflation", "Title Mismatch"]
        )

    p_filt = None if persona_filter == "All" else persona_filter
    s_filt = skill_filter if skill_filter else None
    candidates = fetch_candidates(skill=s_filt, persona=p_filt, max_risk=risk_filter)
    if risk_focus == "Job Hopping":
        candidates = [c for c in candidates if c.get("job_hopping_risk", 0) > 0]
    elif risk_focus == "Skill Inflation":
        candidates = [c for c in candidates if c.get("skill_inflation_risk", 0) > 0]
    elif risk_focus == "Title Mismatch":
        candidates = [c for c in candidates if c.get("seniority_mismatch_risk", 0) > 0]

    if not all_candidates:
        st.info("No candidates found. Upload resumes on the Home page first.")
        return
    if not candidates:
        st.warning("No candidates match the selected filters.")
        return

    # ── Export ──
    df = pd.DataFrame([{
        "Rank": c["ai_rank"], "ATS Rank": c["traditional_rank"], "Name": c["candidate_name"],
        "Persona": c["persona"], "Score": c["final_score"], "Success%": c["success_probability"],
        "Readiness": c["readiness_score"], "Credibility": c["credibility_score"],
        "Growth": c["growth_score"], "Risk (Avg)": round((c["job_hopping_risk"]+c["skill_inflation_risk"]+c["seniority_mismatch_risk"])/3),
        "Status": c["status"]
    } for c in candidates])
    st.download_button("Export CSV", df.to_csv(index=False), "shortlist.csv", "text/csv", use_container_width=True)

    # ── Candidate Cards ──
    for c in candidates:
        rank = c["ai_rank"]
        sc = c["final_score"]
        badge = get_badge_html(c["status"])
        skills_html = top_skill_chips(c.get("skills", {}))
        risks = risk_summary(c)
        risk_html = "".join(f"<span class='risk-badge'>{r}</span>" for r in risks[:2])
        if not risk_html:
            risk_html = "<span class='tiny-chip'>Low risk</span>"
        gem_delta = c["traditional_rank"] - c["ai_rank"]
        gem_html = "<span class='gem-badge'>Hidden Gem</span>" if gem_delta > 10 else "<span class='tiny-chip'>Standard fit</span>"

        st.markdown(f"""
        <div class="candidate-card">
            <div class="candidate-avatar">{initials(c['candidate_name'])}</div>
            <div>
                <p class="candidate-title">{c['candidate_name']}</p>
                <p class="candidate-sub">{c['persona']}</p>
                <div class="candidate-meta">{c['email']} · {c['location']} · ATS #{c['traditional_rank']}</div>
                <div class="rank-flow"><span>ATS #{c['traditional_rank']}</span><span class="arrow">→</span><span class="ai">AI #{c['ai_rank']}</span></div>
                <div class="candidate-stack">{skills_html}</div>
            </div>
            <div class="metric-block">
                <div class="metric-label">AI Score</div>
                <div class="metric-value">{sc}%</div>
                <div class="metric-caption">Rank #{rank}</div>
            </div>
            <div class="metric-block">
                <div class="metric-label">Confidence</div>
                <div class="metric-value">{c['success_probability']}%</div>
                <div class="metric-caption">Readiness {c['readiness_score']}%</div>
            </div>
            <div>
                <div class="candidate-stack">{gem_html}{risk_html}</div>
                <div style="margin-top:10px;">{badge}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        if st.button("Inspect candidate DNA →", key=f"ins_{c['candidate_id']}", use_container_width=True):
            go_to("candidate_detail", selected_candidate_id=c["candidate_id"])
            st.rerun()

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: CANDIDATE DETAIL
# ═══════════════════════════════════════════════════════════════════════════════
def page_candidate_detail():
    # Back button
    if st.button("← Back to Rankings"):
        go_to("rankings")
        st.rerun()

    candidates = fetch_candidates()
    cand = next((c for c in candidates if c["candidate_id"] == st.session_state.selected_candidate_id), None)
    if not cand:
        st.error("Candidate not found.")
        return

    # ── Header ──
    st.markdown(f"""
    <div class="dna-hero">
        <div class="dna-avatar">{initials(cand['candidate_name'])}</div>
        <div>
            <p class="dna-name">{cand['candidate_name']}</p>
            <div class="dna-persona">{cand['persona']}</div>
            <div class="dna-meta">{cand['email']} · {cand['phone']} · {cand['location']}</div>
            <div class="candidate-stack" style="margin-top:12px;">{top_skill_chips(cand.get('skills', {}), 5)}</div>
        </div>
        <div class="dna-score">
            <div class="dna-score-value">{cand['final_score']}%</div>
            <div class="dna-score-label">Candidate DNA Fit</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Score Cards ──
    mc = st.columns(5)
    metrics = [
        ("AI Rank", f"#{cand['ai_rank']}", f"ATS #{cand['traditional_rank']}"),
        ("Fit Score", f"{cand['final_score']}%", None),
        ("Success Prob.", f"{cand['success_probability']}%", None),
        ("Readiness", f"{cand['readiness_score']}%", None),
        ("Credibility", f"{cand['credibility_score']}/100", None),
    ]
    for i, (lbl, val, delta) in enumerate(metrics):
        with mc[i]:
            st.metric(lbl, val, delta)

    st.divider()
    col_l, col_r = st.columns([1, 1], gap="large")

    with col_l:
        # ── Radar chart ──
        st.markdown("<div class='sec-hdr'>DNA Fit Radar</div>", unsafe_allow_html=True)
        cats = ['Semantic', 'Skill', 'Outcome', 'Credibility', 'Growth', 'Intent', 'Hidden Gem']
        vals = [
            clamp_score(cand.get('semantic_fit', 0) * 100),
            clamp_score(cand.get('skill_fit', 0) * 100),
            clamp_score(cand.get('goal_fit', 0) * 100),
            clamp_score(cand.get('credibility_score', 0)),
            clamp_score(cand.get('growth_score', 0)),
            clamp_score(cand.get('intent_score', 0)),
            clamp_score(cand.get('hidden_gem_score', 0)),
        ]
        radar_cats = cats + [cats[0]]
        radar_vals = vals + [vals[0]]
        fig = go.Figure(data=go.Scatterpolar(r=radar_vals, theta=radar_cats, fill='toself',
            mode='lines+markers', line=dict(color='#8b5cf6', width=2),
            marker=dict(size=7, color='#c4b5fd'), fillcolor='rgba(139,92,246,0.22)'))
        fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0,100], gridcolor="rgba(100,116,139,0.2)"),
            angularaxis=dict(gridcolor="rgba(100,116,139,0.2)"), bgcolor="rgba(15,23,42,0.35)"),
            showlegend=False, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font_color="#e2e8f0", margin=dict(l=50,r=50,t=30,b=30), height=350)
        st.plotly_chart(fig, use_container_width=True, key=f"radar_{cand['candidate_id']}")

        # ── Verified skills ──
        st.markdown("<div class='sec-hdr'>Skill Verification Matrix</div>", unsafe_allow_html=True)
        vs_data = []
        for skill, conf in cand["skills"].items():
            v = cand["verified_skills"].get(skill, 0)
            vs_data.append({"Skill": skill, "Claimed %": int(conf*100), "Verified %": v, "Gap": int(conf*100) - v})
        st.dataframe(pd.DataFrame(vs_data), hide_index=True, use_container_width=True)

    with col_r:
        # ── Why Selected ──
        st.markdown("<div class='sec-hdr'>Why Selected</div>", unsafe_allow_html=True)
        for r in cand.get("reasons", ["No specific reasons computed."]):
            st.markdown(f"<div style='background:rgba(16,185,129,0.08); border-left:3px solid #34d399; padding:10px 14px; border-radius:0 8px 8px 0; margin-bottom:8px; color:#e2e8f0; font-size:0.92em;'>{r}</div>", unsafe_allow_html=True)

        # ── Risks ──
        st.markdown("<div class='sec-hdr'>Risk Assessment</div>", unsafe_allow_html=True)
        for r in cand.get("risks", ["Low overall risk profile."]):
            st.markdown(f"<div style='background:rgba(239,68,68,0.08); border-left:3px solid #f87171; padding:10px 14px; border-radius:0 8px 8px 0; margin-bottom:8px; color:#e2e8f0; font-size:0.92em;'>{r}</div>", unsafe_allow_html=True)

        rc1, rc2, rc3 = st.columns(3)
        with rc1: st.metric("Job Hopping", f"{cand['job_hopping_risk']}%")
        with rc2: st.metric("Skill Inflation", f"{cand['skill_inflation_risk']}%")
        with rc3: st.metric("Title Mismatch", f"{cand['seniority_mismatch_risk']}%")

        risk_shortcuts = [
            ("Show Job Hopping", "job_hopping_risk"),
            ("Show Skill Inflation", "skill_inflation_risk"),
            ("Show Title Mismatch", "seniority_mismatch_risk"),
        ]
        sc_cols = st.columns(3)
        for idx, (label, field) in enumerate(risk_shortcuts):
            target = next((c for c in candidates if c.get(field, 0) > 0), None)
            with sc_cols[idx]:
                if st.button(label, key=f"risk_jump_{field}", use_container_width=True, disabled=target is None):
                    go_to("candidate_detail", selected_candidate_id=target["candidate_id"])
                    st.rerun()

        # ── Resume Quality ──
        st.markdown("<div class='sec-hdr'>Resume Quality</div>", unsafe_allow_html=True)
        st.metric("Quality Score", f"{cand['resume_quality_score']}/100")
        if cand["quality_issues"]:
            for iss in cand["quality_issues"]:
                st.markdown(f"- ❌ {iss}")
        else:
            st.markdown("- ✅ No structural issues.")

        # ── Recruiter Action ──
        st.markdown("<div class='sec-hdr'>Recruiter Decision</div>", unsafe_allow_html=True)
        opts = ["Pending", "Accept", "Review Later", "Reject"]
        action = st.radio("Decision", opts, index=opts.index(cand["status"]) if cand["status"] in opts else 0, horizontal=True, label_visibility="collapsed")
        feedback = st.text_area("Notes", value=cand.get("feedback") or "", placeholder="Enter interview notes, reasoning...", label_visibility="collapsed")
        if st.button("💾 Save Decision", use_container_width=True, type="primary"):
            try:
                requests.post(f"{BACKEND_URL}/candidates/{cand['candidate_id']}/action", json={"status": action, "feedback": feedback})
                st.success("Decision saved!")
                time.sleep(1)
                st.rerun()
            except Exception as e:
                st.error(str(e))

# ═══════════════════════════════════════════════════════════════════════════════
# PAGE: HIDDEN GEMS
# ═══════════════════════════════════════════════════════════════════════════════
def page_gems():
    st.markdown("<h2 style='margin-bottom:4px;'>💎 Hidden Gem Discovery</h2>", unsafe_allow_html=True)
    st.caption("Candidates that traditional ATS keyword filters would miss — but our AI skill graph and growth models flagged as high-potential.")
    st.divider()

    candidates = fetch_candidates()
    gems = [c for c in candidates if (c["traditional_rank"] - c["ai_rank"]) > 10]
    gems.sort(key=lambda x: x["traditional_rank"] - x["ai_rank"], reverse=True)

    if not gems:
        st.info("No significant ATS deltas detected. All candidates rank similarly to keyword-based matching.")
        return

    # ── The hero message ──
    st.markdown("""
    <div class="gem-card" style="padding:30px 34px; text-align:center; margin-bottom:30px;">
        <p class="pipe-kicker">Signature AI Moment</p>
        <p style="font-size:2.1rem; line-height:1.08; font-weight:900; color:#fff; margin:8px 0 12px;">
            Traditional filters missed them. HireCopilot found the signal.
        </p>
        <p style="font-size:1rem; color:#94a3b8; max-width:760px; margin:0 auto;">
            We compare ATS rank against AI rank, then explain the adjacent skills, verified evidence,
            growth trajectory, and outcome match behind each rescue.
        </p>
    </div>
    """, unsafe_allow_html=True)

    try:
        job = requests.get(f"{BACKEND_URL}/jobs/{st.session_state.active_job_id}").json()
    except Exception:
        job = {"must_have": []}

    for gem in gems[:8]:
        delta = gem["traditional_rank"] - gem["ai_rank"]
        missing = [s for s in job.get("must_have", []) if s.lower() not in {sk.lower() for sk in gem["skills"].keys()}]

        st.markdown(f"""
        <div class="gem-card">
            <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap;">
                <div>
                    <p class="pipe-kicker">Hidden Gem Detected</p>
                    <p class="cand-name" style="font-size:1.25em;">{gem['candidate_name']}</p>
                    <p class="cand-persona">{gem['persona']}</p>
                </div>
                <div style="text-align:right;">
                    <p class="gem-delta">+{delta} ranks</p>
                    <p style="color:#94a3b8; font-size:0.85em;">ATS #{gem['traditional_rank']} → AI #{gem['ai_rank']}</p>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        gc1, gc2 = st.columns([1.2, 1])
        with gc1:
            st.markdown("**✅ Why the AI Rescued Them:**")
            for r in gem.get("reasons", []):
                st.markdown(f"&nbsp;&nbsp;&nbsp;&nbsp;{r}")
        with gc2:
            st.markdown("**❌ Why Traditional ATS Failed:**")
            if missing:
                st.markdown(f"&nbsp;&nbsp;&nbsp;&nbsp;Missing keywords: **{', '.join(missing)}**")
            else:
                st.markdown("&nbsp;&nbsp;&nbsp;&nbsp;Low keyword frequency vs. other candidates.")
            st.markdown("&nbsp;&nbsp;&nbsp;&nbsp;🔗 AI detected strong adjacent skill vectors.")

        mc = st.columns(4)
        with mc[0]: st.metric("Score", f"{gem['final_score']}%")
        with mc[1]: st.metric("Success", f"{gem['success_probability']}%")
        with mc[2]: st.metric("Growth", f"{gem['growth_score']}/100")
        with mc[3]: st.metric("Gem Score", f"{gem['hidden_gem_score']}/100")
        st.divider()

# ═══════════════════════════════════════════════════════════════════════════════
# ROUTER
# ═══════════════════════════════════════════════════════════════════════════════
render_nav()

page = st.session_state.current_page
if page == "home":
    page_home()
elif page == "job_intent":
    page_job_intent()
elif page == "rankings":
    page_rankings()
elif page == "candidate_detail":
    page_candidate_detail()
elif page == "gems":
    page_gems()
