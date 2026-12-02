"""
Simulasi Antrean Loket Pelayanan Sederhana (FIFO)
- Nomor antrean 1 s.d. 50, setelah 50 kembali ke 1
- FIFO: yang pertama datang, pertama dilayani
Jalankan lokal: streamlit run app.py
"""
import random
from collections import deque
from datetime import datetime

import pandas as pd
import streamlit as st

MAX_NOMOR = 50

st.set_page_config(page_title="Simulasi Antrean FIFO", page_icon="🎫", layout="wide")


# ---------- State ----------
def init_state():
    if "antrean" not in st.session_state:
        st.session_state.antrean = deque()      # nomor yang sedang menunggu
        st.session_state.waktu_datang = {}       # nomor -> waktu datang
        st.session_state.nomor_berikut = 1       # nomor yang akan diberikan
        st.session_state.sedang_dilayani = None
        st.session_state.riwayat = []            # daftar layanan selesai
        st.session_state.total_datang = 0
        st.session_state.pesan = ""


def reset():
    for k in ["antrean", "waktu_datang", "nomor_berikut", "sedang_dilayani",
              "riwayat", "total_datang", "pesan"]:
        st.session_state.pop(k, None)
    init_state()


# ---------- Logika ----------
def ambil_nomor():
    """Pelanggan baru mengambil nomor. Setelah 50 kembali ke 1."""
    if len(st.session_state.antrean) >= MAX_NOMOR:
        st.session_state.pesan = "⚠️ Antrean penuh (50 orang menunggu). Layani dulu sebelum mengambil nomor baru."
        return False
    nomor = st.session_state.nomor_berikut
    st.session_state.antrean.append(nomor)          # masuk di belakang (FIFO)
    st.session_state.waktu_datang[nomor] = datetime.now()
    st.session_state.total_datang += 1
    st.session_state.nomor_berikut = 1 if nomor == MAX_NOMOR else nomor + 1
    return True


def panggil_berikutnya():
    """Loket memanggil pelanggan terdepan (FIFO)."""
    if not st.session_state.antrean:
        st.session_state.pesan = "ℹ️ Tidak ada antrean yang menunggu."
        return
    nomor = st.session_state.antrean.popleft()      # keluar dari depan (FIFO)
    datang = st.session_state.waktu_datang.pop(nomor)
    dipanggil = datetime.now()
    st.session_state.sedang_dilayani = nomor
    st.session_state.riwayat.append({
        "No. Antrean": nomor,
        "Waktu Datang": datang.strftime("%H:%M:%S"),
        "Waktu Dipanggil": dipanggil.strftime("%H:%M:%S"),
        "Lama Tunggu (detik)": int((dipanggil - datang).total_seconds()),
    })


def simulasi_otomatis(jumlah_datang, jumlah_layani):
    for _ in range(jumlah_datang):
        if not ambil_nomor():
            break
    for _ in range(jumlah_layani):
        panggil_berikutnya()


# ---------- UI ----------
init_state()

st.title("🎫 Simulasi Antrean Loket Pelayanan (FIFO)")
st.caption("First In First Out — nomor 1 sampai 50, setelah 50 kembali ke nomor 1.")

# Panel aksi
c1, c2, c3 = st.columns(3)
if c1.button("➕ Ambil Nomor Antrean", use_container_width=True, type="primary"):
    st.session_state.pesan = ""
    if ambil_nomor():
        st.session_state.pesan = f"✅ Nomor antrean diambil. Nomor berikutnya: {st.session_state.nomor_berikut}"
if c2.button("📣 Panggil Berikutnya", use_container_width=True):
    st.session_state.pesan = ""
    panggil_berikutnya()
if c3.button("🔄 Reset", use_container_width=True):
    reset()
    st.rerun()

if st.session_state.pesan:
    st.info(st.session_state.pesan)

# Papan status
m1, m2, m3, m4 = st.columns(4)
m1.metric("Sedang Dilayani", st.session_state.sedang_dilayani or "-")
m2.metric("Menunggu", len(st.session_state.antrean))
m3.metric("Sudah Dilayani", len(st.session_state.riwayat))
m4.metric("Nomor Berikutnya", st.session_state.nomor_berikut)

left, right = st.columns(2)

with left:
    st.subheader("📋 Daftar Antrean (depan → belakang)")
    if st.session_state.antrean:
        df_antre = pd.DataFrame({
            "Posisi": range(1, len(st.session_state.antrean) + 1),
            "No. Antrean": list(st.session_state.antrean),
            "Datang": [st.session_state.waktu_datang[n].strftime("%H:%M:%S")
                       for n in st.session_state.antrean],
        })
        st.dataframe(df_antre, hide_index=True, use_container_width=True)
    else:
        st.write("Antrean kosong.")

with right:
    st.subheader("✅ Riwayat Pelayanan")
    if st.session_state.riwayat:
        df_riwayat = pd.DataFrame(st.session_state.riwayat[::-1])
        st.dataframe(df_riwayat, hide_index=True, use_container_width=True)
        rata = df_riwayat["Lama Tunggu (detik)"].mean()
        st.write(f"Rata-rata lama tunggu: **{rata:.1f} detik**")
    else:
        st.write("Belum ada pelanggan yang dilayani.")

# Simulasi otomatis
with st.expander("⚙️ Simulasi Otomatis"):
    a, b = st.columns(2)
    n_datang = a.number_input("Jumlah pelanggan datang", 0, 60, 10)
    n_layani = b.number_input("Jumlah dilayani", 0, 60, 5)
    s1, s2 = st.columns(2)
    if s1.button("▶️ Jalankan Simulasi"):
        simulasi_otomatis(int(n_datang), int(n_layani))
        st.rerun()
    if s2.button("🎲 Acak"):
        simulasi_otomatis(random.randint(3, 15), random.randint(1, 8))
        st.rerun()
