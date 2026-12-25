import json
import os
import tempfile
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

# ============================================================
# KASIR PINTAR - TOKO BUKU TERE LIYE
# Streamlit + JSON (tanpa SQLite)
# ============================================================
NAMA_TOKO = "TOKO BUKU TERE LIYE"
PPN_PERSEN = 11
BATAS_STOK_MENIPIS = 5
DATA_DIR = Path(__file__).resolve().parent / "data"
DATA_FILE = DATA_DIR / "kasir_pintar.json"

PRODUK_AWAL = [
    ("B001", "Hafalan Sholat Delisa", 95000, 32),
    ("B002", "Moga Bunda Disayang Allah", 59000, 28),
    ("B003", "Bidadari-Bidadari Surga", 110000, 42),
    ("B004", "Rembulan Tenggelam di Wajahmu", 82450, 24),
    ("B005", "Daun yang Jatuh Tak Pernah Membenci Angin", 99000, 38),
    ("B006", "Ayahku (Bukan) Pembohong", 99000, 30),
    ("B007", "Sunset Bersama Rosie", 94500, 35),
    ("B008", "Negeri Para Bedebah", 99000, 40),
    ("B009", "Negeri di Ujung Tanduk", 115000, 32),
    ("B010", "Bumi", 109000, 26),
    ("B011", "Rindu", 109000, 38),
    ("B012", "Pulang", 84150, 30),
    ("B013", "Hujan", 105000, 36),
    ("B014", "Tentang Kamu", 114000, 24),
    ("B015", "Janji", 109000, 45),
]


def rupiah(nilai):
    return "Rp" + f"{int(nilai):,}".replace(",", ".")


def data_default():
    return {
        "version": 1,
        "products": [
            {"code": code, "name": name, "price": price, "stock": stock, "sold": 0}
            for code, name, price, stock in PRODUK_AWAL
        ],
        "transactions": [],
    }


def simpan_data(data):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    # Penulisan atomik agar file utama tidak rusak jika proses terhenti.
    fd, temp_name = tempfile.mkstemp(prefix="kasir_", suffix=".tmp", dir=DATA_DIR)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temp_name, DATA_FILE)
    finally:
        if os.path.exists(temp_name):
            os.remove(temp_name)


def muat_data():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    if not DATA_FILE.exists():
        data = data_default()
        simpan_data(data)
        return data
    try:
        with DATA_FILE.open("r", encoding="utf-8") as file:
            data = json.load(file)
        if not isinstance(data, dict) or not isinstance(data.get("products"), list) or not isinstance(data.get("transactions"), list):
            raise ValueError("Struktur JSON tidak sesuai.")
        return data
    except (json.JSONDecodeError, OSError, ValueError) as exc:
        st.error(f"File data tidak dapat dibaca: {exc}")
        st.info("Periksa data/kasir_pintar.json. Buat salinan cadangan sebelum memperbaikinya.")
        st.stop()


def cari_produk(data, kode):
    kode = kode.strip().upper()
    return next((p for p in data["products"] if p["code"].upper() == kode), None)


def hitung_pembayaran(subtotal):
    if subtotal >= 500000:
        persen = 10
    elif subtotal >= 250000:
        persen = 5
    elif subtotal >= 100000:
        persen = 2
    else:
        persen = 0
    diskon = subtotal * persen // 100
    setelah_diskon = subtotal - diskon
    ppn = (setelah_diskon * PPN_PERSEN + 50) // 100
    return persen, diskon, ppn, setelah_diskon + ppn


def rupiah_df(df, kolom):
    for col in kolom:
        if col in df.columns:
            df[col] = df[col].map(rupiah)
    return df


st.set_page_config(page_title="Kasir Pintar | Toko Buku", page_icon="📚", layout="wide")

