"""
Simulasi Antrean Loket Pengambilan Obat (FIFO).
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

st.set_page_config(page_title="Loket Pengambilan Obat", layout="wide")

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Atkinson+Hyperlegible:wght@400;700&display=swap');
:root{--ink:#0B2545;--blue:#1565C0;--blue-dark:#0D47A1;--tint:#E8F1FC;--page:#F4F8FD;--white:#FFFFFF;--muted:#4A5F78;--line:#C5D6EA;}
.stApp, .stApp p, .stApp label, .stApp button, .stApp li, .stApp h1, .stApp h2, .stApp h3, .stApp input{
  font-family:'Atkinson Hyperlegible','Segoe UI',system-ui,sans-serif;}
.block-container{max-width:72rem;padding-top:2.5rem;}
.stApp h1{font-size:2.1rem;font-weight:700;color:var(--ink);}
.stApp h2{font-size:1.3rem;font-weight:700;color:var(--ink);}

/* Panel utama: nomor yang sedang dipanggil */
.hero{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1fr);background:var(--blue);color:var(--white);border-radius:12px;overflow:hidden;margin:.5rem 0 1.25rem;}
.hero-main{position:relative;overflow:hidden;padding:1.5rem 2rem;border-right:2px dashed rgba(255,255,255,.75);}
.hero-main>*{position:relative;z-index:1;}
.hero-pill{position:absolute !important;z-index:0 !important;right:-2.5rem;bottom:-1rem;width:13rem;transform:rotate(-24deg);color:var(--white);opacity:.14;pointer-events:none;}
.hero-label{font-size:1.05rem;font-weight:700;margin:0;}
.hero-number{font-size:clamp(4.5rem,16vw,8.5rem);line-height:1;font-weight:700;margin:.25rem 0 0;font-variant-numeric:tabular-nums;animation:pop .35s ease-out;}
.hero-note{margin:.5rem 0 0;font-size:1.05rem;}
.stats{margin:0;padding:1.25rem 1.5rem;display:flex;flex-direction:column;justify-content:center;background:var(--tint);color:var(--ink);}
.stats div{display:flex;justify-content:space-between;align-items:baseline;gap:1rem;padding:.45rem 0;border-bottom:1px solid var(--line);}
.stats div:last-child{border-bottom:0;}
.stats dt{font-size:1rem;}
.stats dd{margin:0;font-size:1.4rem;font-weight:700;font-variant-numeric:tabular-nums;text-align:right;color:var(--blue-dark);}

/* Daftar tunggu: karcis berbentuk kapsul obat */
.hint{margin:0 0 .75rem;color:var(--ink);}
.tickets{display:flex;flex-wrap:wrap;gap:.5rem;list-style:none;padding:0;margin:0;}
.ticket{min-width:3.5rem;text-align:center;padding:.4rem 1rem;border:2px solid var(--blue);border-radius:999px;background:var(--white);color:var(--blue-dark);font-weight:700;font-variant-numeric:tabular-nums;}
.ticket.next{background:var(--blue);color:var(--white);}
.empty{border:2px dashed var(--blue);border-radius:12px;padding:1rem;color:var(--ink);background:var(--white);}

/* Riwayat */
.log-wrap{max-height:22rem;overflow:auto;border:1px solid var(--line);border-radius:12px;background:var(--white);}
.log{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;color:var(--ink);}
.log th,.log td{padding:.6rem .8rem;text-align:left;border-bottom:1px solid var(--line);}
.log th{font-weight:700;background:var(--tint);position:sticky;top:0;}
.log td.n{font-weight:700;color:var(--blue-dark);}
.log tbody tr{transition:background-color .15s ease;}
.log tbody tr:hover{background:var(--tint);}

/* Tombol: bereaksi saat disorot, ditekan, dan difokus */
.stButton>button{width:100%;min-height:3rem;font-weight:700;font-size:1rem;border-radius:8px;border:2px solid var(--blue);cursor:pointer;
  transition:transform .15s ease,box-shadow .15s ease,background-color .15s ease,color .15s ease;}
.stButton>button[kind="primary"],.stButton>[data-testid="stBaseButton-primary"]{background:var(--blue);color:var(--white);}
.stButton>button[kind="secondary"],.stButton>[data-testid="stBaseButton-secondary"]{background:var(--white);color:var(--blue-dark);}
.stButton>button[kind="tertiary"],.stButton>[data-testid="stBaseButton-tertiary"]{background:transparent;color:var(--muted);border-color:var(--line);}
.stButton>button:hover:not(:disabled){transform:translateY(-3px);box-shadow:0 8px 16px rgba(21,101,192,.25);}
.stButton>button[kind="primary"]:hover:not(:disabled),.stButton>[data-testid="stBaseButton-primary"]:hover:not(:disabled){background:var(--blue-dark);border-color:var(--blue-dark);color:var(--white);}
.stButton>button[kind="secondary"]:hover:not(:disabled),.stButton>[data-testid="stBaseButton-secondary"]:hover:not(:disabled){background:var(--tint);color:var(--blue-dark);}
.stButton>button[kind="tertiary"]:hover:not(:disabled),.stButton>[data-testid="stBaseButton-tertiary"]:hover:not(:disabled){background:var(--tint);color:var(--ink);border-color:var(--blue);}
.stButton>button:active:not(:disabled){transform:translateY(0) scale(.97);box-shadow:none;}
.stButton>button:focus-visible{outline:3px solid var(--ink);outline-offset:3px;}
.stButton>button:disabled{opacity:.55;cursor:not-allowed;}
.stButton>button [data-testid="stIconMaterial"]{display:inline-block;transition:transform .2s ease;}
.stButton>button:hover:not(:disabled) [data-testid="stIconMaterial"]{transform:scale(1.2) rotate(-8deg);}

@keyframes pop{0%{transform:scale(.85);opacity:.4;}100%{transform:scale(1);opacity:1;}}
@media (max-width:640px){
  .hero{grid-template-columns:1fr;}
  .hero-main{border-right:0;border-bottom:2px dashed rgba(255,255,255,.75);padding:1.25rem;}
}
@media (prefers-reduced-motion:reduce){
  *{transition:none !important;animation:none !important;}
  .stButton>button:hover:not(:disabled){transform:none;}
}
</style>
"""

