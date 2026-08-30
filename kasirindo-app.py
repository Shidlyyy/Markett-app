import datetime
import io
import qrcode
import streamlit as st

# 1. Konfigurasi Halaman & Data
st.set_page_config(
    page_title="Market King POS", page_icon="🛒", layout="wide"
)

BARANG = {
    "1": ("Mie Instan Goreng", 3500, "Makanan Instan & Olahan"),
    "2": ("Mie Instan Kuah", 3300, "Makanan Instan & Olahan"),
    "3": ("Bubur Instan Cup", 6000, "Makanan Instan & Olahan"),
    "4": ("Sosis Sapi Ready to Eat", 8000, "Makanan Instan & Olahan"),
    "5": ("Roti Tawar Kupas", 14000, "Makanan Instan & Olahan"),
    "6": ("Roti Cokelat", 6000, "Makanan Instan & Olahan"),
    "7": ("Air Mineral 600ml", 3500, "Minuman"),
    "8": ("Air Mineral 1500ml", 6500, "Minuman"),
    "9": ("Susu UHT 250ml", 7000, "Minuman"),
    "10": ("Susu UHT 1L", 20000, "Minuman"),
    "11": ("Kopi Kemasan Botol", 9500, "Minuman"),
    "12": ("Teh Kemasan Botol", 4500, "Minuman"),
    "13": ("Isotonik Botol", 7500, "Minuman"),
    "14": ("Keripik Kentang", 11500, "Makanan Ringan"),
    "15": ("Keripik Singkong", 9500, "Makanan Ringan"),
    "16": ("Biskuit Kaleng", 32000, "Makanan Ringan"),
    "17": ("Cokelat Batangan", 15000, "Makanan Ringan"),
    "18": ("Kacang Atom 100g", 8500, "Makanan Ringan"),
    "19": ("Beras Pulen 5kg", 72000, "Sembako & Bahan Dapur"),
    "20": ("Minyak Goreng 2L", 36000, "Sembako & Bahan Dapur"),
    "21": ("Gula Pasir 1kg", 17500, "Sembako & Bahan Dapur"),
    "22": ("Telur Ayam (10 butir)", 22000, "Sembako & Bahan Dapur"),
    "23": ("Kecap Manis 520ml", 21000, "Sembako & Bahan Dapur"),
    "24": ("Sabun Mandi Cair 450ml", 26000, "Perawatan Diri"),
    "25": ("Sampo Botol 160ml", 24500, "Perawatan Diri"),
    "26": ("Pasta Gigi 190g", 14000, "Perawatan Diri"),
    "27": ("Sikat Gigi (1 pcs)", 7500, "Perawatan Diri"),
    "28": ("Sabun Cuci Muka 100g", 31000, "Perawatan Diri"),
    "29": ("Deterjen Bubuk 800g", 21500, "Kebutuhan Rumah Tangga"),
    "30": ("Pembersih Lantai 780ml", 13500, "Kebutuhan Rumah Tangga"),
    "31": ("Pencuci Piring 780ml", 15000, "Kebutuhan Rumah Tangga"),
    "32": ("Tisu Wajah 250 sheets", 16500, "Kebutuhan Rumah Tangga"),
}

REKENING_BANK = {
    "BCA": {"no": "138-092-8841", "color": "#005CA9", "bg": "#1e293b"},
    "Mandiri": {"no": "134-00-1982341-2", "color": "#fbbf24", "bg": "#1e293b"},
    "BRI": {"no": "0182-01-002938-53-4", "color": "#3b82f6", "bg": "#1e293b"},
    "BNI": {"no": "098-765-4321", "color": "#f97316", "bg": "#1e293b"},
    "Atas Nama": "MARKET KING",
}


def buat_qr_code(data_text):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=2,
    )
    qr.add_data(data_text)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


if "keranjang" not in st.session_state:
    st.session_state.keranjang = []

# --- HEADER APLIKASI & INDIKATOR WAKTU REAL-TIME ---
st.title("🛒 Sistem Kasir Market King")

# Definisi Jam Real-Time WIB
WIB = datetime.timezone(datetime.timedelta(hours=7))
waktu_sekarang_display = datetime.datetime.now(WIB).strftime(
    "%d %B %Y | %H:%M:%S WIB"
)

st.caption(
    f"📍 Lokasi: Kejaksan, Kota Cirebon | 🕒 **Waktu Sistem:** {waktu_sekarang_display}"
)

# Panel Kasir di Bagian Awal
st.markdown("---")
col_kasir1, col_kasir2 = st.columns([2.5, 1])

with col_kasir1:
    nama_kasir = st.text_input(
        "👤 Nama Kasir / Karyawan Tugas:",
        value="Kasir 1",
        placeholder="Masukkan nama kasir...",
        help="Nama kasir akan dicetak di struk belanja",
    )

with col_kasir2:
    st.write("")
    st.write("")
    if st.button("🔄 Transaksi Baru / Reset", use_container_width=True):
        st.session_state.keranjang = []
        st.rerun()

