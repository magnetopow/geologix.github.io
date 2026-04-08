"""
╔══════════════════════════════════════════════════════════════════╗
║   GeoLogix: Survei & Pelacakan Berkas Terintegrasi             ║
║   Dashboard Real-time — Connected to Google Sheets             ║
╚══════════════════════════════════════════════════════════════════╝

Cara menjalankan:
    1. Install dependencies:  pip install -r requirements.txt
    2. Jalankan aplikasi:     streamlit run app.py
"""

import streamlit as st
import pandas as pd
import numpy as np
import pydeck as pdk
import plotly.graph_objects as go
from datetime import datetime
from streamlit_autorefresh import st_autorefresh
import streamlit.components.v1 as components

# ══════════════════════════════════════════════════════════════════
# KONFIGURASI
# ══════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="GeoLogix — Survei & Pelacakan Berkas",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Auto-refresh setiap 30 detik
st_autorefresh(interval=30000, limit=None, key="gsheets_refresh")

# ══════════════════════════════════════════════════════════════════
# CONSTANTS
# ══════════════════════════════════════════════════════════════════
SPREADSHEET_ID = "17GgeUhe7wGMVnNEyymhBZhdnJU8ptcmKuwd04mb7b1Q"
CSV_URL = f"https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/export?format=csv&gid=0"

COL_NAMES = [
    'no_urut',          # A
    'no_berkas',        # B
    'di_302',           # C
    'nama_pemohon',     # D
    'jenis_kegiatan',   # E
    'desa',             # F
    'kecamatan',        # G
    'tgl_masuk',        # H - Loket Pendaftaran (ADMINISTRASI)
    'pelaksana_st',     # I - Pelaksana (buat ST)
    'tgl_st',           # J - Tanggal ST
    'petugas_ukur',     # K - Petugas Ukur (PEKERJAAN LAPANGAN)
    'tgl_ukur',         # L - Tanggal Ukur
    'petugas_pemetaan', # M - Petugas Pemetaan (PENGOLAHAN DATA)
    'tgl_pemetaan',     # N - Tanggal Pemetaan
    'pelaksana_su',     # O - Pelaksana (buat SU)
    'tgl_su',           # P - Tanggal SU
    'pelaksana_sitata', # Q - Pelaksana sitata PBT/SU
    'tgl_sitata',       # R - Tanggal sitata
    'korsub',           # S - Korsub 1 dan 2
    'tgl_korsub',       # T - Tanggal Korsub
    'kasi_sp',          # U - Kasi SP
    'posisi_berkas',    # V - REAL TIME / POSISI BERKAS
    'di_307',           # W - DI 307
    'tgl_di_307',       # X - Tanggal DI 307
    'seksi_loket',      # Y - Seksi 2 / Loket
    'petugas_penerima', # Z - Petugas Penerima
    'keterangan',       # AA - Keterangan
]

STAGE_LIST = [
    'Belum Diproses', 'Entri Data', 'Administrasi',
    'Pek. Lapangan', 'Pengolahan Data', 'Validasi & TTE', 'Selesai'
]
STAGE_COLORS = {
    'Belum Diproses': '#6b7280', 'Entri Data': '#3b82f6',
    'Administrasi': '#8b5cf6', 'Pek. Lapangan': '#f59e0b',
    'Pengolahan Data': '#f97316', 'Validasi & TTE': '#ef4444',
    'Selesai': '#10b981',
}
STAGE_ICONS = {
    'Belum Diproses': '⏳', 'Entri Data': '📥', 'Administrasi': '📋',
    'Pek. Lapangan': '📐', 'Pengolahan Data': '💻',
    'Validasi & TTE': '✅', 'Selesai': '🏁',
}

# Mapping Kecamatan Indragiri Hulu → Koordinat (lat, lon)
KEC_COORDS = {
    'pasir penyu':      (-0.4561, 102.2025),
    'siberida':         (-0.5373, 102.4159),
    'batang gansal':    (-0.7726, 102.4839),
    'lbk.batu jaya':    (-0.3672, 102.1482),
    'lubuk batu jaya':  (-0.3672, 102.1482),
    'lirik':            (-0.3444, 102.3306),
    'sidomulyo':        (-0.3444, 102.3306),  # Desa di Kec. Lirik
    'rengat':           (-0.3500, 102.5500),
    'rengat barat':     (-0.3600, 102.5000),
    'seberida':         (-0.5373, 102.4159),
    'kelayang':         (-0.4200, 102.3500),
    'peranap':          (-0.5000, 102.1500),
    'kuantan mudik':    (-0.5500, 102.3000),
    'batang cenaku':    (-0.4800, 102.2800),
}
# Default center for Indragiri Hulu
DEFAULT_CENTER = (-0.45, 102.30)

STAGE_MAP_COLORS = {
    'Belum Diproses':  [107, 114, 128, 180],
    'Entri Data':      [59, 130, 246, 180],
    'Administrasi':    [139, 92, 246, 180],
    'Pek. Lapangan':   [245, 158, 11, 180],
    'Pengolahan Data': [249, 115, 22, 180],
    'Validasi & TTE':  [239, 68, 68, 180],
    'Selesai':         [16, 185, 129, 180],
}

PLOTLY_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(0,0,0,0)",
    font=dict(family="Inter, sans-serif", color="#8899aa", size=11),
    margin=dict(l=10, r=10, t=30, b=10),
)