PIL_SVG = (
    '<svg class="hero-pill" viewBox="0 0 120 48" aria-hidden="true" focusable="false">'
    '<rect x="2" y="2" width="116" height="44" rx="22" fill="none" stroke="currentColor" stroke-width="3"/>'
    '<line x1="60" y1="2" x2="60" y2="46" stroke="currentColor" stroke-width="3"/></svg>'
)


# ---------- State ----------
def init_state():
    if "antrean" not in st.session_state:
        st.session_state.antrean = deque()   # nomor yang sedang menunggu
        st.session_state.waktu_datang = {}    # nomor -> waktu datang
        st.session_state.nomor_berikut = 1    # nomor yang akan diberikan
        st.session_state.sedang_dilayani = None
        st.session_state.panggil_ulang = 0    # berapa kali nomor sekarang dipanggil ulang
        st.session_state.riwayat = []         # daftar layanan selesai


def mulai_ulang():
    for k in ["antrean", "waktu_datang", "nomor_berikut", "sedang_dilayani",
              "panggil_ulang", "riwayat"]:
        st.session_state.pop(k, None)
    init_state()


# ---------- Logika antrean ----------
def ambil_nomor():
    """Pasien baru mengambil nomor. Setelah 50 kembali ke 1. Mengembalikan nomor, atau None jika penuh."""
    s = st.session_state
    if len(s.antrean) >= MAX_NOMOR:
        return None
    nomor = s.nomor_berikut
    s.antrean.append(nomor)                   # masuk di belakang (FIFO)
    s.waktu_datang[nomor] = datetime.now(WIB)
    s.nomor_berikut = 1 if nomor == MAX_NOMOR else nomor + 1
    return nomor