# ============================================================
# TEMA VISUAL - MODERN COZY BOOKSTORE
# Hanya mengatur tampilan; logika transaksi dan JSON dipertahankan.
# ============================================================
st.markdown("""
<style>
:root {
    --cream: #F7F2E8;
    --paper: #FFFCF6;
    --ink: #34251F;
    --brown: #654536;
    --terracotta: #B96849;
    --sage: #7D8D72;
    --line: #E7DCCB;
}
.stApp { background: linear-gradient(180deg, #F8F3E9 0%, #F5EFE4 100%); color: var(--ink); }
[data-testid="stHeader"] { background: rgba(248, 243, 233, 0.92); }
.block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1440px; }
h1, h2, h3, h4 { color: var(--brown) !important; letter-spacing: -0.025em; }
p, label, [data-testid="stMarkdownContainer"] { color: var(--ink); }

section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #4F382E 0%, #654536 100%);
    border-right: 1px solid #80604E;
}
section[data-testid="stSidebar"] * { color: #FFF8ED !important; }
/* Path JSON dibuat gelap agar terbaca pada kotak terang di sidebar. */
section[data-testid="stSidebar"] [data-testid="stCodeBlock"],
section[data-testid="stSidebar"] [data-testid="stCodeBlock"] pre,
section[data-testid="stSidebar"] [data-testid="stCodeBlock"] code {
    color: #211812 !important;
    background: #FFF8ED !important;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: rgba(255, 248, 237, 0.07);
    border: 1px solid rgba(255, 248, 237, 0.12);
    border-radius: 10px; padding: 0.45rem 0.65rem; margin: 0.2rem 0;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(255, 248, 237, 0.16);
}
[data-testid="stMetric"] {
    background: var(--paper); border: 1px solid var(--line);
    border-left: 4px solid var(--terracotta); border-radius: 14px;
    padding: 1rem 1.1rem; box-shadow: 0 4px 14px rgba(73, 48, 34, 0.05);
}
[data-testid="stMetricLabel"] { color: #806B5D !important; font-weight: 600; }
[data-testid="stMetricValue"] { color: var(--brown) !important; font-weight: 750; }

.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
    border-radius: 10px; border: 1px solid var(--terracotta);
    font-weight: 650; transition: all 0.18s ease;
}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
    background: var(--terracotta); color: #FFFFFF;
}
.stButton > button:hover, .stFormSubmitButton > button:hover,
.stDownloadButton > button:hover { border-color: var(--brown); transform: translateY(-1px); }

.stTextInput input, .stNumberInput input, .stSelectbox [data-baseweb="select"] > div,
.stTextArea textarea { background: var(--paper); border-radius: 9px; border-color: var(--line); }
[data-testid="stTabs"] button[role="tab"] { color: var(--brown); font-weight: 650; }
[data-testid="stTabs"] button[aria-selected="true"] { color: var(--terracotta); }
[data-testid="stDataFrame"], [data-testid="stTable"] {
    border: 1px solid var(--line); border-radius: 12px; overflow: hidden; background: var(--paper);
}
div[data-testid="stExpander"] { background: var(--paper); border: 1px solid var(--line); border-radius: 12px; }
hr { border-color: var(--line); }
[data-testid="stAlert"] { border-radius: 11px; }
.bookstore-kicker {
    color: var(--terracotta); font-size: 0.78rem; font-weight: 800;
    letter-spacing: 0.16em; text-transform: uppercase; margin-bottom: 0.25rem;
}
.bookstore-subtitle { color: #806B5D; font-size: 0.98rem; margin-top: -0.55rem; margin-bottom: 1.2rem; }
</style>
""", unsafe_allow_html=True)

if "data_kasir" not in st.session_state:
    st.session_state.data_kasir = muat_data()
if "keranjang" not in st.session_state:
    st.session_state.keranjang = {}

data = st.session_state.data_kasir

st.markdown('<div class="bookstore-kicker">✦ BOOKS • STORIES • DISCOVERY</div>', unsafe_allow_html=True)
st.title("📚 Kasir Pintar")
st.markdown(
    '<div class="bookstore-subtitle">' + NAMA_TOKO +
    ' &nbsp;·&nbsp; Have a great day! — K2</div>',
    unsafe_allow_html=True
)