st.markdown("---")

col_kiri, col_kanan = st.columns([1.1, 1])

# --- KOLOM KIRI: INPUT BARANG ---
with col_kiri:
    st.subheader("📦 Pilih Barang")

    opsi_barang = {f"[{k}] {v[0]} - Rp{v[1]:,}": k for k, v in BARANG.items()}
    pilihan_label = st.selectbox(
        "Cari atau pilih produk:", list(opsi_barang.keys())
    )
    kode_terpilih = opsi_barang[pilihan_label]
    nama_item, harga_item, _ = BARANG[kode_terpilih]

    jumlah = st.number_input(
        f"Jumlah '{nama_item}'", min_value=1, value=1, step=1
    )

    if st.button("➕ Tambah ke Keranjang", use_container_width=True):
        subtotal = harga_item * jumlah
        st.session_state.keranjang.append(
            {
                "kode": kode_terpilih,
                "nama": nama_item,
                "harga": harga_item,
                "jumlah": jumlah,
                "subtotal": subtotal,
            }
        )
        st.toast(f"Berhasil menambahkan {nama_item}!", icon="✅")

    with st.expander("🔍 Lihat Katalog Lengkap Barang"):
        st.table(
            [
                {
                    "Kode": k,
                    "Nama Barang": v[0],
                    "Kategori": v[2],
                    "Harga": f"Rp{v[1]:,}",
                }
                for k, v in BARANG.items()
            ]
        )

