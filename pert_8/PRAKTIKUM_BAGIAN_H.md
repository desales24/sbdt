# Praktikum Bagian H: Tugas Praktikum Mandiri
**Mata Kuliah: Sistem Basis Data Terdistribusi — Pertemuan 8**
**Topik: Distributed Transaction & Karakteristik ACID**

Dokumen ini disusun khusus memuat seluruh langkah eksekusi, sintaks SQL siap salin (*copy-paste*) untuk **pgAdmin 4**, panduan tangkapan layar (*screenshot*), serta uraian analisis untuk **Bagian H (Tugas Praktikum Mandiri)**.

> **Petunjuk di pgAdmin:** 
> Pastikan seluruh kueri di bawah ini dijalankan pada database **`db_distributed_transaction`**.

---

## Tugas 1: Menambahkan Mahasiswa Baru (M004)

### 1. Kueri Eksekusi
Salin dan jalankan kueri berikut pada Query Tool:

```sql
-- Menambahkan data mahasiswa M004
INSERT INTO mahasiswa (id_mahasiswa, nama, status_registrasi)
VALUES ('M004', 'Dewi', 'Belum Bayar');

-- Memeriksa data yang berhasil disimpan
SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M004';
```

### 2. Hasil yang Diharapkan
Tampil 1 baris data:
* `id_mahasiswa`: `M004`
* `nama`: `Dewi`
* `status_registrasi`: `Belum Bayar`

📸 **Screenshot 1:** Ambil tangkapan layar hasil kueri `SELECT` mahasiswa M004.

---

## Tugas 2: Transaksi Pembayaran M004 dengan COMMIT

### 1. Kueri Eksekusi
Salin dan jalankan seluruh blok transaksi berikut:

```sql
BEGIN;

-- 1. Mencatat transaksi pembayaran Rp3.000.000 untuk M004
INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M004', 3000000, CURRENT_DATE);

-- 2. Memperbarui status registrasi menjadi 'Sudah Bayar'
UPDATE mahasiswa
SET status_registrasi = 'Sudah Bayar'
WHERE id_mahasiswa = 'M004';

-- 3. Menyimpan perubahan secara permanen
COMMIT;

-- Verifikasi hasil eksekusi:
SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M004';
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M004';
```

### 2. Hasil yang Diharapkan
* Status registrasi mahasiswa `M004` berubah menjadi `'Sudah Bayar'`.
* Pada tabel `pembayaran` bertambah 1 baris catatan pembayaran `M004` sebesar `3000000.00`.

📸 **Screenshot 2:** Ambil tangkapan layar pesan `COMMIT` dan kedua tabel hasil verifikasi `SELECT`.

---

## Tugas 3: Skenario Transaksi M002 dengan ROLLBACK

### 1. Kueri Eksekusi
Salin dan jalankan seluruh blok transaksi pembatalan berikut:

```sql
BEGIN;

-- 1. Simulasi pencatatan pembayaran untuk M002
INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M002', 3000000, CURRENT_DATE);

-- 2. Simulasi pembaruan status registrasi M002
UPDATE mahasiswa
SET status_registrasi = 'Sudah Bayar'
WHERE id_mahasiswa = 'M002';

-- 3. Membatalkan seluruh operasi dalam transaksi ini
ROLLBACK;

-- Verifikasi pembatalan:
SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M002';
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M002';
```

### 2. Hasil yang Diharapkan
* Status registrasi Budi (`M002`) **tetap** `'Belum Bayar'`.
* Tidak ada baris pembayaran baru yang tersimpan untuk `M002`.

📸 **Screenshot 3:** Ambil tangkapan layar perintah `ROLLBACK` dan hasil verifikasi data M002.

---

## Tugas 4: Menguji CHECK Constraint dengan Nilai Negatif

### Tahap 4.1: Eksekusi Nilai Negatif (Sengaja Memicu Error)
Salin dan jalankan kueri berikut:

```sql
BEGIN;

-- Mencoba memasukkan nominal negatif (-500000)
INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M004', -500000, CURRENT_DATE);

COMMIT;
```

* **Pesan Galat (Error) PostgreSQL:**
  ```text
  ERROR: new row for relation "pembayaran" violates check constraint "cek_jumlah_pembayaran"
  DETAIL: Failing row contains (..., M004, -500000.00, 2026-...).
  ```

📸 **Screenshot 4A:** Ambil tangkapan layar pesan galat *violates check constraint* di atas.

### Tahap 4.2: Pemulihan Sesi dan Verifikasi
Karena transaksi berada dalam kondisi *aborted*, jalankan kueri pemulihan berikut:

```sql
-- Pulihkan status sesi kueri
ROLLBACK;

-- Verifikasi bahwa data bernilai negatif tidak pernah masuk ke database
SELECT * FROM pembayaran WHERE jumlah < 0;
```

* **Hasil yang Diharapkan:** Tabel `pembayaran` mengembalikan 0 baris (*empty result*).