with st.sidebar:
    st.header("Navigasi")
    halaman = st.radio(
        "Pilih halaman",
        ["Dashboard", "Manajemen Buku", "Transaksi Penjualan", "Stok Buku", "Laporan Penjualan"],
        label_visibility="collapsed",
    )
    st.divider()
    st.caption("Penyimpanan otomatis")
    st.code("data/kasir_pintar.json", language="text")
    st.caption("Jangan hapus file JSON jika ingin mempertahankan data.")

# --------------------------- DASHBOARD ---------------------------
if halaman == "Dashboard":
    st.subheader("Ringkasan toko")
    total_transaksi = len(data["transactions"])
    pendapatan = sum(t["total"] for t in data["transactions"])
    total_stok = sum(p["stock"] for p in data["products"])
    stok_menipis = sum(p["stock"] <= BATAS_STOK_MENIPIS for p in data["products"])
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Jenis buku", len(data["products"]))
    c2.metric("Total unit stok", total_stok)
    c3.metric("Transaksi", total_transaksi)
    c4.metric("Pendapatan", rupiah(pendapatan))
    if stok_menipis:
        st.warning(f"Ada {stok_menipis} jenis buku dengan stok menipis (≤ {BATAS_STOK_MENIPIS}). Periksa halaman Stok Buku.")
    else:
        st.success("Tidak ada stok menipis.")
    st.markdown("#### Transaksi terbaru")
    if data["transactions"]:
        terbaru = sorted(data["transactions"], key=lambda t: t["created_at"], reverse=True)[:5]
        df = pd.DataFrame([{"Waktu": t["created_at"].replace("T", " "), "ID Transaksi": t["id"], "Item": len(t["items"]), "Total": rupiah(t["total"])} for t in terbaru])
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("Belum ada transaksi. Mulai transaksi pertama melalui menu Transaksi Penjualan.")

# --------------------------- MANAJEMEN BUKU ---------------------------
elif halaman == "Manajemen Buku":
    st.subheader("Manajemen buku")
    tab1, tab2, tab3 = st.tabs(["Daftar & cari", "Tambah buku", "Ubah / hapus"])
    with tab1:
        kata = st.text_input("Cari berdasarkan kode atau nama buku", key="cari_buku")
        daftar = [p for p in data["products"] if kata.lower() in p["code"].lower() or kata.lower() in p["name"].lower()]
        if daftar:
            df = pd.DataFrame([{"Kode": p["code"], "Nama Buku": p["name"], "Harga": rupiah(p["price"]), "Stok": p["stock"], "Terjual": p["sold"]} for p in daftar])
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("Buku tidak ditemukan atau daftar buku masih kosong.")
    with tab2:
        with st.form("form_tambah_buku", clear_on_submit=True):
            kode = st.text_input("Kode buku", max_chars=20).strip().upper()
            nama = st.text_input("Nama buku")
            col1, col2 = st.columns(2)
            harga = col1.number_input("Harga (Rp)", min_value=1, step=1000, value=50000)
            stok = col2.number_input("Stok awal", min_value=0, step=1, value=0)
            tambah = st.form_submit_button("Tambah buku", type="primary")
        if tambah:
            if not kode or not nama.strip():
                st.error("Kode dan nama buku wajib diisi.")
            elif kode == "S":
                st.error("Kode S digunakan sebagai penanda selesai pada konsep transaksi. Pilih kode lain.")
            elif cari_produk(data, kode):
                st.error("Kode buku sudah digunakan.")
            else:
                data["products"].append({"code": kode, "name": nama.strip(), "price": int(harga), "stock": int(stok), "sold": 0})
                simpan_data(data)
                st.success(f"Buku {nama.strip()} berhasil ditambahkan.")
                st.rerun()
    with tab3:
        if not data["products"]:
            st.info("Belum ada buku untuk diubah atau dihapus.")
        else:
            opsi = {f'{p["code"]} — {p["name"]}': p["code"] for p in data["products"]}
            pilihan = st.selectbox("Pilih buku", list(opsi.keys()))
            produk = cari_produk(data, opsi[pilihan])
            with st.form("form_ubah_buku"):
                nama_baru = st.text_input("Nama buku", value=produk["name"])
                col1, col2 = st.columns(2)
                harga_baru = col1.number_input("Harga (Rp)", min_value=1, value=int(produk["price"]), step=1000)
                stok_baru = col2.number_input("Stok", min_value=0, value=int(produk["stock"]), step=1)
                ubah = st.form_submit_button("Simpan perubahan", type="primary")
            if ubah:
                if not nama_baru.strip():
                    st.error("Nama buku tidak boleh kosong.")
                else:
                    produk.update({"name": nama_baru.strip(), "price": int(harga_baru), "stock": int(stok_baru)})
                    simpan_data(data)
                    st.success("Data buku berhasil diperbarui.")
                    st.rerun()
            st.divider()
            if produk["sold"] > 0:
                st.caption(f"Buku ini sudah pernah terjual sebanyak {produk['sold']} unit sehingga tidak dapat dihapus.")
            else:
                konfirmasi = st.checkbox(f"Saya yakin ingin menghapus {produk['name']}", key=f"konfirm_hapus_{produk['code']}")
                if st.button("Hapus buku", disabled=not konfirmasi, type="secondary"):
                    data["products"] = [p for p in data["products"] if p["code"] != produk["code"]]
                    st.session_state.keranjang.pop(produk["code"], None)
                    simpan_data(data)
                    st.success("Buku berhasil dihapus.")
                    st.rerun()

