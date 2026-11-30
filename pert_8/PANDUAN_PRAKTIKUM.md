# Panduan Lengkap Praktikum Sistem Basis Data Terdistribusi
**Modul Pertemuan 8: Distributed Transaction & Penerapan Karakteristik ACID Menggunakan PostgreSQL**

Panduan ini berisi petunjuk lengkap beserta **sintaks SQL siap pakai (copy-paste)** untuk antarmuka **pgAdmin 4** (maupun CLI **psql**), mulai dari pembuatan basis data hingga tahapan akhir praktikum Bagian F, serta panduan pengerjaan tugas mandiri dan pertanyaan analisis.

---

## 1. Persiapan Lingkungan Kerja

Layanan Docker telah aktif dan siap digunakan:

* **Akses pgAdmin 4:**
  * Buka di browser: [http://localhost:8080](http://localhost:8080)
  * **Email Login:** `admin@admin.com`
  * **Password Login:** `admin`
* **Menghubungkan Server di pgAdmin 4 (jika belum didaftarkan):**
  1. Klik kanan pada menu **Servers** di panel sebelah kiri $\rightarrow$ **Register** $\rightarrow$ **Server...**
  2. Tab **General** $\rightarrow$ **Name:** `Postgres Local`
  3. Tab **Connection**:
     * **Host name/address:** `postgres` *(nama service container)*
     * **Port:** `5432`
     * **Maintenance database:** `postgres`
     * **Username:** `postgres`
     * **Password:** `postgres` (centang *Save password*)
  4. Klik **Save**.
* **Akses Cepat Terminal (Opsional / psql):**
  * Anda juga dapat membuka terminal dan menjalankan `./connect-psql.sh`.

> [!IMPORTANT]
> **Dokumentasi Tangkapan Layar (Screenshot):**
> Ambil tangkapan layar pada setiap tahapan eksekusi dan hasil kueri untuk dimasukkan ke dalam laporan praktikum sesuai rubrik penilaian.

---

## 2. Langkah-Langkah Praktikum Bagian F (Sintaks Siap Pakai)

### Tahap 0: Membuat Database
> **Petunjuk di pgAdmin:** 
> 1. Klik kanan database bawaan `postgres` $\rightarrow$ pilih **Query Tool**.
> 2. Salin dan jalankan kueri berikut:

```sql
CREATE DATABASE db_distributed_transaction;
```

> **Langkah Selanjutnya:**
> 1. Klik kanan pada nama server `Postgres Local` di panel kiri $\rightarrow$ pilih **Refresh**.
> 2. Buka folder **Databases**, klik kanan pada `db_distributed_transaction` $\rightarrow$ pilih **Query Tool**.
> 3. Seluruh tahapan Praktik 1 s.d. 7 di bawah ini dijalankan di dalam **Query Tool database `db_distributed_transaction`**.

---

### Praktik 1 – Membuat Tabel Mahasiswa dan Pembayaran
**Tujuan:** Menyiapkan struktur basis data simulasi transaksi akademik dan keuangan.

Salin dan jalankan kueri berikut:

```sql
-- 1. Membuat Tabel Mahasiswa (Domain Akademik)
CREATE TABLE mahasiswa (
    id_mahasiswa VARCHAR(10) PRIMARY KEY,
    nama VARCHAR(100) NOT NULL,
    status_registrasi VARCHAR(20) NOT NULL
);

-- 2. Membuat Tabel Pembayaran (Domain Keuangan)
CREATE TABLE pembayaran (
    id_pembayaran SERIAL PRIMARY KEY,
    id_mahasiswa VARCHAR(10) NOT NULL,
    jumlah NUMERIC(12,2) NOT NULL,
    tanggal_bayar DATE NOT NULL,
    CONSTRAINT fk_pembayaran_mahasiswa
        FOREIGN KEY (id_mahasiswa)
        REFERENCES mahasiswa(id_mahasiswa)
);
```

* **Verifikasi:** Periksa struktur tabel pada panel *Object Explorer* (`Schemas` $\rightarrow$ `public` $\rightarrow$ `Tables`) atau jalankan perintah `\d` jika menggunakan terminal psql.
* 📸 *Ambil screenshot struktur tabel sebagai bukti Praktik 1.*

---

### Praktik 2 – Memasukkan Data Awal
**Tujuan:** Menyediakan data acuan awal mahasiswa dengan status `Belum Bayar`.

Salin dan jalankan kueri berikut:

```sql
-- Memasukkan 3 data mahasiswa awal
INSERT INTO mahasiswa
    (id_mahasiswa, nama, status_registrasi)
VALUES
    ('M001', 'Andi', 'Belum Bayar'),
    ('M002', 'Budi', 'Belum Bayar'),
    ('M003', 'Citra', 'Belum Bayar');

-- Memeriksa data yang berhasil disimpan
SELECT * FROM mahasiswa;
```

* **Hasil yang Diharapkan:** Ditampilkan 3 baris mahasiswa (Andi, Budi, Citra) dengan status registrasi `'Belum Bayar'`.
* 📸 *Ambil screenshot hasil SELECT data awal.*

---

### Praktik 3 – Menguji Atomicity dengan COMMIT
**Tujuan & Skenario:** Menguji sifat *all-or-nothing*. Andi (`M001`) membayar biaya kuliah Rp2.500.000. Kedua operasi (`INSERT` pembayaran dan `UPDATE` status mahasiswa) dijalankan dalam satu blok transaksi.

Salin dan jalankan kueri berikut:

```sql
BEGIN;

INSERT INTO pembayaran
    (id_mahasiswa, jumlah, tanggal_bayar)
VALUES
    ('M001', 2500000, CURRENT_DATE);

UPDATE mahasiswa
SET status_registrasi = 'Sudah Bayar'
WHERE id_mahasiswa = 'M001';

COMMIT;

-- Verifikasi hasil transaksi:
SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M001';
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M001';
```

* **Analisis & Hasil:** Perintah `COMMIT` menyimpan seluruh perubahan secara permanen dan atomik. Status registrasi Andi berubah menjadi `'Sudah Bayar'` dan data pembayarannya tercatat.
* 📸 *Ambil screenshot kueri transaksi dan hasil verifikasi SELECT.*

---

### Praktik 4 – Menguji Atomicity dengan ROLLBACK
**Tujuan & Skenario:** Menguji pembatalan transaksi. Budi (`M002`) hendak membayar, tetapi sebelum transaksi disimpan permanen dilakukan pembatalan.

Salin dan jalankan kueri berikut:

```sql
BEGIN;

INSERT INTO pembayaran
    (id_mahasiswa, jumlah, tanggal_bayar)
VALUES
    ('M002', 2500000, CURRENT_DATE);

UPDATE mahasiswa
SET status_registrasi = 'Sudah Bayar'
WHERE id_mahasiswa = 'M002';

ROLLBACK;

-- Verifikasi hasil pembatalan:
SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M002';
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M002';
```

* **Analisis & Hasil:** Perintah `ROLLBACK` membatalkan seluruh operasi dalam blok transaksi. Status registrasi Budi tetap `'Belum Bayar'` dan tidak ada catatan pembayaran yang tersimpan untuk Budi.
* 📸 *Ambil screenshot kueri ROLLBACK dan hasil verifikasi.*

---

### Praktik 5 – Menguji Consistency dengan CHECK Constraint
**Tujuan & Skenario:** Menjaga integritas data agar sistem menolak nominal pembayaran nol atau negatif.

Salin dan jalankan kueri berikut secara berurutan:

```sql
-- Langkah 5.1: Tambahkan aturan CHECK pada tabel pembayaran
ALTER TABLE pembayaran
ADD CONSTRAINT cek_jumlah_pembayaran
CHECK (jumlah > 0);

-- Langkah 5.2: Uji transaksi dengan nominal negatif (-100000)
BEGIN;

INSERT INTO pembayaran
    (id_mahasiswa, jumlah, tanggal_bayar)
VALUES
    ('M003', -100000, CURRENT_DATE);

COMMIT;
```

> [!NOTE]
> Kueri di atas sengaja memicu error dari PostgreSQL:
> `ERROR: new row for relation "pembayaran" violates check constraint "cek_jumlah_pembayaran"`
> Karena terjadi error, transaksi masuk ke dalam status *aborted*.

Jalankan kueri pemulihan sesi berikut:

```sql
-- Langkah 5.3: Pulihkan sesi yang aborted
ROLLBACK;

-- Langkah 5.4: Verifikasi bahwa data tidak masuk ke database
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M003';
```

* **Analisis & Hasil:** Aturan `CHECK` menjamin prinsip *Consistency* dengan memastikan bahwa hanya transaksi yang mematuhi aturan bisnis yang boleh disimpan.
* 📸 *Ambil screenshot pesan error PostgreSQL dan hasil verifikasi.*

---

### Praktik 6 – Mengamati Isolation dengan Dua Sesi
**Tujuan:** Mengamati pengaturan visibilitas data transaksi konkuren pada tingkat isolasi default PostgreSQL (*READ COMMITTED*).

> **Persiapan di pgAdmin:**
> Buka **dua jendela/tab Query Tool terpisah** pada database `db_distributed_transaction`.
> Beri tanda tab pertama sebagai **Sesi 1** dan tab kedua sebagai **Sesi 2**.

1. **Jalankan di Tab Sesi 1 (Query Tool 1):**
   ```sql
   BEGIN;

   UPDATE mahasiswa
   SET status_registrasi = 'Sudah Bayar'
   WHERE id_mahasiswa = 'M003';

   -- PENTING: JANGAN jalankan COMMIT dahulu! Biarkan transaksi tetap aktif.
   ```

2. **Beralih ke Tab Sesi 2 (Query Tool 2) dan Jalankan:**
   ```sql
   SELECT id_mahasiswa, nama, status_registrasi
   FROM mahasiswa
   WHERE id_mahasiswa = 'M003';
   ```
   * **Pengamatan:** Status Citra (`M003`) masih terbaca `'Belum Bayar'`. PostgreSQL mencegah fenomena *Dirty Read*. Sesi 2 hanya membaca data yang sudah sah di-commit sebelumnya.

3. **Kembali ke Tab Sesi 1 (Query Tool 1) dan Jalankan:**
   ```sql
   COMMIT;
   ```

4. **Kembali lagi ke Tab Sesi 2 (Query Tool 2) dan Jalankan Kembali:**
   ```sql
   SELECT id_mahasiswa, nama, status_registrasi
   FROM mahasiswa
   WHERE id_mahasiswa = 'M003';
   ```
   * **Pengamatan:** Status Citra kini telah terbarukan menjadi `'Sudah Bayar'`.
* 📸 *Ambil screenshot tampilan Sesi 1 dan Sesi 2 sebelum COMMIT dan sesudah COMMIT.*

---

### Praktik 7 – Mengamati Durability
**Tujuan:** Menguji bahwa data yang telah di-commit tetap persisten meskipun koneksi terputus dan dibuka kembali.

1. **Jalankan Transaksi dan Simpan:**
   ```sql
   BEGIN;

   INSERT INTO pembayaran
       (id_mahasiswa, jumlah, tanggal_bayar)
   VALUES
       ('M001', 500000, CURRENT_DATE);

   COMMIT;
   ```

2. **Uji Pemutusan Koneksi:**
   * Tutup tab *Query Tool* pgAdmin Anda saat ini.
   * Buka tab *Query Tool* baru pada database `db_distributed_transaction`.
3. **Verifikasi Persistensi Data:**
   ```sql
   SELECT *
   FROM pembayaran
   WHERE id_mahasiswa = 'M001'
   ORDER BY id_pembayaran;
   ```
   * **Pengamatan:** Data pembayaran kedua Andi (Rp500.000) beserta pembayaran sebelumnya tetap tersimpan utuh di storage disk.
* 📸 *Ambil screenshot hasil kueri setelah koneksi dibuka kembali.*

---

## 3. Langkah-Langkah Menjalankan Tugas Praktikum Mandiri (Bagian H)

Bagian ini memuat sintaks SQL siap pakai (*copy-paste*), skenario eksekusi, serta analisis untuk menyelesaikan seluruh tugas mandiri pada modul.

---

### Tugas Mandiri 1: Menambahkan Mahasiswa Baru M004
**Skenario:** Mendaftarkan data mahasiswa baru dengan ID `M004`, nama `Dewi`, dan status awal `Belum Bayar`.

Salin dan jalankan kueri berikut pada Query Tool:

```sql
-- 1. Input data mahasiswa M004
INSERT INTO mahasiswa (id_mahasiswa, nama, status_registrasi)
VALUES ('M004', 'Dewi', 'Belum Bayar');

-- 2. Verifikasi data tersimpan
SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M004';
```

* **Hasil yang Diharapkan:** Tampil 1 baris data dengan ID `M004`, nama `Dewi`, dan status registrasi `Belum Bayar`.
* 📸 *Ambil screenshot hasil SELECT data mahasiswa M004 sebagai bukti Tugas 1.*

---

### Tugas Mandiri 2: Transaksi Pembayaran M004 dengan COMMIT
**Skenario:** Mahasiswa M004 membayar uang kuliah sebesar Rp3.000.000. Sistem mencatat transaksi pada tabel pembayaran dan secara bersamaan memperbarui status registrasi mahasiswa menjadi `'Sudah Bayar'` dalam satu transaksi atomik.

Salin dan jalankan kueri berikut:

```sql
BEGIN;

-- Catat transaksi pembayaran Rp3.000.000 untuk M004
INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M004', 3000000, CURRENT_DATE);

-- Perbarui status registrasi menjadi 'Sudah Bayar'
UPDATE mahasiswa
SET status_registrasi = 'Sudah Bayar'
WHERE id_mahasiswa = 'M004';

-- Simpan seluruh operasi secara permanen
COMMIT;

-- Verifikasi hasil eksekusi:
SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M004';
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M004';
```

* **Hasil yang Diharapkan:** 
  * Data mahasiswa `M004` memiliki status `Sudah Bayar`.
  * Tabel pembayaran memiliki baris baru untuk `M004` senilai `3000000.00`.
* 📸 *Ambil screenshot transaksi COMMIT dan tabel hasil verifikasi sebagai bukti Tugas 2.*

---

### Tugas Mandiri 3: Skenario Transaksi M002 dengan ROLLBACK
**Skenario:** Mensimulasikan pembatalan transaksi pada mahasiswa Budi (`M002`). Transaksi mencoba mencatat pembayaran Rp3.000.000 dan mengubah status menjadi `'Sudah Bayar'`, namun kemudian dibatalkan dengan `ROLLBACK`.

Salin dan jalankan kueri berikut:

```sql
BEGIN;

-- Percobaan pencatatan pembayaran M002
INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M002', 3000000, CURRENT_DATE);

-- Percobaan pembaruan status M002
UPDATE mahasiswa
SET status_registrasi = 'Sudah Bayar'
WHERE id_mahasiswa = 'M002';

-- Batalkan transaksi sebelum tersimpan permanen
ROLLBACK;

-- Verifikasi hasil pembatalan:
SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M002';
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M002';
```

* **Hasil yang Diharapkan:** 
  * Status Budi (`M002`) tetap tidak berubah, yaitu `'Belum Bayar'`.
  * Tidak ada catatan pembayaran baru yang tersimpan untuk Budi.
* 📸 *Ambil screenshot eksekusi ROLLBACK dan hasil verifikasi sebagai bukti Tugas 3.*

---

### Tugas Mandiri 4: Menguji CHECK Constraint dengan Nilai Negatif
**Skenario:** Menguji keandalan batasan integritas (`cek_jumlah_pembayaran`) dalam menolak masukan nilai pembayaran yang tidak valid (negatif).

Salin dan jalankan kueri berikut:

```sql
BEGIN;

-- Mencoba memasukkan nominal pembayaran tidak sah (-500000)
INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M004', -500000, CURRENT_DATE);

COMMIT;
```

> [!NOTE]
> **Pesan Galat (Error) yang Ditampilkan PostgreSQL:**
> ```text
> ERROR:  new row for relation "pembayaran" violates check constraint "cek_jumlah_pembayaran"
> DETAIL:  Failing row contains (..., M004, -500000.00, 2026-...).
> ```
> Karena error ini, transaksi PostgreSQL berada dalam status *aborted*.

Jalankan kueri pemulihan sesi berikut:

```sql
-- Pulihkan status sesi kueri
ROLLBACK;

-- Verifikasi bahwa data bernilai negatif tidak pernah masuk ke database
SELECT * FROM pembayaran WHERE jumlah < 0;
```

* **Hasil yang Diharapkan:** Query SELECT mengembalikan 0 baris (*empty result*), membuktikan integritas basis data terjaga.
* 📸 *Ambil screenshot pesan error constraint violation dan hasil SELECT sebagai bukti Tugas 4.*

---

### Tugas Mandiri 5: Pengamatan Isolation Dua Sesi (Sebelum & Sesudah COMMIT)
**Skenario:** Mengamati bagaimana PostgreSQL dengan tingkat isolasi default (*READ COMMITTED*) mengisolasi transaksi yang sedang berlangsung pada mahasiswa `M004` agar sesi lain tidak membaca data kotor (*Dirty Read*).

> **Persiapan di pgAdmin:** Buka **dua tab Query Tool terpisah** pada database `db_distributed_transaction`.

1. **Jalankan di Tab Sesi 1 (Query Tool 1):**
   ```sql
   BEGIN;

   -- Ubah status M004 menjadi status peninjauan
   UPDATE mahasiswa
   SET status_registrasi = 'Sedang Diproses'
   WHERE id_mahasiswa = 'M004';

   -- PENTING: JANGAN jalankan COMMIT terlebih dahulu!
   ```

2. **Beralih ke Tab Sesi 2 (Query Tool 2) dan Jalankan:**
   ```sql
   SELECT id_mahasiswa, nama, status_registrasi
   FROM mahasiswa
   WHERE id_mahasiswa = 'M004';
   ```
   * **Pengamatan Sebelum COMMIT:** Status `M004` masih terlihat sebagai `'Sudah Bayar'` (nilai ter-commit sebelumnya). Sesi 2 **tidak** melihat nilai `'Sedang Diproses'` yang belum sah di-commit oleh Sesi 1.
   * 📸 *Ambil screenshot kondisi Sesi 2 SEBELUM COMMIT.*

3. **Kembali ke Tab Sesi 1 (Query Tool 1) dan Sahkan:**
   ```sql
   COMMIT;
   ```

4. **Kembali ke Tab Sesi 2 (Query Tool 2) dan Periksa Ulang:**
   ```sql
   SELECT id_mahasiswa, nama, status_registrasi
   FROM mahasiswa
   WHERE id_mahasiswa = 'M004';
   ```
   * **Pengamatan Sesudah COMMIT:** Status `M004` sekarang berubah menjadi `'Sedang Diproses'`.
   * 📸 *Ambil screenshot kondisi Sesi 2 SESUDAH COMMIT.*

---

### Tugas Mandiri 6: Uraian Analisis Transaksi Terdistribusi 2 Server
**Pertanyaan Modul:** *Tuliskan penjelasan singkat bagaimana kasus pembayaran universitas dapat dikembangkan menjadi transaksi terdistribusi yang melibatkan dua server.*

**Uraian Jawaban Analisis untuk Laporan:**

1. **Arsitektur Dua Server:**
   * **Server 1 (Node Akademik):** Mengelola tabel `mahasiswa` (informasi biodata, KRS, dan kolom `status_registrasi`).
   * **Server 2 (Node Keuangan):** Mengelola tabel `pembayaran` (rekening tujuan, nominal, tanggal, dan bukti transaksi).

2. **Masalah & Risiko Kegagalan (*Partial Failure*):**
   * Pada sistem terpusat satu database, sifat ACID dijamin secara lokal oleh DBMS.
   * Namun, jika dipisah menjadi 2 server yang terhubung jaringan (*network*):
     * Apabila Server Keuangan berhasil mendebit saldo atau mencatat pembayaran (`COMMIT` lokal), tetapi jaringan ke Server Akademik terputus atau Server Akademik mengalami *crash* sebelum status registrasi diubah menjadi `'Sudah Bayar'`, maka terjadi **inkonsistensi data serius**.
     * Mahasiswa telah kehilangan uang/membayar, tetapi sistem akademik masih mencatat statusnya sebagai `'Belum Bayar'`.

3. **Solusi dengan Protokol Two-Phase Commit (2PC):**
   Untuk menjamin sifat *Atomicity* dan *Consistency* lintas server jaringan, diperlukan peran sebuah **Transaction Coordinator** dengan mekanisme dua fase:
   * **Fase 1 (Prepare Phase):**
     * Koordinator mengirim pesan `PREPARE` ke Server Keuangan dan Server Akademik.
     * Masing-masing server menjalankan kueri di tingkat lokal, mengunci baris data (*row lock*), menulis perubahan ke log transaksi (*write-ahead log / redo log*), lalu membalas ke Koordinator: `VOTE_COMMIT` (siap) atau `VOTE_ABORT` (gagal/ada kendala).
   * **Fase 2 (Commit / Abort Phase):**
     * **Skenario Sukses:** Jika **kedua server** serentak membalas `VOTE_COMMIT`, Koordinator mengirim perintah `GLOBAL_COMMIT`. Kedua server menyelesaikan transaksi secara permanen dan merilis *lock*.
     * **Skenario Kegagalan:** Jika salah satu server gagal, mengalami *timeout*, atau membalas `VOTE_ABORT`, Koordinator langsung mengirim perintah `GLOBAL_ABORT` ke semua server. Server yang sempat siap akan melakukan *rollback* lokal, sehingga data kembali konsisten (*all-or-nothing*).

---

### Ringkasan Script Copy-Paste Cepat Bagian H (Untuk pgAdmin)
Jika Anda ingin menyalin kueri Tugas 1 s.d. 4 sekaligus ke Query Tool pgAdmin, gunakan blok di bawah ini:

```sql
-- ==============================================================================
-- TUGAS MANDIRI 1: Input Mahasiswa Baru M004
-- ==============================================================================
INSERT INTO mahasiswa (id_mahasiswa, nama, status_registrasi)
VALUES ('M004', 'Dewi', 'Belum Bayar');

SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M004';


-- ==============================================================================
-- TUGAS MANDIRI 2: Transaksi Pembayaran M004 dengan COMMIT
-- ==============================================================================
BEGIN;

INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M004', 3000000, CURRENT_DATE);

UPDATE mahasiswa
SET status_registrasi = 'Sudah Bayar'
WHERE id_mahasiswa = 'M004';

COMMIT;

SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M004';
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M004';


-- ==============================================================================
-- TUGAS MANDIRI 3: Skenario Transaksi M002 dengan ROLLBACK
-- ==============================================================================
BEGIN;

INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M002', 3000000, CURRENT_DATE);

UPDATE mahasiswa
SET status_registrasi = 'Sudah Bayar'
WHERE id_mahasiswa = 'M002';

ROLLBACK;

SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M002';
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M002';


-- ==============================================================================
-- TUGAS MANDIRI 4: Uji CHECK Constraint Nilai Negatif
-- ==============================================================================
BEGIN;

INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M004', -500000, CURRENT_DATE);

COMMIT; -- Memicu error constraint

ROLLBACK; -- Pemulihan transaksi aborted

SELECT * FROM pembayaran WHERE jumlah < 0;
```

---

## 4. Pertanyaan Analisis dan Diskusi (Bagian I)

Jawablah pertanyaan berikut untuk laporan praktikum:
1. Apa perbedaan transaksi lokal (*local transaction*) dan transaksi terdistribusi (*distributed transaction*)?
2. Mengapa proses pencatatan pembayaran dan perubahan status registrasi perlu dijaga konsistensinya?
3. Apa perbedaan dampak `COMMIT` dan `ROLLBACK` terhadap data?
4. Bagaimana `CHECK constraint` membantu menerapkan prinsip *Consistency*?
5. Apa yang diamati pada Sesi 2 ketika Sesi 1 belum melakukan `COMMIT`?
6. Mengapa transaksi yang melibatkan beberapa server lebih kompleks daripada transaksi pada satu server?
7. Jelaskan secara ringkas tahapan *Prepare* dan *Commit/Abort* pada *Two-Phase Commit* (2PC).

---

## 5. Format Laporan & Rubrik Penilaian

* **Susunan Laporan (PDF):**
  1. Halaman judul (Nama, NIM, Kelas, Mata Kuliah, Tanggal Praktikum).
  2. Tujuan praktikum.
  3. Lingkungan perangkat yang digunakan & versi PostgreSQL (PostgreSQL 16 Alpine via Docker).
  4. Langkah kerja dan script SQL yang dijalankan.
  5. Screenshot hasil setiap praktik (COMMIT, ROLLBACK, CHECK, Isolation, Durability).
  6. Jawaban tugas mandiri dan pertanyaan analisis.
  7. Kesimpulan.
* **Bobot Penilaian:**
  * Persiapan database: 15%
  * Ketepatan SQL: 25%
  * Pengujian ACID: 30%
  * Analisis & Pemahaman 2PC: 20%
  * Dokumentasi & Kerapian: 10%