📸 **Screenshot 4B:** Ambil tangkapan layar hasil `SELECT` yang kosong setelah `ROLLBACK`.

---

## Tugas 5: Pengamatan Isolation Menggunakan Dua Sesi

> **Persiapan di pgAdmin:** Buka **dua jendela/tab Query Tool terpisah** pada database `db_distributed_transaction`. Beri nama **Sesi 1** dan **Sesi 2**.

### Langkah 1: Di Tab Sesi 1 (Query Tool 1)
```sql
BEGIN;

-- Mengubah status registrasi M004 menjadi 'Sedang Diproses'
UPDATE mahasiswa
SET status_registrasi = 'Sedang Diproses'
WHERE id_mahasiswa = 'M004';

-- PENTING: JANGAN jalankan COMMIT dahulu!
```

### Langkah 2: Di Tab Sesi 2 (Query Tool 2) — Kondisi Sebelum COMMIT
Salin dan jalankan kueri baca data:

```sql
SELECT id_mahasiswa, nama, status_registrasi
FROM mahasiswa
WHERE id_mahasiswa = 'M004';
```

* **Hasil yang Terlihat:** Status `M004` masih tetap `'Sudah Bayar'`. Sesi 2 membaca data yang sah di-commit sebelumnya (mencegah fenomena *Dirty Read* pada tingkat isolasi *READ COMMITTED*).

📸 **Screenshot 5A:** Ambil tangkapan layar tampilan Sesi 2 **sebelum COMMIT**.

### Langkah 3: Kembali ke Tab Sesi 1 (Query Tool 1)
Jalankan perintah commit untuk mengesahkan perubahan:

```sql
COMMIT;
```

### Langkah 4: Kembali ke Tab Sesi 2 (Query Tool 2) — Kondisi Sesudah COMMIT
Jalankan kembali kueri baca data:

```sql
SELECT id_mahasiswa, nama, status_registrasi
FROM mahasiswa
WHERE id_mahasiswa = 'M004';
```

* **Hasil yang Terlihat:** Status `M004` kini telah terbarui menjadi `'Sedang Diproses'`.

📸 **Screenshot 5B:** Ambil tangkapan layar tampilan Sesi 2 **sesudah COMMIT**.

---

## Tugas 6: Uraian Analisis Transaksi Terdistribusi Dua Server

> **Pertanyaan Modul:** *Tuliskan penjelasan singkat bagaimana kasus pembayaran universitas dapat dikembangkan menjadi transaksi terdistribusi yang melibatkan dua server.*

### Jawaban Analisis untuk Laporan Praktikum:

1. **Pemisahan Server Berdasarkan Domain Bisnis:**
   * **Server 1 (Database Akademik):** Mengelola tabel `mahasiswa` yang menyimpan identitas mahasiswa dan kolom status registrasi (`status_registrasi`).
   * **Server 2 (Database Keuangan):** Mengelola tabel `pembayaran` yang mencatat detail transaksi keuangan (rekening, nominal pembayaran, tanggal bayar).

2. **Masalah & Risiko Inkonsistensi (*Partial Failure*):**
   * Pada sistem terpusat (satu server), sifat ACID dikelola langsung oleh PostgreSQL lokal secara aman.
   * Pada arsitektur dua server terdistribusi melalui jaringan:
     * Jika mahasiswa melakukan pembayaran dan **Server Keuangan berhasil mencatat data (`COMMIT` lokal)**, namun sesaat kemudian terjadi gangguan jaringan (*network partition*) atau **Server Akademik mengalami kegagalan (*crash*)**, maka status registrasi di Server Akademik tidak sempat diperbarui.
     * Akibatnya timbul kondisi data yang bertentangan: uang mahasiswa telah terpotong di bagian keuangan, tetapi di sistem akademik mahasiswa masih berstatus `'Belum Bayar'`.

3. **Penyelesaian dengan Protokol Two-Phase Commit (2PC):**
   Untuk menjamin sifat *Atomicity* dan *Consistency* lintas server, diterapkan mekanisme **Transaction Coordinator** dengan protokol 2PC:
   * **Fase 1 (Prepare Phase):**
     * Koordinator mengirim pesan `PREPARE` ke Server Keuangan dan Server Akademik.
     * Kedua server mengeksekusi operasi secara lokal, menahan *lock*, menulis data ke *transaction log/redo log*, lalu membalas ke Koordinator berupa pesan persetujuan (`VOTE_COMMIT`) atau penolakan (`VOTE_ABORT`).
   * **Fase 2 (Commit / Abort Phase):**
     * **Jika kedua server membalas `VOTE_COMMIT`:** Koordinator mengirim instruksi `GLOBAL_COMMIT` ke kedua server. Perubahan disahkan secara permanen di kedua database secara serentak.
     * **Jika salah satu server membalas `VOTE_ABORT` atau tidak merespons (*timeout*):** Koordinator mengirim instruksi `GLOBAL_ABORT`. Server yang sudah siap akan melakukan *rollback* lokal, sehingga integritas data terjaga secara utuh (*all-or-nothing*).