# --------------------------- TRANSAKSI ---------------------------
elif halaman == "Transaksi Penjualan":
    st.subheader("Transaksi penjualan")
    tersedia = [p for p in data["products"] if p["stock"] > 0]
    if not tersedia:
        st.warning("Belum ada buku dengan stok tersedia.")
    else:
        with st.form("form_tambah_keranjang", clear_on_submit=True):
            pilihan_produk = st.selectbox("Pilih buku", tersedia, format_func=lambda p: f'{p["code"]} — {p["name"]} ({rupiah(p["price"])}, stok {p["stock"]})')
            jumlah = st.number_input("Jumlah", min_value=1, max_value=max(1, pilihan_produk["stock"]), value=1, step=1)
            masuk = st.form_submit_button("Tambahkan ke keranjang", type="primary")
        if masuk:
            kode = pilihan_produk["code"]
            sudah = st.session_state.keranjang.get(kode, 0)
            if sudah + int(jumlah) > pilihan_produk["stock"]:
                st.error(f"Stok tidak cukup. Tersedia {pilihan_produk['stock'] - sudah} unit untuk ditambahkan.")
            else:
                st.session_state.keranjang[kode] = sudah + int(jumlah)
                st.success("Buku ditambahkan ke keranjang.")
                st.rerun()

    # Bersihkan item yang mungkin sudah tidak ada karena dihapus dari katalog.
    st.session_state.keranjang = {k: q for k, q in st.session_state.keranjang.items() if cari_produk(data, k)}
    st.markdown("#### Keranjang belanja")
    items = []
    subtotal = 0
    for kode, jumlah in st.session_state.keranjang.items():
        p = cari_produk(data, kode)
        nilai = p["price"] * jumlah
        subtotal += nilai
        items.append({"code": kode, "name": p["name"], "price": p["price"], "quantity": jumlah, "line_total": nilai})
    if items:
        st.dataframe(pd.DataFrame([{"Kode": x["code"], "Buku": x["name"], "Harga": rupiah(x["price"]), "Jumlah": x["quantity"], "Total": rupiah(x["line_total"])} for x in items]), use_container_width=True, hide_index=True)
        if st.button("Kosongkan keranjang"):
            st.session_state.keranjang = {}
            st.rerun()
        persen, diskon, ppn, total = hitung_pembayaran(subtotal)
        a, b, c, d = st.columns(4)
        a.metric("Subtotal", rupiah(subtotal))
        b.metric(f"Diskon ({persen}%)", rupiah(diskon))
        c.metric(f"PPN ({PPN_PERSEN}%)", rupiah(ppn))
        d.metric("Total bayar", rupiah(total))
        st.markdown("#### Pembayaran")
        with st.form("form_pembayaran"):
            bayar = st.number_input("Uang dibayarkan (Rp)", min_value=0, step=1000, value=0)
            proses = st.form_submit_button("Bayar dan simpan transaksi", type="primary")
        if proses:
            if bayar == 0:
                st.warning("Pembayaran dibatalkan. Stok tidak berubah.")
            elif bayar < total:
                st.error(f"Uang pembayaran kurang {rupiah(total - int(bayar))}. Silakan masukkan nominal yang mencukupi.")
            else:
                # Validasi ulang stok sebelum komit transaksi.
                masalah = [x["name"] for x in items if cari_produk(data, x["code"])["stock"] < x["quantity"]]
                if masalah:
                    st.error("Stok berubah dan tidak lagi mencukupi: " + ", ".join(masalah))
                else:
                    for x in items:
                        p = cari_produk(data, x["code"])
                        p["stock"] -= x["quantity"]
                        p["sold"] += x["quantity"]
                    nomor = f"TRX-{datetime.now().strftime('%Y%m%d-%H%M%S-%f')}"
                    transaksi = {
                        "id": nomor,
                        "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
                        "items": items,
                        "subtotal": int(subtotal),
                        "discount_percent": int(persen),
                        "discount": int(diskon),
                        "vat_percent": PPN_PERSEN,
                        "vat": int(ppn),
                        "total": int(total),
                        "paid": int(bayar),
                        "change": int(bayar - total),
                    }
                    data["transactions"].append(transaksi)
                    simpan_data(data)
                    st.session_state.keranjang = {}
                    st.session_state.transaksi_terakhir = transaksi
                    st.success("Transaksi berhasil disimpan!")
                    st.rerun()
    else:
        st.info("Keranjang masih kosong. Pilih buku di atas untuk memulai transaksi.")
    if st.session_state.get("transaksi_terakhir"):
        trx = st.session_state.transaksi_terakhir
        with st.expander("Lihat bukti transaksi terakhir", expanded=True):
            st.markdown(f"**{NAMA_TOKO}**  \nID: {trx['id']}  \nWaktu: {trx['created_at'].replace('T', ' ')}")
            st.dataframe(pd.DataFrame([{"Buku": x["name"], "Jumlah": x["quantity"], "Total": rupiah(x["line_total"])} for x in trx["items"]]), use_container_width=True, hide_index=True)
            st.write("Subtotal:", rupiah(trx["subtotal"]))
            st.write(f"Diskon ({trx['discount_percent']}%):", rupiah(trx["discount"]))
            st.write(f"PPN ({trx['vat_percent']}%):", rupiah(trx["vat"]))
            st.write("**Total:**", rupiah(trx["total"]))
            st.write("Dibayar:", rupiah(trx["paid"]))
            st.write("**Kembalian:**", rupiah(trx["change"]))

