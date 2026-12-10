import html
import subprocess
import uuid
from pathlib import Path

import streamlit as st

from config import UPLOAD_DIR
from backend.services.language_registry import (
    get_supported_languages,
    get_available_voices,
)
from backend.pipelines.full_video_translation_pipeline import (
    run_full_video_translation,
)


# -----------------------------------------------------------------------------
# Page configuration
# -----------------------------------------------------------------------------
st.set_page_config(
    page_title="AI Universal Video Translator",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# -----------------------------------------------------------------------------
# Screenshot-matched green UI theme
# -----------------------------------------------------------------------------
CUSTOM_CSS = r"""
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;650;700;750;800&display=swap');

:root {
    color-scheme: light;
    /* Force Streamlit/BaseWeb widgets to use a light professional theme even
       when the browser or a previous Streamlit config prefers dark mode. */
    --primary-color: #0b8b49;
    --background-color: #eff7f5;
    --secondary-background-color: #ffffff;
    --text-color: #10251b;
    --border-color: #cfe1d6;
    --green-950: #003f1c;
    --green-900: #005b25;
    --green-800: #087b31;
    --green-700: #07953d;
    --green-600: #0aaa42;
    --green-100: #e6f7eb;
    --green-050: #f1faf4;
    --ink: #071d11;
    --body: #10251b;
    --muted: #53665c;
    --line: #d5e5dc;
    --page: #eff7f5;
    --white: #ffffff;
    --shadow: 0 5px 16px rgba(16, 67, 43, .10);
}

html, body, [class*="css"], .stApp {
    font-family: 'Inter', Arial, sans-serif !important;
    color: var(--body) !important;
    -webkit-font-smoothing: antialiased;
    text-rendering: optimizeLegibility;
}
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
    background: var(--page) !important;
}
header[data-testid="stHeader"] { background: transparent !important; }
#MainMenu, footer { visibility: hidden; }
[data-testid="stToolbar"] { visibility: hidden; height: 0; }
.block-container {
    max-width: 1536px !important;
    padding: 0 30px 24px !important;
}

/* Full-width green brand bar */
.brand-header {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: space-between;
    min-height: 103px;
    margin: 0 -30px 20px;
    padding: 15px 44px 15px 54px;
    overflow: hidden;
    color: #fff;
    background: linear-gradient(108deg, #006128 0%, #078333 47%, #07963e 100%);
    box-shadow: 0 3px 12px rgba(0, 70, 30, .12);
}
.brand-header::before {
    content: '';
    position: absolute;
    width: 52%; height: 180px;
    right: -5%; top: -104px;
    border-radius: 50%;
    background: rgba(255,255,255,.055);
    transform: rotate(-8deg);
}
.brand-header::after {
    content: '';
    position: absolute;
    width: 44%; height: 120px;
    right: 9%; bottom: -86px;
    border-radius: 50%;
    background: rgba(67, 220, 117, .18);
    transform: rotate(-9deg);
}
.brand-left { display:flex; align-items:center; gap:27px; min-width:0; position:relative; z-index:1; }
.brand-mark { width:76px; height:62px; display:flex; align-items:center; justify-content:center; flex:0 0 76px; }
.brand-mark svg { width:72px; height:60px; display:block; }
.brand-divider { width:2px; height:64px; background:rgba(255,255,255,.86); }
.brand-title { color:#fff !important; font-size:36px; line-height:1.08; font-weight:800; letter-spacing:-1.1px; margin:0; }
.brand-subtitle { color:#f0fff4 !important; font-size:19px; font-weight:500; margin-top:7px; }
.ready-pill {
    position:relative; z-index:1; display:flex; align-items:center; gap:11px;
    padding:10px 18px; border-radius:999px; background:#f7fff9;
    color:#071b10; font-size:16px; font-weight:750; white-space:nowrap;
    box-shadow:0 2px 5px rgba(0,0,0,.08);
}
.ready-dot { width:14px; height:14px; border-radius:50%; background:#0aa53d; }

/* Panels */
div[data-testid="stVerticalBlockBorderWrapper"] {
    background:rgba(255,255,255,.96) !important;
    border:1px solid #e0ebe6 !important;
    border-radius:16px !important;
    box-shadow:var(--shadow) !important;
}
[data-testid="stVerticalBlockBorderWrapper"] > div { padding: 18px 22px !important; }
.panel-title {
    display:flex; align-items:center; gap:12px;
    color:#062b14; font-size:26px; line-height:1.2; font-weight:800;
    letter-spacing:-.65px; margin:0 0 17px;
}
.panel-title .symbol { color:#078b36; font-size:29px; line-height:1; }
.workspace-title { margin-bottom:4px; }
.panel-description { color:#203a30; font-size:16px; line-height:1.45; margin:0 0 23px 42px; }
.field-heading { display:flex; align-items:center; gap:12px; color:#071c11; font-size:21px; font-weight:750; margin:9px 0 12px; }
.field-heading svg { width:27px; height:27px; stroke:#075b26; stroke-width:2.2; fill:none; }

/* Streamlit uploader */
div[data-testid="stFileUploader"] { margin-top:0 !important; color-scheme:light !important; }
div[data-testid="stFileUploader"] section {
    min-height:169px !important; display:flex; align-items:center; justify-content:center;
    background:linear-gradient(110deg,#f0faf3,#eaf8ef) !important;
    border:1.5px dashed #07963c !important; border-radius:13px !important;
    padding:12px 16px !important;
}
div[data-testid="stFileUploader"] section > div { width:100%; }
div[data-testid="stFileUploader"] section * { color:#0b2414 !important; }
div[data-testid="stFileUploader"] section [data-testid="stFileUploaderDropzoneInstructions"] { gap:4px !important; }
div[data-testid="stFileUploader"] section [data-testid="stFileUploaderDropzoneInstructions"] svg { color:#078b36 !important; }
div[data-testid="stFileUploader"] section small { font-size:13px !important; }
/* Uploaded filename chip - Light Green Theme
   Newer Streamlit renders the chip as [data-testid="stFileChip"] (icon box,
   filename, size, delete button); older versions use stFileUploaderFile.
   Both are styled here. */
div[data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] {
    display: flex !important;
    background: #e1f3e7 !important;
    border: 1px solid #b7dfc4 !important;
    border-radius: 8px !important;
    color: #075b30 !important;
}

div[data-testid="stFileUploader"] [data-testid="stFileUploaderFile"] * {
    color: #075b30 !important;
}

html body .stApp div[data-testid="stFileUploader"] [data-testid="stFileChip"] {
    background: #e1f3e7 !important;
    background-color: #e1f3e7 !important;
    border: 1px solid #b7dfc4 !important;
    border-radius: 8px !important;
    color: #075b30 !important;
    -webkit-text-fill-color: #075b30 !important;
}

/* Streamlit paints the file-icon box (first child of the chip) with the dark
   body-text color; make it transparent so the whole chip stays light green. */
html body .stApp div[data-testid="stFileUploader"] [data-testid="stFileChip"] > div:first-child {
    background: transparent !important;
    background-color: transparent !important;
    color: #075b30 !important;
}

html body .stApp div[data-testid="stFileUploader"] [data-testid="stFileChip"] * {
    color: #075b30 !important;
    -webkit-text-fill-color: #075b30 !important;
    opacity: 1 !important;
}

div[data-testid="stFileUploader"] [data-testid="stFileUploaderDeleteBtn"] {
    color:#245438 !important;
    background:#e2f4e8 !important;
}
div[data-testid="stFileUploader"] button {
    background:#dff3e5 !important; color:#092b15 !important;
    border:1px solid #c5e8d0 !important; border-radius:8px !important;
    font-weight:650 !important;
}
.upload-caption { color:#4b5e53; font-size:13px; text-align:center; margin-top:5px; }
.selected-file {
    display:flex; align-items:center; gap:14px; min-height:64px;
    border:1px solid #cbded4; background:#f5faf7; border-radius:12px;
    padding:9px 13px; margin:10px 0 13px;
}
.file-symbol { width:42px; height:42px; display:grid; place-items:center; border-radius:8px; background:#d9f1e1; color:#078332; font-size:26px; }
.file-details { flex:1; min-width:0; }
.file-name { color:#101c15; font-size:16px; font-weight:750; overflow-wrap:anywhere; }
.file-meta { display:flex; gap:17px; color:#33483c; font-size:13px; margin-top:3px; }
.file-check { width:25px; height:25px; display:grid; place-items:center; color:#fff; background:#08a43d; border-radius:50%; font-weight:800; }
.section-rule { height:1px; background:#d9e5df; margin:15px -7px 14px; }
.settings-heading { margin-top:0; margin-bottom:11px; }

/* Native Streamlit select: explicitly override dark browser/app theme styles.
   Keep both the closed control and its portal menu in the same light-sage palette. */
.stApp [data-testid="stWidgetLabel"] { margin-bottom:4px !important; }
.stApp [data-testid="stWidgetLabel"] p { color:#101c15 !important; font-size:15px !important; font-weight:700 !important; }
.stApp div[data-baseweb="select"],
.stApp div[data-baseweb="select"] > div,
.stApp div[data-baseweb="select"] [role="combobox"],
.stApp div[data-baseweb="select"] [aria-haspopup="listbox"] {
    color-scheme:light !important;
    background:#f4faf6 !important;
    background-color:#f4faf6 !important;
    background-image:none !important;
    border-color:#078b36 !important;
    border-radius:10px !important;
    box-shadow:none !important;
    -webkit-text-fill-color:#10251b !important;
}
.stApp div[data-baseweb="select"] > div {
    min-height:41px !important;
    border:1.3px solid #078b36 !important;
}
.stApp div[data-baseweb="select"] *,
.stApp div[data-baseweb="select"] input,
.stApp div[data-baseweb="select"] span,
.stApp div[data-baseweb="select"] svg {
    color:#10251b !important;
    fill:#10251b !important;
    -webkit-text-fill-color:#10251b !important;
    opacity:1 !important;
}
.stApp div[data-baseweb="select"]:hover > div {
    background:#edf8f1 !important;
    border-color:#056c2c !important;
}
.stApp div[data-baseweb="select"]:focus-within > div {
    background:#f4faf6 !important;
    border-color:#079b43 !important;
    box-shadow:0 0 0 3px rgba(7,139,54,.13) !important;
}
/* BaseWeb renders the options menu in a portal outside the selectbox wrapper. */
div[data-baseweb="popover"],
div[data-baseweb="popover"] > div,
div[data-baseweb="menu"],
ul[role="listbox"],
li[role="option"],
div[role="option"] {
    color-scheme:light !important;
    background:#ffffff !important;
    background-color:#ffffff !important;
    color:#10251b !important;
    -webkit-text-fill-color:#10251b !important;
    opacity:1 !important;
}
li[role="option"], div[role="option"] {
    min-height:38px !important;
    font-size:14px !important;
}
li[role="option"]:hover,
div[role="option"]:hover,
li[role="option"][aria-selected="true"],
div[role="option"][aria-selected="true"] {
    background:#e4f5e9 !important;
    background-color:#e4f5e9 !important;
    color:#075b25 !important;
    -webkit-text-fill-color:#075b25 !important;
}

/* FINAL OVERRIDE: light emerald selectbox styling.
   These selectors deliberately outrank Streamlit's generated dark-theme rules. */
html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] > div:first-child,
html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] [role="combobox"] {
    background: #f5fbf7 !important;
    background-color: #f5fbf7 !important;
    border: 1.5px solid #16864a !important;
    border-radius: 9px !important;
    box-shadow: none !important;
    color: #14251b !important;
    -webkit-text-fill-color: #14251b !important;
    color-scheme: light !important;
}
html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] span,
html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] input,
html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] svg,
html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] [role="combobox"] * {
    color: #14251b !important;
    fill: #14251b !important;
    -webkit-text-fill-color: #14251b !important;
    opacity: 1 !important;
}
html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"]:hover > div {
    background: #edf8f1 !important;
    border-color: #087b3c !important;
}
html body div[data-baseweb="popover"],
html body div[data-baseweb="popover"] *,
html body ul[role="listbox"],
html body ul[role="listbox"] *,
html body li[role="option"],
html body div[role="option"] {
    background-color: #ffffff !important;
    color: #14251b !important;
    -webkit-text-fill-color: #14251b !important;
    color-scheme: light !important;
    opacity: 1 !important;
}
html body li[role="option"]:hover,
html body div[role="option"]:hover,
html body li[role="option"][aria-selected="true"],
html body div[role="option"][aria-selected="true"] {
    background: #e3f5e9 !important;
    background-color: #e3f5e9 !important;
    color: #075b2b !important;
    -webkit-text-fill-color: #075b2b !important;
}

/* Uploaded file remove button styling (kept).
   The old emerald/white chip rules that used to live here were removed;
   the chip is now styled only by the Light Green block above. */
html body .stApp [data-testid="stFileUploader"] [data-testid*="DeleteBtn"],
html body .stApp [data-testid="stFileUploader"] button[aria-label*="Remove"],
html body .stApp [data-testid="stFileUploader"] button[title*="Remove"] {
    background: #e7f8ec !important;
    color: #075b25 !important;
    -webkit-text-fill-color: #075b25 !important;
    border: 1px solid #c5ebd0 !important;
    border-radius: 6px !important;
}

/* Action buttons — explicit colors prevent Streamlit/browser theme bleed-through. */
.stButton > button,
.stDownloadButton > button,
[data-testid="stDownloadButton"] button {
    min-height:48px !important;
    border-radius:12px !important;
    font-size:15px !important;
    font-weight:750 !important;
    transition:filter .15s ease, transform .15s ease, box-shadow .15s ease;
    color:#ffffff !important;
    -webkit-text-fill-color:#ffffff !important;
    opacity:1 !important;
}
.stButton > button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"] {
    background:linear-gradient(110deg,#087b3c 0%,#12a35a 100%) !important;
    border:1px solid #087b3c !important;
    color:#ffffff !important;
    -webkit-text-fill-color:#ffffff !important;
    box-shadow:0 4px 10px rgba(8,123,60,.18) !important;
}
.stButton > button[kind="primary"] *,
.stButton > button[data-testid="stBaseButton-primary"] * {
    color:#ffffff !important;
    -webkit-text-fill-color:#ffffff !important;
}
/* Download controls: force a vivid emerald surface and readable white label.
   Streamlit's theme can otherwise render a charcoal button with inherited dark text. */
.stDownloadButton > button,
[data-testid="stDownloadButton"] button,
.stDownloadButton button[kind="secondary"],
.stDownloadButton button[data-testid="stBaseButton-secondary"] {
    background:linear-gradient(110deg,#087b3c 0%,#159b59 100%) !important;
    background-color:#0b8b49 !important;
    border:1px solid #087b3c !important;
    color:#ffffff !important;
    -webkit-text-fill-color:#ffffff !important;
    box-shadow:0 4px 10px rgba(8,123,60,.14) !important;
    opacity:1 !important;
}
.stDownloadButton > button *,
[data-testid="stDownloadButton"] button *,
.stDownloadButton > button svg,
[data-testid="stDownloadButton"] button svg {
    color:#ffffff !important;
    fill:#ffffff !important;
    stroke:#ffffff !important;
    -webkit-text-fill-color:#ffffff !important;
    opacity:1 !important;
}
.stButton > button:hover,
.stDownloadButton > button:hover,
[data-testid="stDownloadButton"] button:hover {
    filter:brightness(1.06) saturate(1.04) !important;
    transform:translateY(-1px);
    box-shadow:0 6px 14px rgba(8,123,60,.20) !important;
}
.stButton > button:focus-visible,
.stDownloadButton > button:focus-visible,
[data-testid="stDownloadButton"] button:focus-visible {
    outline:3px solid rgba(18,163,90,.24) !important;
    outline-offset:2px !important;
}

/* Live processing card and steps */
.processing-card {
    display:flex; align-items:center; gap:28px; min-height:115px;
    padding:13px 22px; margin:13px 0 9px;
    border-radius:14px; background:#e7f7eb;
}
.progress-ring {
    width:86px; height:86px; flex:0 0 86px; border-radius:50%;
    display:grid; place-items:center; position:relative;
    background:conic-gradient(#079b39 var(--progress), #d5e0dc 0);
}
.progress-ring::before { content:''; position:absolute; inset:8px; border-radius:50%; background:#f8fffa; }
.progress-ring span { position:relative; color:#0b1d12; font-size:21px; font-weight:800; }
.progress-separator { width:1px; height:84px; background:#afc8b8; }
.processing-copy { flex:1; min-width:0; }
.processing-title { color:#062a13; font-size:20px; font-weight:800; }
.processing-subtitle { color:#152b1d; font-size:15px; margin-top:5px; }
.progress-track { height:16px; border-radius:99px; overflow:hidden; background:#cfdad5; margin-top:15px; }
.progress-fill { height:100%; border-radius:99px; background:linear-gradient(90deg,#079c38,#079b36); }
.steps-card { border:1px solid #d0dfd7; border-radius:13px; padding:7px 15px; background:#fbfdfc; }
.step-row { display:flex; align-items:center; gap:14px; min-height:24px; padding:2px 8px; color:#13241a; font-size:15px; }
.step-row.active { background:#d8f6dc; border-radius:7px; color:#071c0e; font-weight:750; }
.step-state { width:19px; height:19px; flex:0 0 19px; display:grid; place-items:center; border-radius:50%; font-size:13px; font-weight:800; }
.step-state.done { background:#08a33b; color:#fff; }
.step-state.pending { border:2px solid #b9c7c1; background:#fff; }
.step-state.active { border:3px dotted #079c3a; background:#f4fff6; }
.ready-card { background:#f0faf3; border:1px solid #d6eadc; border-radius:13px; padding:18px 20px; margin-top:13px; }
.ready-title { color:#075b25; font-size:17px; font-weight:800; }
.ready-description { color:#3d5145; font-size:14px; margin-top:5px; }

/* Keep Streamlit's native download component in the same light-green visual system. */
div[data-testid="stDownloadButton"] { color-scheme:light !important; }
div[data-testid="stDownloadButton"] button p,
div[data-testid="stDownloadButton"] button span,
div[data-testid="stDownloadButton"] button div {
    color:#ffffff !important;
    -webkit-text-fill-color:#ffffff !important;
    opacity:1 !important;
}

/* Completed result is shown inside the former progress area (no page scrolling). */
.workspace-result {
    margin-top:13px;
    padding:14px;
    border:1px solid #cfe4d6;
    border-radius:13px;
    background:#fbfefc;
}
.workspace-result-title {
    color:#075b25;
    font-size:18px;
    font-weight:800;
    margin:0 0 10px;
}
.workspace-result-meta {
    color:#43594b;
    font-size:12px;
    line-height:1.55;
    margin-top:8px;
    overflow-wrap:anywhere;
}
.workspace-result .stDownloadButton > button {
    min-height:43px !important;
    font-size:14px !important;
}
.workspace-result video {
    width:100% !important;
    max-height:260px !important;
    border-radius:10px !important;
    background:#102b1a !important;
}

/* Result section */
.result-heading { display:flex; align-items:center; gap:12px; color:#062b14; font-size:26px; font-weight:800; margin:0 0 14px; }
.result-layout { display:grid; grid-template-columns:minmax(0,1.55fr) minmax(300px,1fr); gap:22px; align-items:stretch; }
.result-video { min-width:0; }
.result-video video { width:100%; max-height:300px; object-fit:contain; background:#102b1a; border-radius:12px; }
.result-actions { display:flex; flex-direction:column; justify-content:center; gap:13px; }
.result-actions .stDownloadButton > button { width:100%; }
.result-info { border-left:1px solid #b9d1c3; padding-left:22px; }
.info-heading { color:#092b16; font-size:22px; font-weight:800; margin-bottom:14px; }
.info-row { display:flex; align-items:center; justify-content:space-between; gap:12px; min-height:49px; padding:7px 12px; border:1px solid #e0eae5; border-radius:11px; background:#fff; margin-bottom:2px; box-shadow:0 1px 3px rgba(0,0,0,.035); }
.info-label { color:#142219; font-size:14px; font-weight:700; }
.info-value { color:#0c2916; background:#dcf4e2; padding:6px 12px; border-radius:9px; font-size:14px; font-weight:750; text-align:center; }
.info-value.completed { background:#c9f4cb; }
.info-value.filename { background:#e6eeee; overflow-wrap:anywhere; }

/* Responsive adjustments */
@media (max-width: 1100px) {
    .block-container { padding-left:20px !important; padding-right:20px !important; }
    .brand-header { margin-left:-20px; margin-right:-20px; padding-left:30px; padding-right:30px; }
    .brand-title { font-size:30px; }
    .panel-title, .result-heading { font-size:23px; }
    .result-layout { grid-template-columns:1fr; }
    .result-info { border-left:0; border-top:1px solid #b9d1c3; padding:18px 0 0; }
}
@media (max-width: 760px) {
    .block-container { padding:0 12px 18px !important; }
    .brand-header { margin:0 -12px 14px; padding:15px 16px; min-height:unset; gap:12px; }
    .brand-left { gap:12px; }
    .brand-mark { width:48px; flex-basis:48px; }
    .brand-mark svg { width:48px; }
    .brand-divider { height:48px; }
    .brand-title { font-size:19px; letter-spacing:-.4px; }
    .brand-subtitle { font-size:11px; margin-top:4px; }
    .ready-pill { padding:7px 10px; font-size:11px; gap:6px; }
    .ready-dot { width:9px; height:9px; }
    [data-testid="stVerticalBlockBorderWrapper"] > div { padding:14px !important; }
    .panel-title, .result-heading { font-size:20px; }
    .panel-description { margin-left:0; font-size:13px; }
    .field-heading { font-size:17px; }
    .processing-card { gap:13px; padding:12px; }
    .progress-ring { width:66px; height:66px; flex-basis:66px; }
    .progress-ring span { font-size:17px; }
    .progress-separator { height:68px; }
    .processing-title { font-size:15px; }
    .processing-subtitle { font-size:12px; }
    .step-row { font-size:12px; }
}

/* ======================================================================
   FINAL FIX — the two native Streamlit controls requested by the user.
   The selectbox's closed control is emerald with white text; its popup
   remains a white, high-contrast option list with green active states.
   ====================================================================== */
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"],
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div > div,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] [role="combobox"],
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] [aria-haspopup="listbox"] {
    background: linear-gradient(110deg, #087b3c 0%, #0b9848 100%) !important;
    background-color: #087b3c !important;
    border-color: #087b3c !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    color-scheme: light !important;
    box-shadow: none !important;
    opacity: 1 !important;
}
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div {
    min-height: 42px !important;
    border: 1.5px solid #087b3c !important;
    border-radius: 9px !important;
}
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] *,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] span,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] input,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] svg,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] [role="combobox"] * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    fill: #ffffff !important;
    stroke: #ffffff !important;
    opacity: 1 !important;
}
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"]:hover > div,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"]:focus-within > div {
    background: linear-gradient(110deg, #066b32 0%, #07833d 100%) !important;
    background-color: #066b32 !important;
    border-color: #05652d !important;
    box-shadow: 0 0 0 3px rgba(8, 139, 54, .15) !important;
}
/* Keep the opened options list readable instead of inheriting the green control. */
html body div[data-baseweb="popover"],
html body div[data-baseweb="popover"] [role="listbox"],
html body div[data-baseweb="popover"] [role="option"],
html body ul[role="listbox"],
html body li[role="option"],
html body div[role="option"] {
    background: #ffffff !important;
    background-color: #ffffff !important;
    color: #10251b !important;
    -webkit-text-fill-color: #10251b !important;
    color-scheme: light !important;
    opacity: 1 !important;
}
html body div[data-baseweb="popover"] [role="option"]:hover,
html body [role="option"][aria-selected="true"] {
    background: #e3f5e9 !important;
    background-color: #e3f5e9 !important;
    color: #075b25 !important;
    -webkit-text-fill-color: #075b25 !important;
}

/* AUTHORITATIVE OVERRIDES — emitted at the end of the app so they win the cascade. */
html body .stApp div[data-testid="stSelectbox"] div[data-baseweb="select"],
html body .stApp div[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
html body .stApp div[data-testid="stSelectbox"] div[data-baseweb="select"] > div > div,
html body .stApp div[data-testid="stSelectbox"] div[data-baseweb="select"] [role="combobox"],
html body .stApp div[data-testid="stSelectbox"] div[data-baseweb="select"] [aria-haspopup="listbox"] {
    background: #07843d !important;
    background-color: #07843d !important;
    background-image: none !important;
    border-color: #07843d !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    color-scheme: light !important;
    box-shadow: none !important;
    opacity: 1 !important;
}
html body .stApp div[data-testid="stSelectbox"] div[data-baseweb="select"] span,
html body .stApp div[data-testid="stSelectbox"] div[data-baseweb="select"] input,
html body .stApp div[data-testid="stSelectbox"] div[data-baseweb="select"] svg,
html body .stApp div[data-testid="stSelectbox"] div[data-baseweb="select"] [role="combobox"] *,
html body .stApp div[data-testid="stSelectbox"] div[data-baseweb="select"] * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    fill: #ffffff !important;
    stroke: #ffffff !important;
    opacity: 1 !important;
}
html body .stApp div[data-testid="stSelectbox"] div[data-baseweb="select"]:hover > div,
html body .stApp div[data-testid="stSelectbox"] div[data-baseweb="select"]:focus-within > div {
    background: #066b32 !important;
    background-color: #066b32 !important;
    border-color: #055b2b !important;
    box-shadow: 0 0 0 3px rgba(8, 139, 54, .16) !important;
}

/* Keep the opened language menu high contrast. */
html body div[data-baseweb="popover"],
html body div[data-baseweb="popover"] [role="listbox"],
html body div[data-baseweb="popover"] [role="option"],
html body ul[role="listbox"],
html body li[role="option"],
html body div[role="option"] {
    background: #ffffff !important;
    background-color: #ffffff !important;
    color: #10251b !important;
    -webkit-text-fill-color: #10251b !important;
    color-scheme: light !important;
    opacity: 1 !important;
}
html body div[data-baseweb="popover"] [role="option"]:hover,
html body [role="option"][aria-selected="true"] {
    background: #e2f5e8 !important;
    background-color: #e2f5e8 !important;
    color: #075b25 !important;
    -webkit-text-fill-color: #075b25 !important;
}

/* Uploaded file remove button styling (kept).
   The old emerald/white chip rules that used to live here were removed;
   the chip is now styled only by the Light Green block above. */
html body .stApp [data-testid="stFileUploader"] button[aria-label*="Remove"],
html body .stApp [data-testid="stFileUploader"] button[title*="Remove"] {
    background: #e7f8ec !important;
    color: #075b25 !important;
    -webkit-text-fill-color: #075b25 !important;
    border: 1px solid #c5ebd0 !important;
}

/* FINAL SELECTBOX OVERRIDE — target the BaseWeb control surface directly.
   Keep the popup menu white, but force the closed selected control to emerald. */
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div:first-child,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div > div,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] [role="combobox"],
html body .stApp div[data-baseweb="select"] > div {
    background: #07843d !important;
    background-color: #07843d !important;
    background-image: none !important;
    border-color: #07843d !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    color-scheme: light !important;
    box-shadow: none !important;
    opacity: 1 !important;
}
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] > div > div,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] [class*="singleValue"],
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] [class*="valueContainer"] {
    background: transparent !important;
    background-color: transparent !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] span,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] input,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] svg,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] [role="combobox"] *,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"] * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    fill: #ffffff !important;
    stroke: #ffffff !important;
    opacity: 1 !important;
}
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"]:hover > div,
html body .stApp [data-testid="stSelectbox"] [data-baseweb="select"]:focus-within > div {
    background: #066b32 !important;
    background-color: #066b32 !important;
    border-color: #055b2b !important;
    box-shadow: 0 0 0 3px rgba(8, 139, 54, .16) !important;
}
/* Open dropdown list: white surface, dark readable options, mint hover. */
html body div[data-baseweb="popover"],
html body div[data-baseweb="popover"] [role="listbox"],
html body div[data-baseweb="popover"] [role="option"],
html body ul[role="listbox"],
html body li[role="option"],
html body div[role="option"] {
    background: #ffffff !important;
    background-color: #ffffff !important;
    color: #10251b !important;
    -webkit-text-fill-color: #10251b !important;
    color-scheme: light !important;
}
html body div[data-baseweb="popover"] [role="option"]:hover,
html body [role="option"][aria-selected="true"] {
    background: #e3f5e9 !important;
    background-color: #e3f5e9 !important;
    color: #075b25 !important;
    -webkit-text-fill-color: #075b25 !important;
}


/* ======================================================================
   CONSOLIDATED CONTROL THEME
   1) Uploaded file row: now styled by the Light Green chip block above.
   2) Target Language: emerald closed control + white text.
   3) Open language menu: white surface + dark green text.
   These rules are intentionally kept together at the end of CUSTOM_CSS
   so they take precedence over earlier general Streamlit styles.
   ====================================================================== */

/* Keep the remove control distinct and easy to recognize. */
html body .stApp [data-testid="stFileUploader"] button[aria-label*="Remove"],
html body .stApp [data-testid="stFileUploader"] button[title*="Remove"],
html body .stApp [data-testid="stFileUploader"] [data-testid*="DeleteBtn"] {
    background: #e7f8ec !important;
    color: #075b25 !important;
    -webkit-text-fill-color: #075b25 !important;
    fill: #075b25 !important;
    border: 1px solid #c5ebd0 !important;
    border-radius: 6px !important;
}

/* Target Language — closed selectbox control */
html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] > div:first-child,
html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] [role="combobox"],
html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] [aria-haspopup="listbox"] {
    background: linear-gradient(110deg, #087b3c 0%, #0b9848 100%) !important;
    background-color: #087b3c !important;
    background-image: none !important;
    border: 1px solid #087b3c !important;
    border-radius: 9px !important;
    box-shadow: none !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    color-scheme: light !important;
    opacity: 1 !important;
}

html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    min-height: 42px !important;
}

/* Inner value area stays transparent so the green control remains visible. */
html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] > div > div,
html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] [class*="singleValue"],
html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] [class*="valueContainer"] {
    background: transparent !important;
    background-color: transparent !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
}

html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] *,
html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] span,
html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] input,
html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"] svg {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    fill: #ffffff !important;
    stroke: #ffffff !important;
    opacity: 1 !important;
}

html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"]:hover > div,
html body .stApp [data-testid="stSelectbox"] div[data-baseweb="select"]:focus-within > div {
    background: linear-gradient(110deg, #066b32 0%, #07833d 100%) !important;
    background-color: #066b32 !important;
    border-color: #055b2b !important;
    box-shadow: 0 0 0 3px rgba(8, 139, 54, .16) !important;
}

/* Open dropdown menu — white list, dark readable labels, soft-green hover. */
html body div[data-baseweb="popover"],
html body div[data-baseweb="popover"] [role="listbox"],
html body div[data-baseweb="popover"] [role="option"],
html body ul[role="listbox"],
html body li[role="option"],
html body div[role="option"] {
    background: #ffffff !important;
    background-color: #ffffff !important;
    color: #10251b !important;
    -webkit-text-fill-color: #10251b !important;
    color-scheme: light !important;
    opacity: 1 !important;
}

html body div[data-baseweb="popover"] [role="option"]:hover,
html body li[role="option"]:hover,
html body div[role="option"]:hover {
    background: #e3f5e9 !important;
    background-color: #e3f5e9 !important;
    color: #075b25 !important;
    -webkit-text-fill-color: #075b25 !important;
}

html body [role="option"][aria-selected="true"] {
    background: #e3f5e9 !important;
    background-color: #e3f5e9 !important;
    color: #075b25 !important;
    -webkit-text-fill-color: #075b25 !important;
}

"""


st.markdown(f"<style>{CUSTOM_CSS}</style>", unsafe_allow_html=True)


# -----------------------------------------------------------------------------
# UI helpers
# -----------------------------------------------------------------------------
def safe_text(value):
    return html.escape(str(value if value is not None else ""))


def format_duration(seconds):
    if seconds is None:
        return "Duration unavailable"
    seconds = max(0, int(seconds))
    hours, remainder = divmod(seconds, 3600)
    minutes, secs = divmod(remainder, 60)
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def probe_duration(file_path):
    """Read video duration with ffprobe when it is installed; fail gracefully."""
    try:
        completed = subprocess.run(
            [
                "ffprobe", "-v", "error", "-show_entries", "format=duration",
                "-of", "default=noprint_wrappers=1:nokey=1", str(file_path),
            ],
            capture_output=True,
            text=True,
            check=True,
            timeout=15,
        )
        return float(completed.stdout.strip())
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def render_progress(percent, message, completed_steps=None):
    percent = max(0, min(100, int(percent)))
    labels = [
        "Uploading video",
        "Extracting audio",
        "Detecting source language",
        "Transcribing speech",
        "Translating content",
        "Detecting speakers",
        "Generating translated voices...",
        "Synchronizing audio",
        "Exporting final video",
    ]
    completed_steps = completed_steps or []
    active_index = min(8, max(0, int(percent / 100 * 9)))
    rows = []
    for index, label in enumerate(labels):
        if index in completed_steps or index < active_index:
            state = '<span class="step-state done">✓</span>'
            row_class = "step-row"
        elif index == active_index and percent < 100:
            state = '<span class="step-state active">·</span>'
            row_class = "step-row active"
        else:
            state = '<span class="step-state pending"></span>'
            row_class = "step-row"
        rows.append(f'<div class="{row_class}">{state}<span>{safe_text(label)}</span></div>')
    steps_html = "".join(rows)
    st.markdown(
        f'''<div class="processing-card">
            <div class="progress-ring" style="--progress:{percent * 3.6}deg"><span>{percent}%</span></div>
            <div class="progress-separator"></div>
            <div class="processing-copy">
                <div class="processing-title">{safe_text(message)}</div>
                <div class="processing-subtitle">Your video is being processed...</div>
                <div class="progress-track"><div class="progress-fill" style="width:{percent}%"></div></div>
            </div>
        </div><div class="steps-card">{steps_html}</div>''',
        unsafe_allow_html=True,
    )


def public_progress_message(message):
    """Hide internal implementation details while keeping useful user-facing status."""
    text = str(message or "").strip()
    lowered = text.lower()
    internal_terms = (
        "speaker", "voice mapping", "voice assignment", "diarization", "piper",
        "tts model", "speaker_", "speaker id", "model path", "male_voice",
        "female_voice", "default_voice",
    )
    if any(term in lowered for term in internal_terms):
        return "Generating translated voices..."
    return text or "Processing your video..."


# -----------------------------------------------------------------------------
# Header
# -----------------------------------------------------------------------------
st.markdown(
    '''<header class="brand-header">
        <div class="brand-left">
            <div class="brand-mark" aria-hidden="true">
                <svg viewBox="0 0 72 60" role="img">
                    <rect x="2" y="2" width="62" height="56" rx="10" fill="#fff"/>
                    <path d="M27 17v26l22-13z" fill="#078b36"/>
                    <path d="M57 2l2.5 7.5L67 12l-7.5 2.5L57 22l-2.5-7.5L47 12l7.5-2.5z" fill="#fff"/>
                    <circle cx="11" cy="11" r="2.2" fill="#078b36"/><circle cx="11" cy="49" r="2.2" fill="#078b36"/>
                </svg>
            </div>
            <div class="brand-divider"></div>
            <div>
                <div class="brand-title">AI Universal Video Translator</div>
                <div class="brand-subtitle">AI-Powered Multilingual Video Translation</div>
            </div>
        </div>
        <div class="ready-pill"><span class="ready-dot"></span>System Ready</div>
    </header>''',
    unsafe_allow_html=True,
)


# -----------------------------------------------------------------------------
# Available installed languages and voices
# -----------------------------------------------------------------------------
try:
    available_languages = [
        language for language in get_supported_languages()
        if get_available_voices(language)
    ]
except Exception as error:
    st.error(f"Unable to load installed languages and voices: {safe_text(error)}")
    st.stop()

if not available_languages:
    st.error("No installed offline voice models are currently available.")
    st.stop()


# -----------------------------------------------------------------------------
# Input and translation workspace
# -----------------------------------------------------------------------------
left_panel, right_panel = st.columns([1, 1.05], gap="medium")

with left_panel:
    with st.container(border=True):
        st.markdown(
            '<div class="panel-title"><span class="symbol">⚙</span>Video Input &amp; Settings</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '''<div class="field-heading">
                <svg viewBox="0 0 24 24"><path d="M12 16V3m0 0L7 8m5-5 5 5M4 15v5h16v-5"/></svg>
                Upload Video
            </div>''',
            unsafe_allow_html=True,
        )
        video_file = st.file_uploader(
            "Upload your video",
            type=["mp4", "mov", "mkv", "webm"],
            label_visibility="collapsed",
            key="video_uploader",
        )

        if video_file is not None:
            file_size_mb = video_file.size / (1024 * 1024)
            UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
            temp_suffix = Path(video_file.name).suffix.lower() or ".mp4"
            temp_path = UPLOAD_DIR / f"preview_{uuid.uuid4().hex}{temp_suffix}"
            temp_path.write_bytes(video_file.getbuffer())
            duration = probe_duration(temp_path)
            temp_path.unlink(missing_ok=True)
            st.markdown(
                f'''<div class="selected-file">
                    <div class="file-symbol">▣</div>
                    <div class="file-details">
                        <div class="file-name">{safe_text(video_file.name)}</div>
                        <div class="file-meta"><span>{file_size_mb:.1f} MB</span><span>◷ {format_duration(duration)}</span></div>
                    </div>
                    <div class="file-check">✓</div>
                </div>''',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                '<div class="upload-caption">Supported formats: MP4, MOV, MKV, WEBM</div>',
                unsafe_allow_html=True,
            )

        st.markdown('<div class="section-rule"></div>', unsafe_allow_html=True)
        st.markdown(
            '''<div class="field-heading settings-heading">
                <svg viewBox="0 0 24 24"><path d="M4 6h16M4 12h16M4 18h16M8 3v6m8 0v6m-8 0v6"/><circle cx="8" cy="6" r="2"/><circle cx="16" cy="12" r="2"/><circle cx="8" cy="18" r="2"/></svg>
                Translation Settings
            </div>''',
            unsafe_allow_html=True,
        )
        target_language = st.selectbox(
            "Target Language",
            available_languages,
            key="target_language",
        )
        # Voice selection is automatic: prefer the language's default voice.
        # Keep the existing pipeline argument intact without exposing a voice dropdown.
        available_voices = get_available_voices(target_language)
        if isinstance(available_voices, dict):
            installed_voice_names = list(available_voices.keys())
        else:
            installed_voice_names = list(available_voices or [])

        if not installed_voice_names:
            st.error(f"No installed voices are available for {target_language}.")
            st.stop()

        selected_voice = (
            "default_voice"
            if "default_voice" in installed_voice_names
            else installed_voice_names[0]
        )

with right_panel:
    with st.container(border=True):
        st.markdown(
            '<div class="panel-title workspace-title"><span class="symbol">▶</span>Translation Workspace</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            '<div class="panel-description">Convert your video into another language.</div>',
            unsafe_allow_html=True,
        )
        translate_clicked = st.button(
            "🚀  Translate Video",
            type="primary",
            use_container_width=True,
            key="translate_button",
        )
        status_placeholder = st.empty()
        progress_placeholder = st.empty()
        result_placeholder = st.empty()

        existing_result = st.session_state.get("translation_result")
        if not translate_clicked and existing_result:
            status_placeholder.empty()
            progress_placeholder.empty()
            with result_placeholder.container():
                output_video_path = Path(existing_result.get("output_video_path", ""))
                subtitle_value = existing_result.get("subtitle_path")
                subtitle_file = Path(subtitle_value) if subtitle_value else None
                subtitles_available = subtitle_file is not None and subtitle_file.is_file()

                if output_video_path.is_file():
                    st.markdown(
                        '<div class="workspace-result-title">✓ Translation completed</div>',
                        unsafe_allow_html=True,
                    )
                    st.video(str(output_video_path))
                    download_cols = st.columns(2 if subtitles_available else 1, gap="small")
                    with download_cols[0]:
                        st.download_button(
                            "⬇ Download Video",
                            data=output_video_path.read_bytes(),
                            file_name=output_video_path.name,
                            mime="video/mp4",
                            use_container_width=True,
                            key="workspace_download_translated_video",
                        )
                    if subtitles_available:
                        with download_cols[1]:
                            st.download_button(
                                "⬇ Download SRT",
                                data=subtitle_file.read_bytes(),
                                file_name=subtitle_file.name,
                                mime="application/x-subrip",
                                use_container_width=True,
                                key="workspace_download_translated_subtitles",
                            )
                    source_language = safe_text(existing_result.get("source_language", "Unknown"))
                    target_result_language = safe_text(existing_result.get("target_language", target_language))
                    st.markdown(
                        f'<div class="workspace-result-meta"><b>Source:</b> {source_language} '
                        f'&nbsp; · &nbsp; <b>Target:</b> {target_result_language}<br>'
                        f'<b>Output:</b> {safe_text(output_video_path.name)}</div>',
                        unsafe_allow_html=True,
                    )
                else:
                    st.warning("The translated video file could not be found.")
        elif not translate_clicked:
            status_placeholder.markdown(
                '<div class="ready-card"><div class="ready-title">Ready to translate</div>'
                '<div class="ready-description">Upload a video, choose your target language, then select Translate Video.</div></div>',
                unsafe_allow_html=True,
            )


# -----------------------------------------------------------------------------
# Run the existing translation pipeline (backend call and arguments preserved)
# -----------------------------------------------------------------------------
if translate_clicked:
    st.session_state.pop("translation_result", None)
    progress_placeholder.empty()
    result_placeholder.empty()
    if video_file is None:
        status_placeholder.error("Please upload a video before starting translation.")
    else:
        try:
            UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
            file_id = uuid.uuid4().hex
            extension = Path(video_file.name).suffix.lower()
            video_path = UPLOAD_DIR / f"{file_id}{extension}"
            video_path.write_bytes(video_file.getbuffer())

            def update_progress(percent, message):
                try:
                    numeric_percent = int(percent)
                except (TypeError, ValueError):
                    numeric_percent = 0
                numeric_percent = max(0, min(100, numeric_percent))
                user_message = public_progress_message(message)
                progress_placeholder.empty()
                with progress_placeholder.container():
                    render_progress(numeric_percent, user_message)

            with status_placeholder.container():
                st.info("Your video has been uploaded. Translation is starting...")

            result = run_full_video_translation(
                video_path=video_path,
                target_language=target_language,
                voice_name=selected_voice,
                progress_callback=update_progress,
            )
            st.session_state["translation_result"] = result
            with status_placeholder.container():
                st.success("Translation completed successfully. Your translated video is ready below.")
            st.rerun()

        except subprocess.CalledProcessError as error:
            progress_placeholder.empty()
            status_placeholder.error("A video or audio processing step failed.")
            if error.stderr:
                error_text = error.stderr
                if isinstance(error_text, bytes):
                    error_text = error_text.decode("utf-8", errors="replace")
                with st.expander("Technical error details"):
                    st.code(error_text)
        except Exception as error:
            progress_placeholder.empty()
            status_placeholder.error(f"Translation failed: {error}")

st.markdown(
    '<div style="text-align:center;color:#7b9084;font-size:11px;padding:14px 0 2px;">AI Universal Video Translator · Multilingual AI Video Processing</div>',
    unsafe_allow_html=True,
)