# --- KOLOM KANAN: KERANJANG & PEMBAYARAN ---
with col_kanan:
    st.subheader("🛒 Keranjang Belanja")

    if not st.session_state.keranjang:
        st.info("Keranjang masih kosong. Silakan pilih barang di sebelah kiri.")
    else:
        st.dataframe(
            st.session_state.keranjang,
            column_config={
                "kode": "Kode",
                "nama": "Nama Barang",
                "harga": st.column_config.NumberColumn(
                    "Harga", format="Rp %d"
                ),
                "jumlah": "Qty",
                "subtotal": st.column_config.NumberColumn(
                    "Subtotal", format="Rp %d"
                ),
            },
            hide_index=True,
            use_container_width=True,
        )

        subtotal_kotor = sum(
            item["subtotal"] for item in st.session_state.keranjang
        )

        persen_diskon = 0
        if subtotal_kotor >= 500000:
            persen_diskon = 15
        elif subtotal_kotor >= 200000:
            persen_diskon = 10
        elif subtotal_kotor >= 100000:
            persen_diskon = 5

        nominal_diskon = int(subtotal_kotor * (persen_diskon / 100))
        total_akhir = subtotal_kotor - nominal_diskon

        st.markdown("---")
        st.write(f"**Subtotal:** Rp{subtotal_kotor:,}")
        if persen_diskon > 0:
            st.write(
                f"**Diskon ({persen_diskon}%):** :green[-Rp{nominal_diskon:,}]"
            )
        st.markdown(f"### **Total Akhir: Rp{total_akhir:,}**")

        st.markdown("---")
        st.subheader("💳 Metode Pembayaran")

        opsi_bayar = st.radio(
            "Pilih Opsi Pembayaran:",
            ["Tunai", "QRIS", "Transfer Bank / Kartu"],
            horizontal=True,
        )

        metode_pembayaran = opsi_bayar
        bayar = 0
        kembalian = 0
        siap_bayar = False

        if opsi_bayar == "Tunai":
            bayar = st.number_input(
                "Uang Bayar (Rp):",
                min_value=0,
                value=int(total_akhir),
                step=1000,
            )

            if bayar < total_akhir:
                st.error(f"❌ Uang kurang Rp{total_akhir - bayar:,}")
            else:
                kembalian = bayar - total_akhir
                st.success(f"💰 Kembalian: **Rp{kembalian:,}**")
                siap_bayar = True

        elif opsi_bayar == "QRIS":
            st.markdown(
                """
                <div style="background-color: #0f172a; padding: 12px; border-radius: 8px; text-align: center; border: 1px solid #334155;">
                    <h4 style="margin:0; color: #38bdf8;">📱 SCAN UNTUK MEMBAYAR VIA QRIS</h4>
                    <p style="margin: 4px 0 0 0; font-size: 13px; color: #94a3b8;">Merchant: <b>MARKET KING (Cirebon)</b></p>
                </div>
                """,
                unsafe_allow_html=True,
            )

            payload_qris = f"00020101021226680016ID.MARKETKING.WWW0118936009180000000000520458125303360540{total_akhir}5802ID5911MARKET KING6007CIREBON6304"
            gambar_qr = buat_qr_code(payload_qris)

            c1, c2, c3 = st.columns([1, 2, 1])
            with c2:
                st.image(
                    gambar_qr,
                    caption=f"Scan Kode QR - Nominal: Rp{total_akhir:,}",
                    use_container_width=True,
                )

            st.caption(
                "🟢 Bebas menggunakan GoPay, OVO, Dana, ShopeePay, LinkAja & Mobile Banking."
            )
            bayar = total_akhir
            siap_bayar = True

        elif opsi_bayar == "Transfer Bank / Kartu":
            st.markdown("#### 🏧 Pilih Metode Non-Tunai:")
            sub_metode = st.radio(
                "Pilih Jalur:",
                ["Transfer Bank (Virtual Card)", "Mesin EDC (Debit/Kredit)"],
                horizontal=True,
            )

            if sub_metode == "Transfer Bank (Virtual Card)":
                st.write("Silakan pilih bank tujuan transfer:")
                pilihan_bank = st.selectbox(
                    "Pilih Bank:", ["BCA", "Mandiri", "BRI", "BNI"]
                )

                bank_info = REKENING_BANK[pilihan_bank]

                st.markdown(
                    f"""
                    <div style="background: {bank_info['bg']}; padding: 18px; border-radius: 12px; border-left: 8px solid {bank_info['color']}; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.3);">
                        <div style="display: flex; justify-content: space-between; align-items: center;">
                            <span style="font-size: 20px; font-weight: bold; color: {bank_info['color']};">{pilihan_bank}</span>
                            <span style="font-size: 11px; background: #334155; padding: 3px 8px; border-radius: 4px; color: #fff;">TRANSFER BANK</span>
                        </div>
                        <p style="margin: 12px 0 4px 0; font-size: 12px; color: #94a3b8;">Nomor Rekening Tujuan:</p>
                        <h2 style="margin: 0; font-family: monospace; color: #f8fafc; letter-spacing: 1.5px;">{bank_info['no']}</h2>
                        <p style="margin: 10px 0 0 0; font-size: 13px; color: #cbd5e1;">Atas Nama: <b>{REKENING_BANK['Atas Nama']}</b></p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
                st.caption(
                    f"📌 Harap transfer tepat sebesar **Rp{total_akhir:,}**"
                )

            else:
                st.markdown(
                    """
                    <div style="background: #1e293b; padding: 20px; border-radius: 12px; border: 1px dashed #475569; text-align: center;">
                        <h3 style="margin: 0; color: #38bdf8;">💳 MESIN EDC AKTIF</h3>
                        <p style="margin: 8px 0 0 0; color: #cbd5e1; font-size: 14px;">Silakan <b>Tap / Gesek / Insert</b> kartu Debit atau Kredit pelanggan pada mesin EDC kasir.</p>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

            bayar = total_akhir
            siap_bayar = True

        st.markdown("---")

        # CETAK STRUK DENGAN WAKTU REAL-TIME PERSIS SAAT TOMBOL DI-KLIK
        if siap_bayar:
            if st.button(
                "🖨️ Proses Pembayaran & Cetak Struk",
                type="primary",
                use_container_width=True,
            ):
                # Pengambilan jam dan detik presisi saat pembayaran ditekan
                waktu_transaksi = datetime.datetime.now(WIB).strftime(
                    "%Y-%m-%d %H:%M:%S"
                )

                lines_struk = [
                    "========================================",
                    "              MARKET KING               ",
                    "     Jl. Kartini No. 45, Kejaksan       ",
                    "              Kota Cirebon              ",
                    "========================================",
                    f"Kasir : {nama_kasir}",
                    f"Waktu : {waktu_transaksi} WIB",
                    "----------------------------------------",
                ]
                for item in st.session_state.keranjang:
                    lines_struk.append(f"{item['nama']}")
                    lines_struk.append(
                        f"  {item['jumlah']} x Rp{item['harga']:,} = Rp{item['subtotal']:,}"
                    )
                lines_struk.extend(
                    [
                        "----------------------------------------",
                        f"Subtotal      : Rp{subtotal_kotor:,}",
                    ]
                )
                if persen_diskon > 0:
                    lines_struk.append(
                        f"Diskon ({persen_diskon}%)  : -Rp{nominal_diskon:,}"
                    )
                lines_struk.extend(
                    [
                        f"Total Akhir   : Rp{total_akhir:,}",
                        f"Metode Bayar  : {opsi_bayar}",
                        f"Jumlah Bayar  : Rp{bayar:,}",
                        f"Kembalian     : Rp{kembalian:,}",
                        "========================================",
                        "   TERIMA KASIH TELAH BERBELANJA!       ",
                        "      HARAP SIMPAN STRUK INI            ",
                        "========================================",
                    ]
                )

                isi_struk = "\n".join(lines_struk)

                st.balloons()
                st.success(
                    f"✅ Transaksi Berhasil Diproses oleh **{nama_kasir}**!"
                )
                st.code(isi_struk, language="text")

                nama_file = f"struk_{datetime.datetime.now(WIB).strftime('%Y%m%d_%H%M%S')}.txt"
                st.download_button(
                    label="📥 Unduh Struk (.txt)",
                    data=isi_struk,
                    file_name=nama_file,
                    mime="text/plain",
                )