# --------------------------- STOK ---------------------------
elif halaman == "Stok Buku":
    st.subheader("Persediaan buku")
    total_stok = sum(p["stock"] for p in data["products"])
    menipis = [p for p in data["products"] if p["stock"] <= BATAS_STOK_MENIPIS]
    habis = [p for p in data["products"] if p["stock"] == 0]
    c1, c2, c3 = st.columns(3)
    c1.metric("Total unit tersedia", total_stok)
    c2.metric("Stok menipis", len(menipis))
    c3.metric("Stok habis", len(habis))
    st.markdown("#### Semua stok")
    if data["products"]:
        st.dataframe(pd.DataFrame([{"Kode": p["code"], "Nama Buku": p["name"], "Stok": p["stock"], "Status": "Habis" if p["stock"] == 0 else ("Menipis" if p["stock"] <= BATAS_STOK_MENIPIS else "Aman")} for p in data["products"]]), use_container_width=True, hide_index=True)
    st.markdown(f"#### Perlu perhatian (stok ≤ {BATAS_STOK_MENIPIS})")
    if menipis:
        st.warning("Beberapa buku perlu diperiksa persediaannya.")
        st.dataframe(pd.DataFrame([{"Kode": p["code"], "Nama Buku": p["name"], "Sisa Stok": p["stock"]} for p in menipis]), use_container_width=True, hide_index=True)
    else:
        st.success("Tidak ada buku dengan stok menipis.")

