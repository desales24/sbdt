import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))

def set_cell_margins(cell, top=60, bottom=60, left=120, right=120):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(f'<w:tcMar {nsdecls("w")}><w:top w:w="{top}" w:type="dxa"/><w:bottom w:w="{bottom}" w:type="dxa"/><w:left w:w="{left}" w:type="dxa"/><w:right w:w="{right}" w:type="dxa"/></w:tcMar>')
    tcPr.append(tcMar)

def add_code_block(doc, code_text, left_indent=Inches(0.3)):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_background(cell, "F8FAFC")
    set_cell_margins(cell, top=60, bottom=60, left=120, right=120)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.05
    run = p.add_run(code_text.strip())
    run.font.name = "Consolas"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)
    
    # Spacing after table
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(0)
    p_after.paragraph_format.space_after = Pt(2)
    p_after.paragraph_format.line_spacing = 1.0

def add_image_safe(doc, image_path, caption_text, width=Inches(4.0), left_indent=Inches(0.3)):
    if os.path.exists(image_path):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(3)
        p_img.paragraph_format.space_after = Pt(2)
        run_img = p_img.add_run()
        run_img.add_picture(image_path, width=width)
        
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(0)
        p_cap.paragraph_format.space_after = Pt(6)
        run_cap = p_cap.add_run(caption_text)
        run_cap.font.name = "Calibri"
        run_cap.font.size = Pt(8.5)
        run_cap.font.italic = True
        run_cap.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)
    else:
        p_err = doc.add_paragraph()
        p_err.paragraph_format.left_indent = left_indent
        p_err.add_run(f"[Gambar tidak ditemukan: {image_path}]").font.color.rgb = RGBColor(0xDC, 0x26, 0x26)

def add_indented_paragraph(doc, text="", bold_prefix="", indent=Inches(0.3), space_after=Pt(3)):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = indent
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = space_after
    p.paragraph_format.line_spacing = 1.1
    if bold_prefix:
        r_bold = p.add_run(bold_prefix)
        r_bold.bold = True
        r_bold.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    if text:
        p.add_run(text)
    return p

