"""
Simulasi Antrean Loket Pelayanan Sederhana (FIFO).
Nomor antrean 1 sampai 50, setelah 50 kembali ke 1.
Arah desain ada di DESIGN.md, tema warna di .streamlit/config.toml.
Jalankan lokal: streamlit run app.py
"""
import random
from collections import deque
from datetime import datetime, timedelta, timezone

import streamlit as st

MAX_NOMOR = 50
WIB = timezone(timedelta(hours=7))

st.set_page_config(page_title="Antrean Loket", layout="wide")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&display=swap');
:root{--ink:#1B2A2F;--paper:#F6F3EC;--card:#FFFDF8;--green:#0F5C4D;--amber:#E8B923;--muted:#55656A;--line:#BDB5A3;}
.stApp, .stApp p, .stApp label, .stApp button, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp input{
  font-family:'Atkinson Hyperlegible','Segoe UI',system-ui,sans-serif;}
.block-container{max-width:72rem;padding-top:2.5rem;}
.stApp h1{font-size:2rem;font-weight:700;}
.stApp h2{font-size:1.3rem;font-weight:700;}

.hero{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(0,1fr);background:var(--amber);color:var(--ink);border-radius:6px;overflow:hidden;margin:.5rem 0 1rem;}
.hero-main{padding:1.5rem 2rem;border-right:2px dashed var(--ink);}
.hero-label{font-size:1.05rem;font-weight:700;margin:0;}
.hero-number{font-size:clamp(4.5rem,16vw,8.5rem);line-height:1;font-weight:700;margin:.25rem 0 0;font-variant-numeric:tabular-nums;}
.hero-note{margin:.5rem 0 0;font-size:1rem;}
.stats{margin:0;padding:1.25rem 1.5rem;display:flex;flex-direction:column;justify-content:center;}
.stats div{display:flex;justify-content:space-between;align-items:baseline;gap:1rem;padding:.4rem 0;border-bottom:1px solid rgba(27,42,47,.35);}
.stats div:last-child{border-bottom:0;}
.stats dt{font-size:1rem;}
.stats dd{margin:0;font-size:1.4rem;font-weight:700;font-variant-numeric:tabular-nums;text-align:right;}

.hint{margin:0 0 .75rem;color:var(--ink);}
.tickets{display:flex;flex-wrap:wrap;gap:.5rem;list-style:none;padding:0;margin:0;}
.ticket{min-width:3.25rem;text-align:center;padding:.45rem .6rem;border:1.5px solid var(--ink);border-radius:6px;background:var(--card);color:var(--ink);font-weight:700;font-variant-numeric:tabular-nums;}
.ticket.next{background:var(--green);border-color:var(--green);color:#fff;}
.empty{border:1.5px dashed var(--ink);border-radius:6px;padding:1rem;color:var(--ink);}

.log-wrap{max-height:22rem;overflow:auto;border:1px solid var(--line);border-radius:6px;background:var(--card);}
.log{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;color:var(--ink);}
.log th,.log td{padding:.55rem .75rem;text-align:left;border-bottom:1px solid var(--line);}
.log th{font-weight:700;background:var(--card);position:sticky;top:0;}
.log td.n{font-weight:700;}
.avg{margin:.75rem 0 0;color:var(--ink);}

.stButton>button{width:100%;min-height:2.75rem;font-weight:700;border-radius:6px;transition:background-color .15s,color .15s;}
.stButton>button:focus-visible{outline:3px solid var(--ink);outline-offset:2px;}
.stButton>button[kind="secondary"],.stButton>[data-testid="stBaseButton-secondary"]{border:1.5px solid var(--ink);color:var(--ink);background:transparent;}

@media (max-width:640px){
  .hero{grid-template-columns:1fr;}
  .hero-main{border-right:0;border-bottom:2px dashed var(--ink);padding:1.25rem;}
}
@media (prefers-reduced-motion:reduce){*{transition:none !important;animation:none !important;}}
</style>
"""


# ---------- State ----------
def init_state():
    if "antrean" not in st.session_state:
        st.session_state.antrean = deque()   # nomor yang sedang menunggu
        st.session_state.waktu_datang = {}    # nomor -> waktu datang
        st.session_state.nomor_berikut = 1    # nomor yang akan diberikan
        st.session_state.sedang_dilayani = None
        st.session_state.riwayat = []         # daftar layanan selesai


def mulai_ulang():
    for k in ["antrean", "waktu_datang", "nomor_berikut", "sedang_dilayani", "riwayat"]:
        st.session_state.pop(k, None)
    init_state()


# ---------- Logika antrean ----------
def ambil_nomor():
    """Pelanggan baru mengambil nomor. Setelah 50 kembali ke 1."""
    s = st.session_state
    if len(s.antrean) >= MAX_NOMOR:
        return False
    nomor = s.nomor_berikut
    s.antrean.append(nomor)                   # masuk di belakang (FIFO)
    s.waktu_datang[nomor] = datetime.now(WIB)
    s.nomor_berikut = 1 if nomor == MAX_NOMOR else nomor + 1
    return True


def panggil_berikutnya():
    """Loket memanggil pelanggan terdepan (FIFO)."""
    s = st.session_state
    if not s.antrean:
        return False
    nomor = s.antrean.popleft()               # keluar dari depan (FIFO)
    datang = s.waktu_datang.pop(nomor)
    dipanggil = datetime.now(WIB)
    s.sedang_dilayani = nomor
    s.riwayat.append({
        "nomor": nomor,
        "datang": datang.strftime("%H:%M:%S"),
        "dipanggil": dipanggil.strftime("%H:%M:%S"),
        "tunggu": int((dipanggil - datang).total_seconds()),
    })
    return True


def simulasi(jumlah_datang, jumlah_layani):
    for _ in range(jumlah_datang):
        if not ambil_nomor():
            break
    for _ in range(jumlah_layani):
        if not panggil_berikutnya():
            break


def jalankan_simulasi():
    simulasi(int(st.session_state.n_datang), int(st.session_state.n_layani))


def simulasi_acak():
    simulasi(random.randint(3, 15), random.randint(1, 8))


# ---------- Tampilan ----------
def hero_html():
    s = st.session_state
    nomor = s.sedang_dilayani
    tunggu = [r["tunggu"] for r in s.riwayat]
    rata = f"{sum(tunggu) / len(tunggu):.1f} detik" if tunggu else "belum ada data"
    teks = str(nomor) if nomor is not None else "-"
    ket = "Silakan menuju loket." if nomor is not None else "Belum ada nomor yang dipanggil."
    return (
        '<section class="hero" aria-label="Status loket">'
        '<div class="hero-main">'
        '<p class="hero-label">Sedang dilayani</p>'
        f'<p class="hero-number" aria-live="polite">{teks}</p>'
        f'<p class="hero-note">{ket}</p>'
        '</div>'
        '<dl class="stats">'
        f'<div><dt>Menunggu</dt><dd>{len(s.antrean)}</dd></div>'
        f'<div><dt>Sudah dilayani</dt><dd>{len(s.riwayat)}</dd></div>'
        f'<div><dt>Nomor yang akan diambil</dt><dd>{s.nomor_berikut}</dd></div>'
        f'<div><dt>Rata-rata tunggu</dt><dd>{rata}</dd></div>'
        '</dl>'
        '</section>'
    )


def tickets_html():
    daftar = list(st.session_state.antrean)
    if not daftar:
        return ('<div class="empty">Belum ada yang menunggu. '
                'Tekan "Ambil nomor antrean" untuk menambah.</div>')
    item = "".join(
        f'<li class="ticket{" next" if i == 0 else ""}">{n}</li>'
        for i, n in enumerate(daftar)
    )
    return (
        f'<p class="hint">Dipanggil berikutnya: nomor <strong>{daftar[0]}</strong>. '
        'Urutan dari depan ke belakang.</p>'
        f'<ol class="tickets" aria-label="Urutan antrean">{item}</ol>'
    )


def riwayat_html():
    rows = st.session_state.riwayat
    if not rows:
        return '<div class="empty">Belum ada pelanggan yang dilayani.</div>'
    baris = "".join(
        f'<tr><td class="n">{r["nomor"]}</td><td>{r["datang"]}</td>'
        f'<td>{r["dipanggil"]}</td><td>{r["tunggu"]}</td></tr>'
        for r in reversed(rows)
    )
    return (
        '<div class="log-wrap" tabindex="0" role="region" aria-label="Riwayat pelayanan">'
        '<table class="log"><thead><tr><th scope="col">Nomor</th>'
        '<th scope="col">Datang (WIB)</th><th scope="col">Dipanggil (WIB)</th>'
        '<th scope="col">Tunggu (detik)</th></tr></thead>'
        f'<tbody>{baris}</tbody></table></div>'
    )


init_state()
st.markdown(CSS, unsafe_allow_html=True)

st.title("Loket Pelayanan")
st.caption("Antrean FIFO: yang datang lebih dulu dilayani lebih dulu. Nomor 1 sampai 50, setelah 50 kembali ke 1.")

st.markdown(hero_html(), unsafe_allow_html=True)

penuh = len(st.session_state.antrean) >= MAX_NOMOR
kosong = len(st.session_state.antrean) == 0

b1, b2, b3 = st.columns([1.2, 1.2, 1])
b1.button("Ambil nomor antrean", type="primary", on_click=ambil_nomor, disabled=penuh)
b2.button("Panggil nomor berikutnya", on_click=panggil_berikutnya, disabled=kosong)
b3.button("Mulai ulang simulasi", on_click=mulai_ulang)

if penuh:
    st.warning("Antrean penuh: 50 orang menunggu. Panggil nomor berikutnya sebelum mengambil nomor baru.")

kiri, kanan = st.columns([1, 1.3], gap="large")
with kiri:
    st.header("Menunggu")
    st.markdown(tickets_html(), unsafe_allow_html=True)
with kanan:
    st.header("Riwayat pelayanan")
    st.markdown(riwayat_html(), unsafe_allow_html=True)

with st.expander("Simulasi otomatis"):
    a, b = st.columns(2)
    a.number_input("Pelanggan yang datang", 0, 60, 10, key="n_datang")
    b.number_input("Pelanggan yang dilayani", 0, 60, 5, key="n_layani")
    s1, s2 = st.columns(2)
    s1.button("Jalankan simulasi", on_click=jalankan_simulasi)
    s2.button("Simulasi acak", on_click=simulasi_acak)