# --------------------------- LAPORAN ---------------------------
elif halaman == "Laporan Penjualan":
    st.subheader("Laporan penjualan")
    transaksi = data["transactions"]
    if transaksi:
        total_diskon = sum(t["discount"] for t in transaksi)
        total_ppn = sum(t["vat"] for t in transaksi)
        total_pendapatan = sum(t["total"] for t in transaksi)
        total_unit = sum(x["quantity"] for t in transaksi for x in t["items"])
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Jumlah transaksi", len(transaksi))
        c2.metric("Total diskon", rupiah(total_diskon))
        c3.metric("Total PPN", rupiah(total_ppn))
        c4.metric("Total pemasukan", rupiah(total_pendapatan))
        st.metric("Total unit buku terjual", total_unit)
        st.markdown("#### Produk terjual")
        rekap = {}
        for t in transaksi:
            for item in t["items"]:
                rekap[item["code"]] = rekap.get(item["code"], {"Nama Buku": item["name"], "Unit Terjual": 0, "Omzet": 0})
                rekap[item["code"]]["Unit Terjual"] += item["quantity"]
                rekap[item["code"]]["Omzet"] += item["line_total"]
        df_rekap = pd.DataFrame([{"Kode": kode, **v} for kode, v in rekap.items()]).sort_values("Unit Terjual", ascending=False)
        df_tampil = df_rekap.copy()
        df_tampil["Omzet"] = df_tampil["Omzet"].map(rupiah)
        st.dataframe(df_tampil, use_container_width=True, hide_index=True)
        tertinggi = df_rekap["Unit Terjual"].max()
        terlaris = df_rekap[df_rekap["Unit Terjual"] == tertinggi]
        st.markdown("#### Produk terlaris")
        st.write(f"{int(tertinggi)} unit terjual")
        st.write(", ".join(terlaris["Nama Buku"].tolist()))
        st.markdown("#### Riwayat transaksi")
        df_trx = pd.DataFrame([{"Waktu": t["created_at"].replace("T", " "), "ID Transaksi": t["id"], "Subtotal": t["subtotal"], "Diskon": t["discount"], "PPN": t["vat"], "Total": t["total"], "Dibayar": t["paid"], "Kembalian": t["change"]} for t in sorted(transaksi, key=lambda x: x["created_at"], reverse=True)])
        for col in ["Subtotal", "Diskon", "PPN", "Total", "Dibayar", "Kembalian"]:
            df_trx[col] = df_trx[col].map(rupiah)
        st.dataframe(df_trx, use_container_width=True, hide_index=True)
        csv = pd.DataFrame([{"waktu": t["created_at"], "id_transaksi": t["id"], "subtotal": t["subtotal"], "diskon": t["discount"], "ppn": t["vat"], "total": t["total"], "dibayar": t["paid"], "kembalian": t["change"]} for t in transaksi]).to_csv(index=False).encode("utf-8-sig")
        st.download_button("Unduh riwayat transaksi (CSV)", data=csv, file_name="riwayat_penjualan.csv", mime="text/csv")
    else:
        st.info("Belum ada transaksi penjualan. Ringkasan penjualan akan muncul setelah transaksi berhasil.")
    st.markdown(f"#### Stok menipis (≤ {BATAS_STOK_MENIPIS})")
    menipis = [p for p in data["products"] if p["stock"] <= BATAS_STOK_MENIPIS]
    if menipis:
        st.dataframe(pd.DataFrame([{"Kode": p["code"], "Nama Buku": p["name"], "Sisa Stok": p["stock"]} for p in menipis]), use_container_width=True, hide_index=True)
    else:
        st.write("Tidak ada buku dengan stok menipis.")

st.divider()
st.caption("Kasir Pintar · Data disimpan otomatis ke file JSON lokal pada folder data.")