def build_compact_report():
    doc = docx.Document()
    
    # Page setup - Margins 0.8 inch for density
    for s in doc.sections:
        s.top_margin = Inches(0.8)
        s.bottom_margin = Inches(0.8)
        s.left_margin = Inches(0.8)
        s.right_margin = Inches(0.8)
        
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Calibri'
    normal_style.font.size = Pt(10)
    normal_style.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)
    normal_style.paragraph_format.line_spacing = 1.1
    normal_style.paragraph_format.space_after = Pt(3)
    
    # Header Information (Compact)
    p_header = doc.add_paragraph()
    p_header.paragraph_format.space_before = Pt(0)
    p_header.paragraph_format.space_after = Pt(2)
    r_h1 = p_header.add_run("LAPORAN PRAKTIKUM SISTEM BASIS DATA TERDISTRIBUSI\n")
    r_h1.bold = True
    r_h1.font.size = Pt(13)
    r_h1.font.color.rgb = RGBColor(0x1E, 0x3A, 0x8A)
    
    r_h2 = p_header.add_run("MODUL PERTEMUAN 8: DISTRIBUTED TRANSACTION & PENERAPAN ACID MENGGUNAKAN POSTGRESQL")
    r_h2.bold = True
    r_h2.font.size = Pt(10.5)
    r_h2.font.color.rgb = RGBColor(0x25, 0x63, 0xEB)
    
    # Metadata Box (Indented & Compact)
    tbl_id = doc.add_table(rows=3, cols=2)
    tbl_id.alignment = WD_TABLE_ALIGNMENT.CENTER
    id_data = [
        ("Nama: Fransiskus Desales", "Mata Kuliah: Sistem Basis Data Terdistribusi (3 SKS)"),
        ("NIM: [Masukkan NIM Anda]", "Dosen: Ranny Meilisa, S.Kom., M.Pd.T."),
        ("Kelas: [Masukkan Kelas Anda]", "Tanggal Praktikum: 23 November 2026")
    ]
    for r_idx, (c0_text, c1_text) in enumerate(id_data):
        row = tbl_id.rows[r_idx]
        c0, c1 = row.cells[0], row.cells[1]
        c0.width = Inches(3.4)
        c1.width = Inches(3.4)
        set_cell_background(c0, "F1F5F9")
        set_cell_background(c1, "F1F5F9")
        set_cell_margins(c0, top=30, bottom=30, left=80, right=80)
        set_cell_margins(c1, top=30, bottom=30, left=80, right=80)
        p0, p1 = c0.paragraphs[0], c1.paragraphs[0]
        p0.paragraph_format.space_after = Pt(0); p1.paragraph_format.space_after = Pt(0)
        r0 = p0.add_run(c0_text); r1 = p1.add_run(c1_text)
        r0.font.size = Pt(9.5); r1.font.size = Pt(9.5)
        
    p_div = doc.add_paragraph()
    p_div.paragraph_format.space_before = Pt(4)
    p_div.paragraph_format.space_after = Pt(4)
    p_div.add_run("-" * 88).font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    # ==========================================
    # 1. BAGIAN F: LANGKAH KERJA DAN DOKUMENTASI PRAKTIK
    # ==========================================
    h_f = doc.add_heading("1. BAGIAN F: LANGKAH KERJA DAN DOKUMENTASI PRAKTIK", level=1)
    h_f.paragraph_format.space_before = Pt(6)
    h_f.paragraph_format.space_after = Pt(3)
    h_f.style.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    h_f.style.font.size = Pt(11.5)
    
    # 1.1 Praktik 1
    h_p1 = doc.add_heading("Praktik 1 – Pembuatan Database dan Tabel", level=2)
    h_p1.paragraph_format.left_indent = Inches(0.3)
    h_p1.paragraph_format.space_before = Pt(4)
    h_p1.paragraph_format.space_after = Pt(2)
    h_p1.style.font.size = Pt(10.5)
    
    add_indented_paragraph(doc, "Membuka Query Tool pada database bawaan postgres, membuat database latihan db_distributed_transaction, kemudian merancang skema tabel mahasiswa dan pembayaran dengan relasi Foreign Key.", indent=Inches(0.3))
    add_code_block(doc, """-- 1. Membuat Database Latihan
CREATE DATABASE db_distributed_transaction;

-- 2. Membuat Tabel Mahasiswa (Domain Akademik)
CREATE TABLE mahasiswa (
    id_mahasiswa VARCHAR(10) PRIMARY KEY,
    nama VARCHAR(100) NOT NULL,
    status_registrasi VARCHAR(20) NOT NULL
);

-- 3. Membuat Tabel Pembayaran (Domain Keuangan)
CREATE TABLE pembayaran (
    id_pembayaran SERIAL PRIMARY KEY,
    id_mahasiswa VARCHAR(10) NOT NULL,
    jumlah NUMERIC(12,2) NOT NULL,
    tanggal_bayar DATE NOT NULL,
    CONSTRAINT fk_pembayaran_mahasiswa
        FOREIGN KEY (id_mahasiswa)
        REFERENCES mahasiswa(id_mahasiswa)
);""")
    add_image_safe(doc, "dokumentasi_praktikum_f/pembuatan server.png", "Gambar 1.1: Registrasi server pgAdmin.")
    add_image_safe(doc, "dokumentasi_praktikum_f/membuat database.png", "Gambar 1.2: Pembuatan database db_distributed_transaction.")
    add_image_safe(doc, "dokumentasi_praktikum_f/Membuat Tabel Mahasiswa dan Pembayaran.png", "Gambar 1.3: Pembuatan tabel mahasiswa dan pembayaran beserta constraint FK.")

    # 1.2 Praktik 2
    h_p2 = doc.add_heading("Praktik 2 – Memasukkan Data Awal Mahasiswa", level=2)
    h_p2.paragraph_format.left_indent = Inches(0.3)
    h_p2.paragraph_format.space_before = Pt(4)
    h_p2.paragraph_format.space_after = Pt(2)
    h_p2.style.font.size = Pt(10.5)
    
    add_indented_paragraph(doc, "Memasukkan 3 baris data awal mahasiswa (Andi, Budi, Citra) dengan status awal registrasi 'Belum Bayar'.", indent=Inches(0.3))
    add_code_block(doc, """INSERT INTO mahasiswa (id_mahasiswa, nama, status_registrasi)
VALUES
    ('M001', 'Andi', 'Belum Bayar'),
    ('M002', 'Budi', 'Belum Bayar'),
    ('M003', 'Citra', 'Belum Bayar');

SELECT * FROM mahasiswa;""")
    add_image_safe(doc, "dokumentasi_praktikum_f/Memasukkan Data Awal.png", "Gambar 1.4: Tiga data awal mahasiswa berhasil dimasukkan.")

    # 1.3 Praktik 3
    h_p3 = doc.add_heading("Praktik 3 – Menguji Atomicity dengan COMMIT", level=2)
    h_p3.paragraph_format.left_indent = Inches(0.3)
    h_p3.paragraph_format.space_before = Pt(4)
    h_p3.paragraph_format.space_after = Pt(2)
    h_p3.style.font.size = Pt(10.5)
    
    add_indented_paragraph(doc, "Skenario pembayaran Andi (M001) sebesar Rp2.500.000. Operasi INSERT pembayaran dan UPDATE status dikemas dalam satu transaksi atomik. Perintah COMMIT mengesahkan seluruh operasi secara permanen (all-or-nothing terpenuhi).", indent=Inches(0.3))
    add_code_block(doc, """BEGIN;

INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M001', 2500000, CURRENT_DATE);

UPDATE mahasiswa
SET status_registrasi = 'Sudah Bayar'
WHERE id_mahasiswa = 'M001';

COMMIT;

SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M001';
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M001';""")
    add_image_safe(doc, "dokumentasi_praktikum_f/Menguji Atomicity dengan COMMIT.png", "Gambar 1.5: Transaksi COMMIT berhasil, status Andi menjadi Sudah Bayar.")

    # 1.4 Praktik 4
    h_p4 = doc.add_heading("Praktik 4 – Menguji Atomicity dengan ROLLBACK", level=2)
    h_p4.paragraph_format.left_indent = Inches(0.3)
    h_p4.paragraph_format.space_before = Pt(4)
    h_p4.paragraph_format.space_after = Pt(2)
    h_p4.style.font.size = Pt(10.5)
    
    add_indented_paragraph(doc, "Skenario pembatalan transaksi Budi (M002). Transaksi dibatalkan dengan ROLLBACK. Status Budi tetap 'Belum Bayar' dan tidak ada pembayaran parsial yang tertinggal.", indent=Inches(0.3))
    add_code_block(doc, """BEGIN;

INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M002', 2500000, CURRENT_DATE);

UPDATE mahasiswa
SET status_registrasi = 'Sudah Bayar'
WHERE id_mahasiswa = 'M002';

ROLLBACK;

SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M002';
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M002';""")
    add_image_safe(doc, "dokumentasi_praktikum_f/Menguji Atomicity dengan ROLLBACK.png", "Gambar 1.6: Transaksi ROLLBACK berhasil, status Budi tetap Belum Bayar.")

    # 1.5 Praktik 5
    h_p5 = doc.add_heading("Praktik 5 – Menguji Consistency dengan CHECK Constraint", level=2)
    h_p5.paragraph_format.left_indent = Inches(0.3)
    h_p5.paragraph_format.space_before = Pt(4)
    h_p5.paragraph_format.space_after = Pt(2)
    h_p5.style.font.size = Pt(10.5)
    
    add_indented_paragraph(doc, "Menambahkan constraint CHECK (jumlah > 0). Ketika dicoba memasukkan nilai negatif (-100000), transaksi ditolak oleh PostgreSQL (constraint violation) dan sesi dipulihkan dengan ROLLBACK.", indent=Inches(0.3))
    add_code_block(doc, """-- 1. Tambahkan constraint
ALTER TABLE pembayaran
ADD CONSTRAINT cek_jumlah_pembayaran
CHECK (jumlah > 0);

-- 2. Uji transaksi negatif
BEGIN;
INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M003', -100000, CURRENT_DATE);
COMMIT;

-- 3. Pemulihan sesi
ROLLBACK;
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M003';""")
    add_image_safe(doc, "dokumentasi_praktikum_f/Menguji Consistency dengan CHECK Constraint tahap 1.png", "Gambar 1.7: PostgreSQL menolak INSERT nominal negatif dengan pesan error constraint violation.")
    add_image_safe(doc, "dokumentasi_praktikum_f/Menguji Consistency dengan CHECK Constraint tahap 2.png", "Gambar 1.8: Pemulihan transaksi aborted dengan ROLLBACK dan verifikasi data.")

    # 1.6 Praktik 6
    h_p6 = doc.add_heading("Praktik 6 – Mengamati Isolation dengan Dua Sesi Koneksi", level=2)
    h_p6.paragraph_format.left_indent = Inches(0.3)
    h_p6.paragraph_format.space_before = Pt(4)
    h_p6.paragraph_format.space_after = Pt(2)
    h_p6.style.font.size = Pt(10.5)
    
    add_indented_paragraph(doc, "Pengamatan isolasi konkuren pada level READ COMMITTED. Sesi 2 terlindungi dari membaca perubahan yang belum di-commit oleh Sesi 1 (pencegahan Dirty Read).", indent=Inches(0.3))
    add_code_block(doc, """-- [Sesi 1]
BEGIN;
UPDATE mahasiswa SET status_registrasi = 'Sudah Bayar' WHERE id_mahasiswa = 'M003';

-- [Sesi 2 - Sebelum Commit]
SELECT id_mahasiswa, nama, status_registrasi FROM mahasiswa WHERE id_mahasiswa = 'M003';

-- [Sesi 1]
COMMIT;

-- [Sesi 2 - Sesudah Commit]
SELECT id_mahasiswa, nama, status_registrasi FROM mahasiswa WHERE id_mahasiswa = 'M003';""")
    add_image_safe(doc, "dokumentasi_praktikum_f/Mengamati Isolation dengan Dua Sesi tahap 1.png", "Gambar 1.9: Sesi 1 melakukan UPDATE status M003 tanpa COMMIT.")
    add_image_safe(doc, "dokumentasi_praktikum_f/Mengamati Isolation dengan Dua Sesi tahap 2.png", "Gambar 1.10: Sesi 2 membaca data lama (Belum Bayar) — dirty read dicegah.")
    add_image_safe(doc, "dokumentasi_praktikum_f/Mengamati Isolation dengan Dua Sesi tahap 3.png", "Gambar 1.11: Sesi 1 mengesahkan perubahan dengan COMMIT.")
    add_image_safe(doc, "dokumentasi_praktikum_f/Mengamati Isolation dengan Dua Sesi tahap 4.png", "Gambar 1.12: Sesi 2 membaca data baru yang sah (Sudah Bayar).")

    # 1.7 Praktik 7
    h_p7 = doc.add_heading("Praktik 7 – Mengamati Durability", level=2)
    h_p7.paragraph_format.left_indent = Inches(0.3)
    h_p7.paragraph_format.space_before = Pt(4)
    h_p7.paragraph_format.space_after = Pt(2)
    h_p7.style.font.size = Pt(10.5)
    
    add_indented_paragraph(doc, "Membuktikan Durability: pembayaran kedua Andi sebesar Rp500.000 di-commit, tab ditutup, lalu saat sesi baru dibuka data tetap persisten tersimpan di media penyimpanan sekunder.", indent=Inches(0.3))
    add_code_block(doc, """BEGIN;
INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M001', 500000, CURRENT_DATE);
COMMIT;

-- Koneksi diputus, lalu dibuka kembali:
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M001' ORDER BY id_pembayaran;""")
    add_image_safe(doc, "dokumentasi_praktikum_f/Mengamati Durability tahap 1.png", "Gambar 1.13: Transaksi pembayaran Rp500.000 berhasil di-commit.")
    add_image_safe(doc, "dokumentasi_praktikum_f/Mengamati Durability tahap 2.png", "Gambar 1.14: Tab Query Tool ditutup.")
    add_image_safe(doc, "dokumentasi_praktikum_f/Mengamati Durability tahap 3.png", "Gambar 1.15: Sesi baru membaca seluruh data pembayaran Andi yang tetap persisten.")

    # ==========================================
    # 2. BAGIAN H: TUGAS PRAKTIKUM MANDIRI
    # ==========================================
    h_h = doc.add_heading("2. BAGIAN H: PENYELESAIAN TUGAS PRAKTIKUM MANDIRI", level=1)
    h_h.paragraph_format.space_before = Pt(6)
    h_h.paragraph_format.space_after = Pt(3)
    h_h.style.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    h_h.style.font.size = Pt(11.5)

    # Tugas 1
    h_t1 = doc.add_heading("Tugas 1: Menambahkan Mahasiswa Baru M004", level=2)
    h_t1.paragraph_format.left_indent = Inches(0.3)
    h_t1.paragraph_format.space_before = Pt(4)
    h_t1.paragraph_format.space_after = Pt(2)
    h_t1.style.font.size = Pt(10.5)
    add_indented_paragraph(doc, "Tambahkan satu mahasiswa baru dengan ID M004 dan status Belum Bayar.", bold_prefix="Soal: ", indent=Inches(0.3))
    add_code_block(doc, """INSERT INTO mahasiswa (id_mahasiswa, nama, status_registrasi)
VALUES ('M004', 'Dewi', 'Belum Bayar');

SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M004';""")
    add_image_safe(doc, "dokumentasi_praktikum_h/Menambahkan Mahasiswa Baru (M004).png", "Gambar 2.1: Input data mahasiswa M004 Dewi dengan status Belum Bayar.")

    # Tugas 2
    h_t2 = doc.add_heading("Tugas 2: Transaksi Pembayaran M004 dengan COMMIT", level=2)
    h_t2.paragraph_format.left_indent = Inches(0.3)
    h_t2.paragraph_format.space_before = Pt(4)
    h_t2.paragraph_format.space_after = Pt(2)
    h_t2.style.font.size = Pt(10.5)
    add_indented_paragraph(doc, "Buat transaksi pembayaran M004 sebesar Rp3.000.000 dan ubah status registrasinya menjadi Sudah Bayar. Akhiri transaksi dengan COMMIT.", bold_prefix="Soal: ", indent=Inches(0.3))
    add_code_block(doc, """BEGIN;

INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M004', 3000000, CURRENT_DATE);

UPDATE mahasiswa
SET status_registrasi = 'Sudah Bayar'
WHERE id_mahasiswa = 'M004';

COMMIT;

SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M004';
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M004';""")
    add_image_safe(doc, "dokumentasi_praktikum_h/Transaksi Pembayaran M004 dengan COMMIT.png", "Gambar 2.2: Transaksi COMMIT pembayaran M004 Rp3.000.000 dan update status registrasi.")

    # Tugas 3
    h_t3 = doc.add_heading("Tugas 3: Skenario Transaksi M002 dengan ROLLBACK", level=2)
    h_t3.paragraph_format.left_indent = Inches(0.3)
    h_t3.paragraph_format.space_before = Pt(4)
    h_t3.paragraph_format.space_after = Pt(2)
    h_t3.style.font.size = Pt(10.5)
    add_indented_paragraph(doc, "Buat skenario transaksi untuk M002 yang berisi INSERT pembayaran dan UPDATE status, kemudian batalkan dengan ROLLBACK.", bold_prefix="Soal: ", indent=Inches(0.3))
    add_code_block(doc, """BEGIN;

INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M002', 3000000, CURRENT_DATE);

UPDATE mahasiswa
SET status_registrasi = 'Sudah Bayar'
WHERE id_mahasiswa = 'M002';

ROLLBACK;

SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M002';
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M002';""")
    add_image_safe(doc, "dokumentasi_praktikum_h/Skenario Transaksi M002 dengan ROLLBACK.png", "Gambar 2.3: Pembatalan transaksi M002 dengan ROLLBACK; status Budi tetap Belum Bayar.")

    # Tugas 4
    h_t4 = doc.add_heading("Tugas 4: Pengujian CHECK Constraint Nilai Negatif", level=2)
    h_t4.paragraph_format.left_indent = Inches(0.3)
    h_t4.paragraph_format.space_before = Pt(4)
    h_t4.paragraph_format.space_after = Pt(2)
    h_t4.style.font.size = Pt(10.5)
    add_indented_paragraph(doc, "Uji CHECK constraint dengan memasukkan jumlah pembayaran negatif. Sertakan pesan error yang diperoleh.", bold_prefix="Soal: ", indent=Inches(0.3))
    add_code_block(doc, """-- Tahap 1: Eksekusi yang memicu pelanggaran constraint
BEGIN;
INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M004', -500000, CURRENT_DATE);
COMMIT;

-- Tahap 2: Pemulihan transaksi
ROLLBACK;
SELECT * FROM pembayaran WHERE jumlah < 0;""")
    add_indented_paragraph(doc, "ERROR: new row for relation \"pembayaran\" violates check constraint \"cek_jumlah_pembayaran\"\nDETAIL: Failing row contains (..., M004, -500000.00, 2026-...).", bold_prefix="Pesan Error PostgreSQL: ", indent=Inches(0.45))
    add_image_safe(doc, "dokumentasi_praktikum_h/Menguji CHECK Constraint dengan Nilai Negatif tahap 1.png", "Gambar 2.4: Pesan galat constraint violation saat memasukkan nominal negatif.")
    add_image_safe(doc, "dokumentasi_praktikum_h/Menguji CHECK Constraint dengan Nilai Negatif tahap 2.png", "Gambar 2.5: Pemulihan sesi dan verifikasi data negatif tidak masuk ke tabel.")

    # Tugas 5
    h_t5 = doc.add_heading("Tugas 5: Pengamatan Isolation Dua Sesi pada Mahasiswa M004", level=2)
    h_t5.paragraph_format.left_indent = Inches(0.3)
    h_t5.paragraph_format.space_before = Pt(4)
    h_t5.paragraph_format.space_after = Pt(2)
    h_t5.style.font.size = Pt(10.5)
    add_indented_paragraph(doc, "Lakukan pengamatan Isolation menggunakan dua sesi dan dokumentasikan hasil sebelum serta sesudah COMMIT.", bold_prefix="Soal: ", indent=Inches(0.3))
    add_code_block(doc, """-- Sesi 1:
BEGIN;
UPDATE mahasiswa SET status_registrasi = 'Sedang Diproses' WHERE id_mahasiswa = 'M004';

-- Sesi 2 (Sebelum Sesi 1 Commit):
SELECT id_mahasiswa, nama, status_registrasi FROM mahasiswa WHERE id_mahasiswa = 'M004';

-- Sesi 1:
COMMIT;

-- Sesi 2 (Sesudah Sesi 1 Commit):
SELECT id_mahasiswa, nama, status_registrasi FROM mahasiswa WHERE id_mahasiswa = 'M004';""")
    add_image_safe(doc, "dokumentasi_praktikum_h/Pengamatan Isolation Menggunakan Dua Sesi tahap 1.png", "Gambar 2.6: Sesi 1 menjalankan UPDATE status M004 tanpa COMMIT.")
    add_image_safe(doc, "dokumentasi_praktikum_h/Pengamatan Isolation Menggunakan Dua Sesi tahap 2.png", "Gambar 2.7: Sesi 2 sebelum commit membaca status lama ('Sudah Bayar') — dirty read dicegah.")
    add_image_safe(doc, "dokumentasi_praktikum_h/Pengamatan Isolation Menggunakan Dua Sesi tahap 3.png", "Gambar 2.8: Sesi 1 mengesahkan transaksi dengan COMMIT.")
    add_image_safe(doc, "dokumentasi_praktikum_h/Pengamatan Isolation Menggunakan Dua Sesi tahap 4.png", "Gambar 2.9: Sesi 2 sesudah commit membaca status baru ('Sedang Diproses').")

    # Tugas 6
    h_t6 = doc.add_heading("Tugas 6: Analisis Perancangan Transaksi Terdistribusi Dua Server", level=2)
    h_t6.paragraph_format.left_indent = Inches(0.3)
    h_t6.paragraph_format.space_before = Pt(4)
    h_t6.paragraph_format.space_after = Pt(2)
    h_t6.style.font.size = Pt(10.5)
    add_indented_paragraph(doc, "Tuliskan penjelasan singkat bagaimana kasus pembayaran universitas dapat dikembangkan menjadi transaksi terdistribusi yang melibatkan dua server.", bold_prefix="Soal: ", indent=Inches(0.3))
    
    t6_points = [
        ("1. Arsitektur Pemisahan Fisik Server:", 
         "Sistem dibagi menjadi Server 1 (Database Akademik: tabel mahasiswa) dan Server 2 (Database Keuangan: tabel pembayaran) yang saling terhubung melalui jaringan TCP/IP."),
        ("2. Masalah & Risiko Kegagalan (Partial Failure):",
         "Jika Server Keuangan berhasil melakukan commit lokal terhadap pencatatan pembayaran, tetapi jaringan ke Server Akademik terputus atau Server Akademik crash sebelum status registrasi diubah menjadi 'Sudah Bayar', maka terjadi inkonsistensi data serius. Mahasiswa telah membayar, namun status akademiknya tetap 'Belum Bayar'."),
        ("3. Solusi dengan Protokol Two-Phase Commit (2PC):",
         "Diterapkan Transaction Coordinator dengan dua fase:\n"
         "• Fase 1 (Prepare): Koordinator mengirim pesan PREPARE ke kedua server. Masing-masing server mengeksekusi operasi lokal, menahan lock, menulis ke log WAL, lalu membalas VOTE_COMMIT (READY) jika siap, atau VOTE_ABORT (NO) jika gagal.\n"
         "• Fase 2 (Commit/Abort): Jika kedua server membalas READY, Koordinator mengirim instruksi GLOBAL_COMMIT. Jika salah satu server membalas NO atau timeout, Koordinator mengirim GLOBAL_ABORT sehingga semua server membatalkan transaksi (rollback lokal). Data tetap konsisten (all-or-nothing).")
    ]
    for p_title, p_desc in t6_points:
        add_indented_paragraph(doc, p_desc, bold_prefix=f"\t{p_title} ", indent=Inches(0.3))

    # ==========================================
    # 3. BAGIAN I: JAWABAN PERTANYAAN ANALISIS DAN DISKUSI
    # ==========================================
    h_i = doc.add_heading("3. BAGIAN I: JAWABAN PERTANYAAN ANALISIS DAN DISKUSI", level=1)
    h_i.paragraph_format.space_before = Pt(6)
    h_i.paragraph_format.space_after = Pt(3)
    h_i.style.font.color.rgb = RGBColor(0x0F, 0x17, 0x2A)
    h_i.style.font.size = Pt(11.5)

    qa_list = [
        ("1. Apa perbedaan transaksi lokal dan transaksi terdistribusi?",
         "• Transaksi Lokal: Seluruh operasi basis data dilakukan pada satu server/instance DBMS tunggal. Karakteristik ACID diatur secara lokal melalui shared memory, local lock manager, dan write-ahead log internal.\n"
         "• Transaksi Terdistribusi: Melibatkan dua atau lebih sistem basis data otonom pada server/lokasi berbeda yang terhubung melalui jaringan komputer untuk menyelesaikan satu proses bisnis. Memerlukan koordinator global (Transaction Coordinator) dan protokol konsensus (seperti 2PC) guna mengantisipasi latensi jaringan, partisi, dan kegagalan parsial."),
        
        ("2. Mengapa proses pencatatan pembayaran dan perubahan status registrasi perlu dijaga konsistensinya?",
         "Kedua proses ini merupakan satu kesatuan unit bisnis yang tidak boleh terpisah. Jika pembayaran tercatat tetapi status registrasi tidak berubah, mahasiswa dirugikan secara administratif karena hak akademiknya tertahan padahal sudah membayar. Sebaliknya, jika status menjadi 'Sudah Bayar' tanpa adanya pencatatan pembayaran di bagian keuangan, institusi mengalami kerugian finansial akibat kebocoran kas. Konsistensi menjaga invariant bisnis bahwa status lunas selalu didukung oleh bukti penerimaan kas yang sah."),
        
        ("3. Apa perbedaan dampak COMMIT dan ROLLBACK terhadap data?",
         "• COMMIT: Mengesahkan seluruh modifikasi data (INSERT, UPDATE, DELETE) dalam transaksi secara permanen ke media penyimpanan fisik (disk), merilis lock, dan menjadikan data baru terlihat secara publik oleh transaksi/sesi lain.\n"
         "• ROLLBACK: Membatalkan seluruh modifikasi data yang belum disahkan, mengembalikan kondisi tabel ke state awal tepat sebelum transaksi dimulai (undo), melepaskan seluruh lock, dan memastikan tidak ada jejak perubahan parsial yang tersisa."),
        
        ("4. Bagaimana CHECK constraint membantu menerapkan prinsip Consistency?",
         "Prinsip Consistency menyatakan bahwa transaksi hanya boleh mentransisikan database dari satu kondisi valid ke kondisi valid lainnya sesuai aturan skema. CHECK constraint (seperti jumlah > 0) bertindak sebagai gerbang validasi logika deklaratif di tingkat DBMS. Ketika transaksi mencoba memasukkan data yang melanggar batasan bisnis (seperti nilai negatif atau nol), PostgreSQL langsung menolak instruksi tersebut dan membatalkan transaksi (aborted state), sehingga integritas domain data tetap terpelihara dan data korup tidak pernah tersimpan."),
        
        ("5. Apa yang diamati pada Sesi 2 ketika Sesi 1 belum melakukan COMMIT? Jelaskan kaitannya dengan tingkat isolasi READ COMMITTED.",
         "Pada Sesi 2, kueri SELECT menampilkan nilai data lama yang telah di-commit sebelumnya (yaitu 'Belum Bayar' atau 'Sudah Bayar'), bukan nilai sementara yang sedang diubah oleh Sesi 1. Hal ini terjadi karena isolasi default PostgreSQL adalah READ COMMITTED, di mana kueri hanya diizinkan membaca snapshot data yang statusnya sudah berstatus committed sebelum kueri dimulai. Mekanisme ini mencegah anomali Dirty Read, yaitu pembacaan data yang belum sah dan masih berpotensi di-rollback oleh transaksi lain."),
        
        ("6. Mengapa transaksi yang melibatkan beberapa server lebih kompleks daripada transaksi pada satu server?",
         "Kompleksitas meningkat karena faktor lingkungan terdistribusi:\n"
         "1. Ketidakandalan Jaringan (Network Partitions): Pesan antar-server dapat tertunda, hilang, atau terputus total.\n"
         "2. Kegagalan Parsial (Partial Failures): Satu node server bisa sukses mengeksekusi operasi lokal, sementara node lain crash di tengah jalan.\n"
         "3. Absennya Global Clock & Shared Memory: Tidak ada memori atau waktu bersama mutlak untuk menyinkronkan urutan eksekusi kejadian.\n"
         "4. Overhead Koordinasi: Memerlukan pertukaran pesan jaringan bolak-balik untuk protokol konsensus (seperti 2PC/Raft), yang menurunkan performa throughput.\n"
         "5. Distributed Deadlock: Deadlock dapat membentuk siklus ketergantungan kunci data lintas server yang memerlukan detektor terpusat atau algoritma deteksi terdistribusi."),
        
        ("7. Jelaskan secara ringkas tahapan Prepare dan Commit/Abort pada Two-Phase Commit (2PC).",
         "• Tahap 1 – Prepare (Persiapan):\n"
         "Koordinator transaksi mengirim pesan PREPARE ke seluruh peserta (participants). Tiap peserta mengeksekusi transaksi secara lokal, mengunci sumber daya (locks), menulis redo/undo log ke disk permanen, lalu mengirim suara balasan: VOTE_COMMIT (READY) jika siap, atau VOTE_ABORT (NO) jika gagal.\n"
         "• Tahap 2 – Commit / Abort (Keputusan Akhir):\n"
         "- Jika seluruh peserta membalas READY, Koordinator mencatat keputusan commit dan mengirim perintah GLOBAL_COMMIT. Peserta mengesahkan perubahan secara permanen dan merilis locks.\n"
         "- Jika terdapat satu saja peserta yang membalas NO atau terjadi batas waktu habis (timeout), Koordinator mengirimkan instruksi GLOBAL_ABORT. Seluruh peserta membatalkan transaksi secara serentak (rollback lokal).")
    ]
    for q, a in qa_list:
        add_indented_paragraph(doc, a, bold_prefix=f"\t{q}\n", indent=Inches(0.3), space_after=Pt(5))

    doc.save("Laporan_Praktikum_Pertemuan_8.docx")
    print("Compact report generated: Laporan_Praktikum_Pertemuan_8.docx")

if __name__ == "__main__":
    build_compact_report()