def panggil_berikutnya():
    """Loket memanggil pasien terdepan (FIFO). Mengembalikan nomor, atau None jika kosong."""
    s = st.session_state
    if not s.antrean:
        return None
    nomor = s.antrean.popleft()               # keluar dari depan (FIFO)
    datang = s.waktu_datang.pop(nomor)
    dipanggil = datetime.now(WIB)
    s.sedang_dilayani = nomor
    s.panggil_ulang = 0
    s.riwayat.append({
        "nomor": nomor,
        "datang": datang.strftime("%H:%M:%S"),
        "dipanggil": dipanggil.strftime("%H:%M:%S"),
        "tunggu": int((dipanggil - datang).total_seconds()),
    })
    return nomor


def panggil_ulang():
    """Memanggil ulang nomor yang sedang dilayani. Mengembalikan nomor, atau None jika belum ada."""
    s = st.session_state
    if s.sedang_dilayani is None:
        return None
    s.panggil_ulang += 1
    return s.sedang_dilayani


def simulasi(jumlah_datang, jumlah_layani):
    for _ in range(jumlah_datang):
        if ambil_nomor() is None:
            break
    for _ in range(jumlah_layani):
        if panggil_berikutnya() is None:
            break


# ---------- Aksi tombol (dengan umpan balik) ----------
def klik_ambil():
    nomor = ambil_nomor()
    if nomor is not None:
        st.toast(f"Nomor antrean Anda: {nomor}")


def klik_panggil():
    nomor = panggil_berikutnya()
    if nomor is not None:
        st.toast(f"Memanggil nomor {nomor}")


def klik_ulang():
    nomor = panggil_ulang()
    if nomor is not None:
        st.toast(f"Memanggil ulang nomor {nomor}")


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
    if nomor is None:
        ket = "Belum ada nomor yang dipanggil."
    else:
        ket = "Silakan menuju loket pengambilan obat."
        if s.panggil_ulang:
            ket += f" Dipanggil ulang {s.panggil_ulang} kali."
    return (
        '<section class="hero" aria-label="Status loket">'
        f'<div class="hero-main">{PIL_SVG}'
        '<p class="hero-label">Sedang dipanggil</p>'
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
        return '<div class="empty">Belum ada pasien yang dilayani.</div>'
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

st.title("Loket Pengambilan Obat")
st.caption("Antrean FIFO: yang datang lebih dulu dilayani lebih dulu. Nomor 1 sampai 50, setelah 50 kembali ke 1.")

st.markdown(hero_html(), unsafe_allow_html=True)

penuh = len(st.session_state.antrean) >= MAX_NOMOR
kosong = len(st.session_state.antrean) == 0
belum_ada = st.session_state.sedang_dilayani is None

b1, b2, b3, b4 = st.columns([1.2, 1.3, 1, 1])
b1.button("Ambil nomor antrean", type="primary", icon=":material/confirmation_number:",
          on_click=klik_ambil, disabled=penuh)
b2.button("Panggil nomor berikutnya", icon=":material/campaign:",
          on_click=klik_panggil, disabled=kosong)
b3.button("Panggil ulang", icon=":material/volume_up:",
          on_click=klik_ulang, disabled=belum_ada)
b4.button("Mulai ulang", type="tertiary", icon=":material/restart_alt:", on_click=mulai_ulang)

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
    a.number_input("Pasien yang datang", 0, 60, 10, key="n_datang")
    b.number_input("Pasien yang dilayani", 0, 60, 5, key="n_layani")
    s1, s2 = st.columns(2)
    s1.button("Jalankan simulasi", on_click=jalankan_simulasi)
    s2.button("Simulasi acak", on_click=simulasi_acak)