# ══════════════════════════════════════════════════════════════════
# CUSTOM CSS
# ══════════════════════════════════════════════════════════════════
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    .stApp { background-color: #0a0e17; font-family: 'Inter', sans-serif; }

    .dashboard-header {
        background: linear-gradient(135deg, #0d1b2a 0%, #1b2838 50%, #0d1b2a 100%);
        border: 1px solid rgba(0, 255, 200, 0.08); border-radius: 16px;
        padding: 24px 36px; margin-bottom: 20px;
        display: flex; align-items: center; justify-content: space-between;
        box-shadow: 0 4px 30px rgba(0, 255, 200, 0.04);
    }
    .header-title { font-size: 26px; font-weight: 700; color: #e0e6ed; }
    .header-title span {
        background: linear-gradient(90deg, #00ffc8, #00b4d8);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .header-subtitle { font-size: 13px; color: #6b7b8d; margin-top: 2px; }
    .header-badge {
        background: rgba(0,255,200,0.08); border: 1px solid rgba(0,255,200,0.2);
        color: #00ffc8; padding: 6px 16px; border-radius: 20px; font-size: 12px;
    }

    .dark-card {
        background: linear-gradient(145deg, #111927 0%, #0f1520 100%);
        border: 1px solid rgba(255,255,255,0.05); border-radius: 14px;
        padding: 20px; margin-bottom: 16px;
        box-shadow: 0 2px 20px rgba(0,0,0,0.3);
    }
    .dark-card-title {
        font-size: 13px; font-weight: 600; color: #8899aa;
        text-transform: uppercase; letter-spacing: 1px; margin-bottom: 14px;
    }

    .metric-row { display: flex; gap: 12px; margin-bottom: 12px; }
    .metric-mini {
        flex: 1; background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.06); border-radius: 10px;
        padding: 14px; text-align: center;
    }
    .metric-mini .value { font-size: 22px; font-weight: 700; color: #e0e6ed; }
    .metric-mini .label { font-size: 11px; color: #6b7b8d; margin-top: 4px; }

    .custom-progress-wrapper { margin-bottom: 14px; }
    .custom-progress-label { display: flex; justify-content: space-between; margin-bottom: 5px; }
    .custom-progress-label .name { font-size: 12px; color: #8899aa; font-weight: 500; }
    .custom-progress-label .pct { font-size: 12px; font-weight: 600; }
    .custom-progress-bg {
        width: 100%; height: 8px; background: rgba(255,255,255,0.06);
        border-radius: 4px; overflow: hidden;
    }
    .custom-progress-fill { height: 100%; border-radius: 4px; transition: width 0.6s ease; }

    .timeline-container { position: relative; padding-left: 28px; }
    .timeline-container::before {
        content: ''; position: absolute; left: 10px; top: 0; bottom: 0; width: 2px;
        background: linear-gradient(180deg, #00ffc8, #f59e0b, #ef4444, #10b981); border-radius: 1px;
    }
    .timeline-item {
        position: relative; margin-bottom: 20px; padding: 14px 16px;
        background: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.06);
        border-radius: 10px;
    }
    .timeline-item::before {
        content: ''; position: absolute; left: -24px; top: 18px;
        width: 12px; height: 12px; border-radius: 50%; border: 2px solid;
    }
    .timeline-item.step-ok::before { border-color: #10b981; background: rgba(16,185,129,0.3); }
    .timeline-item.step-warn::before { border-color: #f59e0b; background: rgba(245,158,11,0.3); }
    .timeline-item.step-danger::before { border-color: #ef4444; background: rgba(239,68,68,0.3); }
    .timeline-item.step-info::before { border-color: #00b4d8; background: rgba(0,180,216,0.3); }
    .timeline-step-title { font-size: 13px; font-weight: 600; color: #e0e6ed; }
    .timeline-step-desc { font-size: 11px; color: #6b7b8d; margin-top: 4px; }
    .timeline-badge {
        display: inline-block; padding: 2px 10px; border-radius: 10px;
        font-size: 10px; font-weight: 600; margin-top: 6px;
    }
    .badge-ok { background: rgba(16,185,129,0.15); color: #34d399; }
    .badge-warn { background: rgba(245,158,11,0.15); color: #fbbf24; }
    .badge-danger { background: rgba(239,68,68,0.15); color: #f87171; }
    .badge-info { background: rgba(0,180,216,0.15); color: #22d3ee; }

    .pipeline-container { display: flex; gap: 8px; flex-wrap: wrap; }
    .pipeline-stage {
        flex: 1; min-width: 100px; background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.06); border-radius: 12px;
        padding: 16px 12px; text-align: center; position: relative;
    }
    .pipeline-stage .stage-count { font-size: 28px; font-weight: 700; margin: 6px 0; }
    .pipeline-stage .stage-label { font-size: 10px; color: #6b7b8d; text-transform: uppercase; letter-spacing: 0.5px; }
    .pipeline-stage .stage-icon { font-size: 20px; }

    .status-badge {
        display: inline-block; padding: 3px 10px; border-radius: 8px;
        font-size: 11px; font-weight: 600;
    }

    #MainMenu { visibility: hidden; }
    header { visibility: hidden; }
    footer { visibility: hidden; }
    .stDeployButton { display: none; }
    .stPlotlyChart { background: transparent !important; }
    .stDataFrame { border-radius: 10px; overflow: hidden; }
    div[data-testid="stCheckbox"] label p { font-size: 12px !important; color: #8899aa !important; }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════
# DATA LOADING FROM GOOGLE SHEETS
# ══════════════════════════════════════════════════════════════════
@st.cache_data(ttl=30)
def load_data():
    """Load data from Google Sheets CSV export. Cached for 30 seconds."""
    try:
        df = pd.read_csv(CSV_URL, header=None, skiprows=3, dtype=str)
        n = min(len(COL_NAMES), len(df.columns))
        df = df.iloc[:, :n]
        df.columns = COL_NAMES[:n]
        for c in COL_NAMES[n:]:
            df[c] = ''
        df = df.fillna('')
        df = df[df['no_berkas'].str.strip() != '']
        return df
    except Exception as e:
        st.error(f"⚠️ Gagal memuat data dari Google Sheets: {e}")
        return pd.DataFrame(columns=COL_NAMES)


def determine_status(row):
    """Determine berkas status from spreadsheet columns."""
    if str(row.get('di_307', '')).strip():
        return 'Selesai'

    posisi = str(row.get('posisi_berkas', '')).strip().lower()
    if posisi:
        if 'kasi' in posisi:
            return 'Validasi & TTE'
        if 'korsub' in posisi:
            return 'Validasi & TTE'
        if 'pemetaan' in posisi or 'sitata' in posisi:
            return 'Pengolahan Data'
        if 'ukur' in posisi or 'lapangan' in posisi:
            return 'Pek. Lapangan'
        if 'st' in posisi or 'administrasi' in posisi or 'pelaksana' in posisi:
            return 'Administrasi'
        if 'loket' in posisi or 'pendaftaran' in posisi or 'entri' in posisi:
            return 'Entri Data'
        return 'Dalam Proses'

    # Infer from which stage columns are filled (check latest first)
    if str(row.get('korsub', '')).strip() or str(row.get('kasi_sp', '')).strip():
        return 'Validasi & TTE'
    if str(row.get('pelaksana_sitata', '')).strip() or str(row.get('pelaksana_su', '')).strip():
        return 'Pengolahan Data'
    if str(row.get('petugas_pemetaan', '')).strip():
        return 'Pengolahan Data'
    if str(row.get('petugas_ukur', '')).strip():
        return 'Pek. Lapangan'
    if str(row.get('pelaksana_st', '')).strip():
        return 'Administrasi'
    if str(row.get('tgl_masuk', '')).strip():
        return 'Entri Data'
    return 'Belum Diproses'


# ── Load & process data ──
df = load_data()
if not df.empty:
    df['status'] = df.apply(determine_status, axis=1)
else:
    df['status'] = []

total_berkas = len(df)
berkas_selesai = (df['status'] == 'Selesai').sum() if not df.empty else 0
berkas_aktif = total_berkas - berkas_selesai
efisiensi = round(berkas_selesai / total_berkas * 100) if total_berkas > 0 else 0

# Count berkas stuck (entered > 7 days ago, not selesai)
today = datetime.now()
berkas_tertunda = 0
if not df.empty:
    dates = pd.to_datetime(df['tgl_masuk'], format='%d/%m/%Y', errors='coerce')
    mask = dates.notna() & (df['status'] != 'Selesai') & ((today - dates).dt.days > 7)
    berkas_tertunda = mask.sum()


# ══════════════════════════════════════════════════════════════════
# HEADER WITH REAL-TIME CLOCK
# ══════════════════════════════════════════════════════════════════
components.html("""
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap" rel="stylesheet">
<style>
    body { margin: 0; padding: 0; background: transparent; overflow: hidden; }
    .dashboard-header {
        background: linear-gradient(135deg, #0d1b2a 0%, #1b2838 50%, #0d1b2a 100%);
        border: 1px solid rgba(0, 255, 200, 0.08); border-radius: 16px;
        padding: 24px 36px; display: flex; align-items: center;
        justify-content: space-between;
        box-shadow: 0 4px 30px rgba(0, 255, 200, 0.04);
        font-family: 'Inter', sans-serif;
    }
    .header-title { font-size: 26px; font-weight: 700; color: #e0e6ed; }
    .header-title span {
        background: linear-gradient(90deg, #00ffc8, #00b4d8);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .header-subtitle { font-size: 13px; color: #6b7b8d; margin-top: 2px; }
    .header-badge {
        background: rgba(0,255,200,0.08); border: 1px solid rgba(0,255,200,0.2);
        color: #00ffc8; padding: 6px 16px; border-radius: 20px; font-size: 12px;
        white-space: nowrap;
    }
    .pulse { animation: pulse-glow 2s ease-in-out infinite; }
    @keyframes pulse-glow { 0%,100% { opacity:1; } 50% { opacity:0.5; } }
</style>
<div class="dashboard-header">
    <div>
        <div class="header-title">🌐 <span>GeoLogix</span> — Survei & Pelacakan Berkas Terintegrasi</div>
        <div class="header-subtitle">Dashboard Real-time · Data dari Google Sheets · Auto-refresh 30 detik</div>
    </div>
    <div class="header-badge"><span class="pulse">🟢</span> LIVE — <span id="live-clock">loading...</span></div>
</div>
<script>
function updateClock() {
    const now = new Date();
    const utc = now.getTime() + (now.getTimezoneOffset() * 60000);
    const wib = new Date(utc + (7 * 3600000));
    const months = ['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des'];
    const dd = String(wib.getDate()).padStart(2, '0');
    const mon = months[wib.getMonth()];
    const yyyy = wib.getFullYear();
    const hh = String(wib.getHours()).padStart(2, '0');
    const mm = String(wib.getMinutes()).padStart(2, '0');
    const ss = String(wib.getSeconds()).padStart(2, '0');
    document.getElementById('live-clock').textContent = dd + ' ' + mon + ' ' + yyyy + ', ' + hh + ':' + mm + ':' + ss + ' WIB';
}
updateClock();
setInterval(updateClock, 1000);
</script>
""", height=90)


# ══════════════════════════════════════════════════════════════════
# KPI METRIC STRIP
# ══════════════════════════════════════════════════════════════════
st.markdown(f"""
<div class="metric-row">
    <div class="metric-mini">
        <div class="value">{total_berkas}</div>
        <div class="label">Total Berkas</div>
    </div>
    <div class="metric-mini">
        <div class="value" style="color:#00ffc8;">{berkas_selesai}</div>
        <div class="label">Selesai</div>
    </div>
    <div class="metric-mini">
        <div class="value" style="color:#00b4d8;">{berkas_aktif}</div>
        <div class="label">Dalam Proses</div>
    </div>
    <div class="metric-mini">
        <div class="value" style="color:#f59e0b;">{berkas_tertunda}</div>
        <div class="label">Tertunda (&gt;7 hari)</div>
    </div>
</div>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════
# 3-KOLOM LAYOUT
# ══════════════════════════════════════════════════════════════════
col_left, col_center, col_right = st.columns([1, 2, 1], gap="medium")


# ─── KOLOM KIRI: METRIK KINERJA ─────────────────────────────────
with col_left:
    # === Gauge: Efisiensi Penyelesaian ===
    st.markdown('<div class="dark-card"><div class="dark-card-title">📊 Efisiensi Penyelesaian</div>', unsafe_allow_html=True)
    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number", value=efisiensi,
        number={"suffix": "%", "font": {"size": 36, "color": "#e0e6ed"}},
        gauge=dict(
            axis=dict(range=[0, 100], tickwidth=0, tickcolor="rgba(0,0,0,0)", dtick=25,
                      tickfont=dict(size=9, color="#4a5568")),
            bar=dict(color="#00ffc8", thickness=0.7),
            bgcolor="rgba(255,255,255,0.04)", borderwidth=0,
            steps=[
                dict(range=[0, 50], color="rgba(239,68,68,0.1)"),
                dict(range=[50, 75], color="rgba(245,158,11,0.1)"),
                dict(range=[75, 100], color="rgba(0,255,200,0.08)"),
            ],
            shape="angular",
        ),
    ))
    fig_gauge.update_layout(**PLOTLY_LAYOUT, height=200)
    fig_gauge.update_layout(margin=dict(l=20, r=20, t=20, b=10))
    st.plotly_chart(fig_gauge, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

    # === Area Chart: Berkas Masuk per Bulan ===
    st.markdown('<div class="dark-card"><div class="dark-card-title">📈 Berkas Masuk per Bulan</div>', unsafe_allow_html=True)
    month_names = {1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mei", 6: "Jun",
                   7: "Jul", 8: "Agu", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Des"}
    if not df.empty:
        dates_parsed = pd.to_datetime(df['tgl_masuk'], format='%d/%m/%Y', errors='coerce')
        monthly = dates_parsed.dropna().dt.month.value_counts().sort_index()
        chart_months = [month_names.get(m, str(m)) for m in monthly.index]
        chart_values = monthly.values.tolist()
    else:
        chart_months = list(month_names.values())[:6]
        chart_values = [0] * 6

    fig_speed = go.Figure()
    fig_speed.add_trace(go.Scatter(
        x=chart_months, y=chart_values, mode="lines+markers",
        line=dict(color="#00b4d8", width=2.5, shape="spline"),
        marker=dict(size=6, color="#00ffc8", line=dict(width=1.5, color="#0a0e17")),
        fill="tozeroy", fillcolor="rgba(0,180,216,0.08)",
    ))
    fig_speed.update_layout(**PLOTLY_LAYOUT, height=180,
        xaxis=dict(showgrid=False, zeroline=False),
        yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.04)", zeroline=False),
    )
    st.plotly_chart(fig_speed, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

    # === Progress Bars: Status Pipeline ===
    st.markdown('<div class="dark-card"><div class="dark-card-title">🎯 Progress Pipeline</div>', unsafe_allow_html=True)
    stage_idx = {s: i for i, s in enumerate(STAGE_LIST)}
    if total_berkas > 0:
        past_entri = sum(1 for s in df['status'] if stage_idx.get(s, 0) >= 1)
        past_admin = sum(1 for s in df['status'] if stage_idx.get(s, 0) >= 2)
        past_lapangan = sum(1 for s in df['status'] if stage_idx.get(s, 0) >= 3)
        targets = [
            {"nama": "Sudah Entri Data", "pct": round(past_entri / total_berkas * 100), "color": "#3b82f6"},
            {"nama": "Sudah Administrasi", "pct": round(past_admin / total_berkas * 100), "color": "#8b5cf6"},
            {"nama": "Sudah Pek. Lapangan", "pct": round(past_lapangan / total_berkas * 100), "color": "#f59e0b"},
        ]
    else:
        targets = [
            {"nama": "Sudah Entri Data", "pct": 0, "color": "#3b82f6"},
            {"nama": "Sudah Administrasi", "pct": 0, "color": "#8b5cf6"},
            {"nama": "Sudah Pek. Lapangan", "pct": 0, "color": "#f59e0b"},
        ]
    progress_html = ""
    for t in targets:
        progress_html += f"""
        <div class="custom-progress-wrapper">
            <div class="custom-progress-label">
                <span class="name">{t['nama']}</span>
                <span class="pct" style="color:{t['color']};">{t['pct']}%</span>
            </div>
            <div class="custom-progress-bg">
                <div class="custom-progress-fill" style="width:{t['pct']}%; background: linear-gradient(90deg, {t['color']}, {t['color']}88);"></div>
            </div>
        </div>
        """
    st.markdown(progress_html, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # === Donut: Distribusi Jenis Kegiatan ===
    st.markdown('<div class="dark-card"><div class="dark-card-title">📋 Distribusi Jenis Kegiatan</div>', unsafe_allow_html=True)
    if not df.empty:
        # Simplify jenis names
        def simplify_jenis(j):
            j = str(j).strip()
            if 'Pemecahan' in j:
                return 'Pemecahan'
            if 'Pemisahan' in j:
                return 'Pemisahan'
            if 'Pengukuran' in j:
                return 'Pengukuran'
            if 'Penggabungan' in j:
                return 'Penggabungan'
            if 'Penataan' in j:
                return 'Penataan'
            return j if j else 'Lainnya'

        df_jenis = df['jenis_kegiatan'].apply(simplify_jenis).value_counts()
        donut_labels = df_jenis.index.tolist()
        donut_values = df_jenis.values.tolist()
    else:
        donut_labels = ['Tidak ada data']
        donut_values = [1]

    colors_donut = ["#3b82f6", "#14b8a6", "#84cc16", "#f59e0b", "#ef4444", "#8b5cf6"]
    fig_donut = go.Figure(go.Pie(
        labels=donut_labels, values=donut_values, hole=0.65,
        marker=dict(colors=colors_donut[:len(donut_labels)], line=dict(color="#0a0e17", width=2)),
        textinfo="percent", textfont=dict(size=11, color="#e0e6ed"),
    ))
    fig_donut.update_layout(**PLOTLY_LAYOUT, height=220,
        legend=dict(orientation="v", yanchor="middle", y=0.5, xanchor="right", x=1.3,
                    font=dict(size=10, color="#8899aa")),
        showlegend=True,
        annotations=[dict(
            text=f"<b>{total_berkas}</b><br><span style='font-size:10px;color:#6b7b8d;'>Total</span>",
            x=0.44, y=0.5, font=dict(size=18, color="#e0e6ed"), showarrow=False,
        )],
    )
    st.plotly_chart(fig_donut, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)


# ─── KOLOM TENGAH: POSISI BERKAS REALTIME + PIPELINE & TABEL ────
with col_center:
    # === 🆕 POSISI BERKAS REAL-TIME (Prominently displayed) ===
    import re as _re
    now_str = datetime.now().strftime('%d %b %Y, %H:%M:%S WIB')

    def is_valid_name(name):
        name = str(name).strip()
        if not name or len(name) < 3:
            return False
        if _re.search(r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}', name):
            return False
        if name.isdigit():
            return False
        return True

    st.markdown(f"""
    <div style="
        background: linear-gradient(135deg, #0d1b2a 0%, #0a1628 60%, #0d1b2a 100%);
        border: 1px solid rgba(0,255,200,0.18);
        border-radius: 18px;
        padding: 22px 24px 18px 24px;
        margin-bottom: 18px;
        box-shadow: 0 0 40px rgba(0,255,200,0.07);
    ">
      <div style="display:flex; align-items:center; justify-content:space-between; margin-bottom:16px;">
        <div>
          <div style="font-size:20px; font-weight:800; color:#e0e6ed; letter-spacing:1px;">
            📋 POSISI BERKAS
          </div>
          <div style="font-size:11px; color:#00ffc8; margin-top:3px; font-weight:600; letter-spacing:2px;">
            ⚡ REAL TIME — {now_str}
          </div>
        </div>
        <div style="background:rgba(0,255,200,0.1); border:1px solid rgba(0,255,200,0.3);
                    border-radius:12px; padding:8px 18px; font-size:13px; color:#00ffc8; font-weight:700;">
          {len(df[df['posisi_berkas'].str.strip() != '']) if not df.empty else 0} Berkas Aktif
        </div>
      </div>
    """, unsafe_allow_html=True)

    if not df.empty:
        import re as _re

        def is_valid_name(name):
            name = str(name).strip()
            if not name or len(name) < 3:
                return False
            if _re.search(r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}', name):
                return False
            if name.isdigit():
                return False
            return True

        df_ukur = df[df['petugas_ukur'].apply(is_valid_name)].copy()

        if not df_ukur.empty:
            # Normalize posisi_berkas — empty → "Tidak Ada Posisi"
            df_ukur['posisi_label'] = df_ukur['posisi_berkas'].apply(
                lambda x: str(x).strip().upper() if str(x).strip() else 'TIDAK ADA POSISI'
            )

            # Get unique posisi values and assign colors
            all_posisi = df_ukur['posisi_label'].unique().tolist()
            posisi_color_map = {
                'SELESAI': '#10b981',
                'KASI': '#10b981',
                'KORSUB 1': '#ef4444',
                'KORSUB': '#ef4444',
                'PETUGAS UKUR': '#f59e0b',
                'PETUGAS PEMETAAN': '#f97316',
                'ADMINISTRASI': '#8b5cf6',
                'ENTRI DATA': '#3b82f6',
                'TIDAK ADA POSISI': '#374151',
            }
            default_colors = ['#6366f1','#14b8a6','#84cc16','#ec4899','#a78bfa','#fb923c','#38bdf8']
            for i, p in enumerate([x for x in all_posisi if x not in posisi_color_map]):
                posisi_color_map[p] = default_colors[i % len(default_colors)]

            # Build pivot: petugas_ukur × posisi_label
            pivot = df_ukur.groupby(['petugas_ukur', 'posisi_label']).size().unstack(fill_value=0)
            petugas_names = pivot.index.tolist()
            # Shorten names for x-axis: use first name only if > 15 chars
            short_names = [n.split()[0] + ' ' + n.split()[-1] if len(n) > 16 and len(n.split()) > 1 else n
                           for n in petugas_names]
            total_per_petugas = pivot.sum(axis=1).tolist()

            fig_posisi = go.Figure()
            for posisi in pivot.columns:
                clr = posisi_color_map.get(posisi.upper(), '#6b7b8d')
                fig_posisi.add_trace(go.Bar(
                    x=short_names,
                    y=pivot[posisi].tolist(),
                    name=posisi.title(),
                    marker=dict(color=clr, line=dict(width=0), cornerradius=4),
                    text=[v if v > 0 else '' for v in pivot[posisi].tolist()],
                    textposition='inside',
                    textfont=dict(size=10, color='#ffffff', family='Inter'),
                    hovertemplate=(
                        '<b>%{x}</b><br>'
                        f'Posisi: {posisi.title()}<br>'
                        'Jumlah: %{y} berkas<extra></extra>'
                    ),
                ))

            # Add total annotation on top of each bar
            posisi_layout = {**PLOTLY_LAYOUT, 'margin': dict(l=10, r=10, t=50, b=10)}
            fig_posisi.update_layout(
                **posisi_layout,
                barmode='stack',
                height=340,
                xaxis=dict(
                    showgrid=False, zeroline=False,
                    tickfont=dict(size=9, color='#8899aa'),
                    tickangle=-15,
                ),
                yaxis=dict(
                    showgrid=True, gridcolor='rgba(255,255,255,0.05)',
                    zeroline=False,
                    title=dict(text='Jumlah Berkas', font=dict(size=10, color='#6b7b8d')),
                ),
                legend=dict(
                    orientation='h', yanchor='bottom', y=1.02,
                    xanchor='left', x=0,
                    font=dict(size=9, color='#8899aa'),
                    bgcolor='rgba(0,0,0,0)',
                ),
            )
            # Add total labels on top
            for i, (name, total) in enumerate(zip(short_names, total_per_petugas)):
                fig_posisi.add_annotation(
                    x=name, y=total,
                    text=f'<b>{total}</b>',
                    showarrow=False,
                    yshift=8,
                    font=dict(size=12, color='#00ffc8', family='Inter'),
                )

            st.plotly_chart(fig_posisi, use_container_width=True, config={"displayModeBar": False})

            # Summary: per-posisi badge menggunakan st.columns agar tidak jadi raw HTML
            posisi_list = sorted(pivot.columns)
            badge_cols = st.columns(len(posisi_list)) if posisi_list else []
            for idx, posisi in enumerate(posisi_list):
                clr = posisi_color_map.get(posisi.upper(), '#6b7b8d')
                total_p = int(pivot[posisi].sum())
                with badge_cols[idx]:
                    st.markdown(
                        f'<div style="background:{clr}18;border:1px solid {clr}40;border-radius:8px;'
                        f'padding:5px 8px;font-size:10px;color:{clr};font-weight:600;text-align:center;">'
                        f'{posisi.title()}<br><span style="font-size:16px;color:#e0e6ed;">{total_p}</span></div>',
                        unsafe_allow_html=True
                    )

        else:
            st.info('Tidak ada data petugas ukur.')
    else:
        st.info('Memuat data...')

    st.markdown('</div>', unsafe_allow_html=True)  # end posisi berkas card


    # === Pipeline Stage Cards ===
    st.markdown('<div class="dark-card"><div class="dark-card-title">🔄 Alur Perjalanan Berkas</div>', unsafe_allow_html=True)
    status_counts = df['status'].value_counts().to_dict() if not df.empty else {}
    pipe_cols = st.columns(len(STAGE_LIST))
    for i, stage in enumerate(STAGE_LIST):
        count = status_counts.get(stage, 0)
        color = STAGE_COLORS.get(stage, '#6b7b8d')
        icon = STAGE_ICONS.get(stage, '📄')
        with pipe_cols[i]:
            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.03); border:1px solid {color}30;
                        border-radius:12px; padding:16px 8px; text-align:center;">
                <div style="font-size:20px;">{icon}</div>
                <div style="font-size:28px; font-weight:700; color:{color}; margin:6px 0;">{count}</div>
                <div style="font-size:9px; color:#6b7b8d; text-transform:uppercase; letter-spacing:0.5px;">{stage}</div>
            </div>
            """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # === Peta Interaktif Lokasi Berkas ===
    st.markdown('<div class="dark-card"><div class="dark-card-title">🗺️ Peta Lokasi Berkas</div>', unsafe_allow_html=True)
    if not df.empty:
        np.random.seed(42)
        map_data = []
        for _, row in df.iterrows():
            kec = str(row.get('kecamatan', '')).strip().lower()
            desa = str(row.get('desa', '')).strip().lower()
            coords = KEC_COORDS.get(kec) or KEC_COORDS.get(desa) or None
            if coords:
                lat = coords[0] + np.random.uniform(-0.008, 0.008)
                lon = coords[1] + np.random.uniform(-0.008, 0.008)
            else:
                lat = DEFAULT_CENTER[0] + np.random.uniform(-0.03, 0.03)
                lon = DEFAULT_CENTER[1] + np.random.uniform(-0.03, 0.03)
            status = row.get('status', 'Belum Diproses')
            map_data.append({
                'lat': lat, 'lon': lon,
                'color': STAGE_MAP_COLORS.get(status, [107, 114, 128, 180]),
                'no_berkas': row.get('no_berkas', ''),
                'pemohon': row.get('nama_pemohon', ''),
                'status': status,
                'kecamatan': row.get('kecamatan', '-'),
            })
        df_map = pd.DataFrame(map_data)

        scatter_layer = pdk.Layer(
            'ScatterplotLayer', data=df_map,
            get_position=['lon', 'lat'], get_color='color',
            get_radius=800, pickable=True, opacity=0.85,
            stroked=True, get_line_color=[255, 255, 255, 40],
            line_width_min_pixels=1, auto_highlight=True,
            highlight_color=[0, 255, 200, 80],
        )
        view = pdk.ViewState(
            latitude=DEFAULT_CENTER[0], longitude=DEFAULT_CENTER[1],
            zoom=9.5, pitch=10, bearing=0,
        )
        deck = pdk.Deck(
            layers=[scatter_layer], initial_view_state=view,
            map_style='mapbox://styles/mapbox/dark-v11',
            tooltip={
                'html': "<div style='padding:8px;font-family:Inter,sans-serif;'>"
                        "<b style='color:#00ffc8;'>{no_berkas}</b><br/>"
                        "<span style='color:#ccc;'>Pemohon:</span> {pemohon}<br/>"
                        "<span style='color:#ccc;'>Status:</span> {status}<br/>"
                        "<span style='color:#ccc;'>Kecamatan:</span> {kecamatan}"
                        "</div>",
                'style': {
                    'backgroundColor': '#1a2332', 'color': '#e0e6ed',
                    'border': '1px solid rgba(0,255,200,0.2)',
                    'border-radius': '8px', 'font-size': '12px',
                },
            },
        )
        st.pydeck_chart(deck, height=380)
    else:
        st.info('Tidak ada data lokasi.')
    st.markdown('</div>', unsafe_allow_html=True)

    # === Horizontal Bar: Berkas per Status ===
    st.markdown('<div class="dark-card"><div class="dark-card-title">📊 Distribusi Status Berkas</div>', unsafe_allow_html=True)
    stage_order = [s for s in STAGE_LIST if status_counts.get(s, 0) > 0]
    stage_vals = [status_counts.get(s, 0) for s in stage_order]
    stage_clrs = [STAGE_COLORS.get(s, '#6b7b8d') for s in stage_order]

    if stage_order:
        fig_bar = go.Figure(go.Bar(
            y=stage_order, x=stage_vals, orientation='h',
            marker=dict(color=stage_clrs, cornerradius=6),
            text=stage_vals, textposition='auto',
            textfont=dict(color="#e0e6ed", size=12, family="Inter"),
        ))
        fig_bar.update_layout(**PLOTLY_LAYOUT, height=250,
            xaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.04)", zeroline=False),
            yaxis=dict(showgrid=False, autorange="reversed"),
        )
        st.plotly_chart(fig_bar, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

    # === Data Table ===
    st.markdown('<div class="dark-card"><div class="dark-card-title">📄 Rangkuman Status Berkas</div>', unsafe_allow_html=True)
    if not df.empty:
        status_icons_map = {
            'Selesai': '🟢', 'Validasi & TTE': '🔴', 'Pengolahan Data': '🟠',
            'Pek. Lapangan': '🟡', 'Administrasi': '🟣', 'Entri Data': '🔵',
            'Belum Diproses': '⚪', 'Dalam Proses': '⚪',
        }
        df_display = pd.DataFrame({
            'No Berkas': df['no_berkas'],
            'DI 302': df['di_302'],
            'Pemohon': df['nama_pemohon'],
            'Jenis Kegiatan': df['jenis_kegiatan'],
            'Lokasi': df.apply(lambda r: f"{r['desa']}, {r['kecamatan']}" if r['desa'].strip() and r['kecamatan'].strip()
                               else r['desa'].strip() or r['kecamatan'].strip() or '-', axis=1),
            'Status': df['status'].apply(lambda s: f"{status_icons_map.get(s, '⚪')} {s}"),
            'Posisi Berkas': df['posisi_berkas'],
            'DI 307': df['di_307'],
            'Keterangan': df['keterangan'],
        })
        st.dataframe(
            df_display, use_container_width=True, height=400, hide_index=True,
            column_config={
                "No Berkas": st.column_config.TextColumn("No Berkas", width="small"),
                "Pemohon": st.column_config.TextColumn("Pemohon", width="medium"),
                "Lokasi": st.column_config.TextColumn("Lokasi", width="medium"),
                "Status": st.column_config.TextColumn("Status", width="medium"),
                "Keterangan": st.column_config.TextColumn("Keterangan", width="large"),
            },
        )
    else:
        st.info("Tidak ada data berkas.")
    st.markdown('</div>', unsafe_allow_html=True)


# ─── KOLOM KANAN: ANALISIS & BEBAN KERJA ────────────────────────
with col_right:
    # === Bottleneck Timeline (from real data) ===
    st.markdown('<div class="dark-card"><div class="dark-card-title">⚠️ Analisis Hambatan</div>', unsafe_allow_html=True)

    # Calculate bottleneck data
    berkas_baru = 0
    if not df.empty:
        dates_p = pd.to_datetime(df['tgl_masuk'], format='%d/%m/%Y', errors='coerce')
        berkas_minggu_ini = ((today - dates_p).dt.days <= 7).sum()
        berkas_baru = int(berkas_minggu_ini)

    # Find the stage with most berkas (bottleneck)
    active_stages = {k: v for k, v in status_counts.items() if k not in ('Selesai', 'Belum Diproses')}
    bottleneck_stage = max(active_stages, key=active_stages.get) if active_stages else 'N/A'
    bottleneck_count = active_stages.get(bottleneck_stage, 0)

    selesai_minggu = berkas_selesai  # simplified

    st.markdown(f"""
    <div class="timeline-container">
        <div class="timeline-item step-info">
            <div class="timeline-step-title">📥 Berkas Masuk (7 Hari Terakhir)</div>
            <div class="timeline-step-desc">{berkas_baru} berkas baru diterima minggu ini</div>
            <div class="timeline-badge badge-info">Total aktif: {berkas_aktif}</div>
        </div>
        <div class="timeline-item step-warn">
            <div class="timeline-step-title">⚠️ Berkas Tertunda</div>
            <div class="timeline-step-desc">{berkas_tertunda} berkas tertunda lebih dari 7 hari</div>
            <div class="timeline-badge badge-warn">{"PERLU PERHATIAN" if berkas_tertunda > 0 else "AMAN"}</div>
        </div>
        <div class="timeline-item step-danger">
            <div class="timeline-step-title">🔴 Bottleneck: {bottleneck_stage}</div>
            <div class="timeline-step-desc">{bottleneck_count} berkas menumpuk di tahap {bottleneck_stage}</div>
            <div class="timeline-badge badge-danger">{"KRITIS" if bottleneck_count > 5 else "MONITOR"}</div>
        </div>
        <div class="timeline-item step-ok">
            <div class="timeline-step-title">✅ Berkas Selesai</div>
            <div class="timeline-step-desc">{berkas_selesai} berkas sudah selesai diproses</div>
            <div class="timeline-badge badge-ok">SELESAI: {efisiensi}%</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # === Bar Chart: Beban Kerja per Petugas ===
    st.markdown('<div class="dark-card"><div class="dark-card-title">👥 Beban Kerja Petugas</div>', unsafe_allow_html=True)
    if not df.empty:
        import re
        import pandas as pd

        # Nilai yang jelas bukan nama orang
        BUKAN_NAMA = {'orang lama', 'selawati', 'korsub 1', 'korsub 2', 'korsub 1 dan 2',
                      'kasi sp', 'selesai', 'petugas ukur', 'kasi', 'real time', 'korsub',
                      'seksi 2 (selesai)', 'seksi loket', '-', 'nan', '', 'none'}

        def is_nama_orang(val):
            name = str(val).strip()
            if not name or name.lower() in BUKAN_NAMA:
                return False
            if len(name) < 3:
                return False
            # Tolak jika mengandung angka tanggal (dd/mm/yyyy atau dd-mm-yyyy)
            if re.search(r'\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}', name):
                return False
            # Tolak jika semua angka
            if re.match(r'^[\d\s]+$', name):
                return False
            # Tolak jika seperti nomor berkas (misal: 2261-2262/2026)
            if re.match(r'^[\d/\-]+$', name):
                return False
            return True

        # Kolom petugas yang hanya berisi nama orang (bukan tanggal)
        KOLOM_PETUGAS = {
            'pelaksana_st':     'Administrasi',
            'petugas_ukur':     'Pek. Lapangan',
            'petugas_pemetaan': 'Pengolahan Data',
            'pelaksana_su':     'Pengolahan Data',
            'pelaksana_sitata': 'Validasi & TTE',
            'korsub':           'Validasi & TTE',
        }

        petugas_data = []
        for _, row in df.iterrows():
            for col, tahap in KOLOM_PETUGAS.items():
                val = row.get(col, '')
                if is_nama_orang(val):
                    petugas_data.append({'Petugas': str(val).strip(), 'Tahap': tahap})

        if petugas_data:
            df_petugas = pd.DataFrame(petugas_data)
            petugas_count = df_petugas['Petugas'].value_counts().head(8)

            fig_beban = go.Figure(go.Bar(
                x=petugas_count.index, y=petugas_count.values,
                marker=dict(
                    color=['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#14b8a6', '#f97316', '#6366f1'][:len(petugas_count)],
                    cornerradius=4,
                ),
                text=petugas_count.values, textposition='auto',
                textfont=dict(color="#e0e6ed", size=11),
            ))
            fig_beban.update_layout(**PLOTLY_LAYOUT, height=300,
                xaxis=dict(showgrid=False, tickangle=-25, tickfont=dict(size=8, color="#6b7b8d")),
                yaxis=dict(showgrid=True, gridcolor="rgba(255,255,255,0.04)", zeroline=False),
            )
            st.plotly_chart(fig_beban, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Data petugas belum tersedia.")
    st.markdown('</div>', unsafe_allow_html=True)

    # === Quick Stats ===
    kec_count = df[df['kecamatan'].str.strip() != '']['kecamatan'].nunique() if not df.empty else 0
    jenis_count = df[df['jenis_kegiatan'].str.strip() != '']['jenis_kegiatan'].nunique() if not df.empty else 0
    st.markdown(f"""
    <div class="dark-card">
        <div class="dark-card-title">📊 Ringkasan</div>
        <div style="display:flex; gap:10px; flex-wrap:wrap;">
            <div style="flex:1; min-width:100px; background:rgba(59,130,246,0.08); border:1px solid rgba(59,130,246,0.15); border-radius:10px; padding:14px; text-align:center;">
                <div style="font-size:20px; font-weight:700; color:#60a5fa;">{kec_count}</div>
                <div style="font-size:10px; color:#6b7b8d; margin-top:2px;">Kecamatan</div>
            </div>
            <div style="flex:1; min-width:100px; background:rgba(16,185,129,0.08); border:1px solid rgba(16,185,129,0.15); border-radius:10px; padding:14px; text-align:center;">
                <div style="font-size:20px; font-weight:700; color:#34d399;">{jenis_count}</div>
                <div style="font-size:10px; color:#6b7b8d; margin-top:2px;">Jenis Layanan</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════
# FOOTER
# ══════════════════════════════════════════════════════════════════
st.markdown(f"""
<div style="text-align:center; padding:20px 0 10px 0; border-top:1px solid rgba(255,255,255,0.04); margin-top:30px;">
    <span style="font-size:12px; color:#4a5568;">
        GeoLogix v2.0 · Connected to Google Sheets · Auto-refresh 30s · © 2026
    </span>
</div>
""", unsafe_allow_html=True)
