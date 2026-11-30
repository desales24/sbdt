# LAPORAN PRAKTIKUM SISTEM BASIS DATA TERDISTRIBUSI
## MODUL PERTEMUAN 8: DISTRIBUTED TRANSACTION & PENERAPAN ACID MENGGUNAKAN POSTGRESQL

> **Identitas Mahasiswa:**
> * **Nama:** Fransiskus Desales
> * **NIM:** [Masukkan NIM Anda]
> * **Kelas:** [Masukkan Kelas Anda]
> * **Mata Kuliah:** Sistem Basis Data Terdistribusi (3 SKS)
> * **Dosen Pengampu:** Ranny Meilisa, S.Kom., M.Pd.T.
> * **Tanggal Praktikum:** 23 November 2026

---

## 1. BAGIAN F: LANGKAH KERJA DAN DOKUMENTASI PRAKTIK

### &nbsp;&nbsp;&nbsp;&nbsp;Praktik 1 – Pembuatan Database dan Tabel

	Langkah & Penjelasan:
	Membuka Query Tool pada database bawaan postgres, membuat database latihan db_distributed_transaction, kemudian merancang skema tabel mahasiswa (domain akademik) dan tabel pembayaran (domain keuangan) dengan relasi Foreign Key.

	Script SQL:
```sql
-- 1. Membuat Database Latihan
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
);
```

	Dokumentasi Hasil:
	* **Registrasi Server pgAdmin:**
	  ![Pembuatan Server](dokumentasi_praktikum_f/pembuatan%20server.png)
	  *Gambar 1.1: Registrasi server pgAdmin terhubung ke container PostgreSQL.*

	* **Pembuatan Database:**
	  ![Membuat Database](dokumentasi_praktikum_f/membuat%20database.png)
	  *Gambar 1.2: Eksekusi DDL `CREATE DATABASE db_distributed_transaction;`.*

	* **Pembuatan Tabel:**
	  ![Membuat Tabel](dokumentasi_praktikum_f/Membuat%20Tabel%20Mahasiswa%20dan%20Pembayaran.png)
	  *Gambar 1.3: Pembuatan tabel mahasiswa dan pembayaran beserta constraint FK.*

---

### &nbsp;&nbsp;&nbsp;&nbsp;Praktik 2 – Memasukkan Data Awal Mahasiswa

	Langkah & Penjelasan:
	Memasukkan 3 data awal mahasiswa (Andi, Budi, dan Citra) dengan status awal registrasi 'Belum Bayar'.

	Script SQL:
```sql
INSERT INTO mahasiswa (id_mahasiswa, nama, status_registrasi)
VALUES
    ('M001', 'Andi', 'Belum Bayar'),
    ('M002', 'Budi', 'Belum Bayar'),
    ('M003', 'Citra', 'Belum Bayar');

SELECT * FROM mahasiswa;
```

	Dokumentasi Hasil:
	![Memasukkan Data Awal](dokumentasi_praktikum_f/Memasukkan%20Data%20Awal.png)
	*Gambar 1.4: Tiga data awal mahasiswa berhasil diinput dengan status registrasi Belum Bayar.*

---

### &nbsp;&nbsp;&nbsp;&nbsp;Praktik 3 – Menguji Atomicity dengan COMMIT

	Langkah & Penjelasan:
	Skenario pembayaran kuliah Andi (M001) sebesar Rp2.500.000. Operasi INSERT pembayaran dan UPDATE status registrasi dikemas dalam satu transaksi atomik. Perintah COMMIT mengesahkan seluruh operasi secara permanen (all-or-nothing terpenuhi).

	Script SQL:
```sql
BEGIN;

INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M001', 2500000, CURRENT_DATE);

UPDATE mahasiswa
SET status_registrasi = 'Sudah Bayar'
WHERE id_mahasiswa = 'M001';

COMMIT;

-- Verifikasi hasil:
SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M001';
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M001';
```

	Dokumentasi Hasil:
	![Atomicity COMMIT](dokumentasi_praktikum_f/Menguji%20Atomicity%20dengan%20COMMIT.png)
	*Gambar 1.5: Transaksi COMMIT berhasil, status Andi menjadi Sudah Bayar dan pembayaran tercatat.*

---

### &nbsp;&nbsp;&nbsp;&nbsp;Praktik 4 – Menguji Atomicity dengan ROLLBACK

	Langkah & Penjelasan:
	Skenario pembatalan transaksi pembayaran Budi (M002). Transaksi dibatalkan dengan ROLLBACK. Seluruh modifikasi dibatalkan, status Budi tetap 'Belum Bayar' dan tidak ada pembayaran parsial yang tertinggal.

	Script SQL:
```sql
BEGIN;

INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M002', 2500000, CURRENT_DATE);

UPDATE mahasiswa
SET status_registrasi = 'Sudah Bayar'
WHERE id_mahasiswa = 'M002';

ROLLBACK;

-- Verifikasi hasil:
SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M002';
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M002';
```

	Dokumentasi Hasil:
	![Atomicity ROLLBACK](dokumentasi_praktikum_f/Menguji%20Atomicity%20dengan%20ROLLBACK.png)
	*Gambar 1.6: Transaksi ROLLBACK berhasil, status Budi tetap Belum Bayar dan tidak ada data pembayaran tersimpan.*

---

### &nbsp;&nbsp;&nbsp;&nbsp;Praktik 5 – Menguji Consistency dengan CHECK Constraint

	Langkah & Penjelasan:
	Menambahkan batasan aturan bisnis CHECK (jumlah > 0). Saat dicoba memasukkan nilai negatif (-100000), transaksi ditolak oleh PostgreSQL (constraint violation) dan sesi dipulihkan dengan ROLLBACK.

	Script SQL:
```sql
-- 1. Tambahkan constraint
ALTER TABLE pembayaran
ADD CONSTRAINT cek_jumlah_pembayaran
CHECK (jumlah > 0);

-- 2. Uji transaksi bernilai negatif (memicu error)
BEGIN;
INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M003', -100000, CURRENT_DATE);
COMMIT;

-- 3. Pemulihan sesi aborted
ROLLBACK;
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M003';
```

	Dokumentasi Hasil:
	* **Penolakan Transaksi Negatif:**
	  ![CHECK Constraint Tahap 1](dokumentasi_praktikum_f/Menguji%20Consistency%20dengan%20CHECK%20Constraint%20tahap%201.png)
	  *Gambar 1.7: PostgreSQL menolak INSERT nominal negatif dengan pesan error check constraint violation.*

	* **Pemulihan Transaksi dengan ROLLBACK:**
	  ![CHECK Constraint Tahap 2](dokumentasi_praktikum_f/Menguji%20Consistency%20dengan%20CHECK%20Constraint%20tahap%202.png)
	  *Gambar 1.8: Pemulihan transaksi aborted dengan ROLLBACK dan verifikasi data tidak tersimpan.*

---

### &nbsp;&nbsp;&nbsp;&nbsp;Praktik 6 – Mengamati Isolation dengan Dua Sesi Koneksi

	Langkah & Penjelasan:
	Pengamatan isolasi konkuren pada level READ COMMITTED menggunakan dua tab Query Tool terpisah.
	1. Sesi 1: Memulai transaksi dan mengubah status Citra (M003) menjadi 'Sudah Bayar', namun belum di-commit.
	2. Sesi 2: Membaca data mahasiswa M003. Hasilnya masih 'Belum Bayar' (Dirty Read dicegah).
	3. Sesi 1: Menjalankan COMMIT.
	4. Sesi 2: Membaca ulang data M003. Hasilnya kini telah terbarui menjadi 'Sudah Bayar'.

	Script SQL:
```sql
-- [Sesi 1]
BEGIN;
UPDATE mahasiswa SET status_registrasi = 'Sudah Bayar' WHERE id_mahasiswa = 'M003';

-- [Sesi 2 - Sebelum Commit]
SELECT id_mahasiswa, nama, status_registrasi FROM mahasiswa WHERE id_mahasiswa = 'M003';

-- [Sesi 1]
COMMIT;

-- [Sesi 2 - Sesudah Commit]
SELECT id_mahasiswa, nama, status_registrasi FROM mahasiswa WHERE id_mahasiswa = 'M003';
```

	Dokumentasi Hasil:
	* **Tahap 1 (Sesi 1 UPDATE tanpa commit):**
	  ![Isolasi Tahap 1](dokumentasi_praktikum_f/Mengamati%20Isolation%20dengan%20Dua%20Sesi%20tahap%201.png)
	  *Gambar 1.9: Sesi 1 melakukan UPDATE status M003 tanpa COMMIT.*

	* **Tahap 2 (Sesi 2 Membaca Sebelum Commit):**
	  ![Isolasi Tahap 2](dokumentasi_praktikum_f/Mengamati%20Isolation%20dengan%20Dua%20Sesi%20tahap%202.png)
	  *Gambar 1.10: Sesi 2 membaca data lama (Belum Bayar) — pencegahan Dirty Read terbukti.*

	* **Tahap 3 (Sesi 1 COMMIT):**
	  ![Isolasi Tahap 3](dokumentasi_praktikum_f/Mengamati%20Isolation%20dengan%20Dua%20Sesi%20tahap%203.png)
	  *Gambar 1.11: Sesi 1 mengesahkan perubahan dengan COMMIT.*

	* **Tahap 4 (Sesi 2 Membaca Sesudah Commit):**
	  ![Isolasi Tahap 4](dokumentasi_praktikum_f/Mengamati%20Isolation%20dengan%20Dua%20Sesi%20tahap%204.png)
	  *Gambar 1.12: Sesi 2 membaca data baru yang sudah sah (Sudah Bayar).*

---

### &nbsp;&nbsp;&nbsp;&nbsp;Praktik 7 – Mengamati Durability

	Langkah & Penjelasan:
	Transaksi pembayaran kedua Andi (M001) sebesar Rp500.000 disahkan dengan COMMIT. Tab koneksi ditutup sepenuhnya. Setelah koneksi baru dibuka, data tetap persisten tersimpan di media penyimpanan sekunder.

	Script SQL:
```sql
BEGIN;
INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M001', 500000, CURRENT_DATE);
COMMIT;

-- Koneksi diputus, lalu dibuka kembali:
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M001' ORDER BY id_pembayaran;
```

	Dokumentasi Hasil:
	* **Tahap 1 (COMMIT Pembayaran):**
	  ![Durability Tahap 1](dokumentasi_praktikum_f/Mengamati%20Durability%20tahap%201.png)
	  *Gambar 1.13: Transaksi pembayaran Rp500.000 berhasil di-commit.*

	* **Tahap 2 (Pemutusan Koneksi):**
	  ![Durability Tahap 2](dokumentasi_praktikum_f/Mengamati%20Durability%20tahap%202.png)
	  *Gambar 1.14: Tab Query Tool ditutup.*

	* **Tahap 3 (Verifikasi Sesi Baru):**
	  ![Durability Tahap 3](dokumentasi_praktikum_f/Mengamati%20Durability%20tahap%203.png)
	  *Gambar 1.15: Sesi baru membaca seluruh data pembayaran Andi yang tetap persisten.*

---

## 2. BAGIAN H: PENYELESAIAN TUGAS PRAKTIKUM MANDIRI

### &nbsp;&nbsp;&nbsp;&nbsp;Tugas 1: Menambahkan Mahasiswa Baru M004

	Soal:
	Tambahkan satu mahasiswa baru dengan ID M004 dan status Belum Bayar.

	Script SQL:
```sql
INSERT INTO mahasiswa (id_mahasiswa, nama, status_registrasi)
VALUES ('M004', 'Dewi', 'Belum Bayar');

SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M004';
```

	Dokumentasi Hasil:
	![Tugas 1](dokumentasi_praktikum_h/Menambahkan%20Mahasiswa%20Baru%20(M004).png)
	*Gambar 2.1: Input data mahasiswa M004 Dewi dengan status Belum Bayar.*

---

### &nbsp;&nbsp;&nbsp;&nbsp;Tugas 2: Transaksi Pembayaran M004 dengan COMMIT

	Soal:
	Buat transaksi pembayaran M004 sebesar Rp3.000.000 dan ubah status registrasinya menjadi Sudah Bayar. Akhiri transaksi dengan COMMIT.

	Script SQL:
```sql
BEGIN;

INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M004', 3000000, CURRENT_DATE);

UPDATE mahasiswa
SET status_registrasi = 'Sudah Bayar'
WHERE id_mahasiswa = 'M004';

COMMIT;

SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M004';
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M004';
```

	Dokumentasi Hasil:
	![Tugas 2](dokumentasi_praktikum_h/Transaksi%20Pembayaran%20M004%20dengan%20COMMIT.png)
	*Gambar 2.2: Transaksi COMMIT pembayaran M004 Rp3.000.000 dan update status registrasi.*

---

### &nbsp;&nbsp;&nbsp;&nbsp;Tugas 3: Skenario Transaksi M002 dengan ROLLBACK

	Soal:
	Buat skenario transaksi untuk M002 yang berisi INSERT pembayaran dan UPDATE status, kemudian batalkan dengan ROLLBACK.

	Script SQL:
```sql
BEGIN;

INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M002', 3000000, CURRENT_DATE);

UPDATE mahasiswa
SET status_registrasi = 'Sudah Bayar'
WHERE id_mahasiswa = 'M002';

ROLLBACK;

SELECT * FROM mahasiswa WHERE id_mahasiswa = 'M002';
SELECT * FROM pembayaran WHERE id_mahasiswa = 'M002';
```

	Dokumentasi Hasil:
	![Tugas 3](dokumentasi_praktikum_h/Skenario%20Transaksi%20M002%20dengan%20ROLLBACK.png)
	*Gambar 2.3: Pembatalan transaksi M002 dengan ROLLBACK; status Budi tetap Belum Bayar.*

---

### &nbsp;&nbsp;&nbsp;&nbsp;Tugas 4: Pengujian CHECK Constraint Nilai Negatif

	Soal:
	Uji CHECK constraint dengan memasukkan jumlah pembayaran negatif. Sertakan pesan error yang diperoleh.

	Script SQL:
```sql
-- Tahap 1: Eksekusi yang memicu pelanggaran constraint
BEGIN;
INSERT INTO pembayaran (id_mahasiswa, jumlah, tanggal_bayar)
VALUES ('M004', -500000, CURRENT_DATE);
COMMIT;

-- Tahap 2: Pemulihan transaksi
ROLLBACK;
SELECT * FROM pembayaran WHERE jumlah < 0;
```

	Pesan Error PostgreSQL yang Diperoleh:
	ERROR: new row for relation "pembayaran" violates check constraint "cek_jumlah_pembayaran"
	DETAIL: Failing row contains (..., M004, -500000.00, 2026-...).

	Dokumentasi Hasil:
	* **Tahap 1 (Error Penolakan Constraint):**
	  ![Tugas 4 Tahap 1](dokumentasi_praktikum_h/Menguji%20CHECK%20Constraint%20dengan%20Nilai%20Negatif%20tahap%201.png)
	  *Gambar 2.4: Pesan galat check constraint violation saat memasukkan nominal negatif.*

	* **Tahap 2 (Pemulihan dengan ROLLBACK):**
	  ![Tugas 4 Tahap 2](dokumentasi_praktikum_h/Menguji%20CHECK%20Constraint%20dengan%20Nilai%20Negatif%20tahap%202.png)
	  *Gambar 2.5: Pemulihan sesi dan verifikasi data negatif tidak masuk ke tabel.*

---

### &nbsp;&nbsp;&nbsp;&nbsp;Tugas 5: Pengamatan Isolation Dua Sesi pada Mahasiswa M004

	Soal:
	Lakukan pengamatan Isolation menggunakan dua sesi dan dokumentasikan hasil sebelum serta sesudah COMMIT.

	Script SQL:
```sql
-- Sesi 1:
BEGIN;
UPDATE mahasiswa SET status_registrasi = 'Sedang Diproses' WHERE id_mahasiswa = 'M004';

-- Sesi 2 (Sebelum Sesi 1 Commit):
SELECT id_mahasiswa, nama, status_registrasi FROM mahasiswa WHERE id_mahasiswa = 'M004';

-- Sesi 1:
COMMIT;

-- Sesi 2 (Sesudah Sesi 1 Commit):
SELECT id_mahasiswa, nama, status_registrasi FROM mahasiswa WHERE id_mahasiswa = 'M004';
```

	Dokumentasi Hasil:
	* **Tahap 1 (Sesi 1 Update M004):**
	  ![Tugas 5 Tahap 1](dokumentasi_praktikum_h/Pengamatan%20Isolation%20Menggunakan%20Dua%20Sesi%20tahap%201.png)
	  *Gambar 2.6: Sesi 1 menjalankan UPDATE status M004 tanpa COMMIT.*

	* **Tahap 2 (Sesi 2 Sebelum COMMIT):**
	  ![Tugas 5 Tahap 2](dokumentasi_praktikum_h/Pengamatan%20Isolation%20Menggunakan%20Dua%20Sesi%20tahap%202.png)
	  *Gambar 2.7: Sesi 2 sebelum commit membaca status lama ('Sudah Bayar') — dirty read dicegah.*

	* **Tahap 3 (Sesi 1 COMMIT):**
	  ![Tugas 5 Tahap 3](dokumentasi_praktikum_h/Pengamatan%20Isolation%20Menggunakan%20Dua%20Sesi%20tahap%203.png)
	  *Gambar 2.8: Sesi 1 mengesahkan transaksi dengan COMMIT.*

	* **Tahap 4 (Sesi 2 Sesudah COMMIT):**
	  ![Tugas 5 Tahap 4](dokumentasi_praktikum_h/Pengamatan%20Isolation%20Menggunakan%20Dua%20Sesi%20tahap%204.png)
	  *Gambar 2.9: Sesi 2 sesudah commit membaca status baru ('Sedang Diproses').*

---

### &nbsp;&nbsp;&nbsp;&nbsp;Tugas 6: Analisis Perancangan Transaksi Terdistribusi Dua Server

	Soal:
	Tuliskan penjelasan singkat bagaimana kasus pembayaran universitas dapat dikembangkan menjadi transaksi terdistribusi yang melibatkan dua server.

	Uraian Analisis dan Pembahasan:
	1. Arsitektur Pemisahan Fisik Server:
	   * Node 1 (Database Akademik): Mengelola tabel mahasiswa (biodata dan kolom status_registrasi).
	   * Node 2 (Database Keuangan): Mengelola tabel pembayaran (nominal, tanggal, dan bukti transaksi).
	   * Kedua server berkomunikasi melalui jaringan TCP/IP.

	2. Masalah & Risiko Kegagalan (Partial Failure):
	   * Jika Server Keuangan berhasil melakukan commit lokal terhadap pencatatan pembayaran, tetapi jaringan ke Server Akademik terputus atau Server Akademik mengalami crash sebelum status registrasi diubah menjadi 'Sudah Bayar', maka terjadi inkonsistensi data serius.
	   * Mahasiswa telah membayar, namun status akademiknya tetap 'Belum Bayar'.

	3. Mekanisme Solusi dengan Protokol Two-Phase Commit (2PC):
	   * Fase 1 (Prepare Phase): Koordinator mengirim pesan PREPARE ke Server Keuangan dan Server Akademik. Masing-masing server mengeksekusi operasi secara lokal, menahan lock, menulis ke log WAL, lalu membalas VOTE_COMMIT (READY) jika berhasil, atau VOTE_ABORT (NO) jika gagal.
	   * Fase 2 (Commit / Abort Phase):
	     - Commit Global: Jika kedua server serentak membalas READY, Koordinator mengirim instruksi GLOBAL_COMMIT ke kedua server untuk mengesahkan data secara permanen.
	     - Abort Global: Jika salah satu server membalas NO atau waktu tunggu habis (timeout), Koordinator mengirim instruksi GLOBAL_ABORT ke semua server untuk melakukan rollback lokal, sehingga integritas data tetap terjaga utuh (all-or-nothing).

---

## 3. BAGIAN I: JAWABAN PERTANYAAN ANALISIS DAN DISKUSI

### &nbsp;&nbsp;&nbsp;&nbsp;1. Apa perbedaan transaksi lokal dan transaksi terdistribusi?
	Jawaban:
	* Transaksi Lokal: Seluruh operasi basis data dilakukan pada satu server/instance DBMS tunggal. Karakteristik ACID diatur secara lokal melalui shared memory, local lock manager, dan write-ahead log internal.
	* Transaksi Terdistribusi: Melibatkan dua atau lebih sistem basis data otonom pada server/lokasi berbeda yang terhubung melalui jaringan komputer untuk menyelesaikan satu proses bisnis. Memerlukan koordinator global (Transaction Coordinator) dan protokol konsensus (seperti 2PC) guna mengantisipasi latensi jaringan, partisi, dan kegagalan parsial.

---

### &nbsp;&nbsp;&nbsp;&nbsp;2. Mengapa proses pencatatan pembayaran dan perubahan status registrasi perlu dijaga konsistensinya?
	Jawaban:
	Kedua proses tersebut merepresentasikan dua sisi dari satu entitas proses bisnis terpadu.
	* Jika pembayaran tercatat tetapi status registrasi tidak diperbarui, mahasiswa dirugikan secara administratif karena hak akademiknya tertahan padahal sudah membayar.
	* Sebaliknya, jika status menjadi 'Sudah Bayar' tanpa adanya pencatatan pembayaran di bagian keuangan, institusi mengalami kerugian finansial akibat kebocoran kas. Konsistensi menjaga invariant bisnis bahwa status lunas selalu didukung oleh bukti penerimaan kas yang sah.

---

### &nbsp;&nbsp;&nbsp;&nbsp;3. Apa perbedaan dampak COMMIT dan ROLLBACK terhadap data?
	Jawaban:
	* COMMIT: Mengesahkan seluruh modifikasi data (INSERT, UPDATE, DELETE) dalam transaksi secara permanen ke media penyimpanan fisik (disk), merilis lock, dan menjadikan data baru terlihat secara publik oleh transaksi/sesi lain.
	* ROLLBACK: Membatalkan seluruh modifikasi data yang belum disahkan, mengembalikan kondisi tabel ke state awal tepat sebelum transaksi dimulai (undo), melepaskan seluruh lock, dan memastikan tidak ada jejak perubahan parsial yang tersisa.

---

### &nbsp;&nbsp;&nbsp;&nbsp;4. Bagaimana CHECK constraint membantu menerapkan prinsip Consistency?
	Jawaban:
	Prinsip Consistency menyatakan bahwa transaksi hanya boleh mentransisikan database dari satu kondisi valid ke kondisi valid lainnya sesuai aturan skema. CHECK constraint (seperti jumlah > 0) bertindak sebagai gerbang validasi logika deklaratif di tingkat DBMS. Ketika transaksi mencoba memasukkan data yang melanggar batasan bisnis (seperti nilai negatif atau nol), PostgreSQL langsung menolak instruksi tersebut dan membatalkan transaksi (aborted state), sehingga integritas domain data tetap terpelihara dan data korup tidak pernah tersimpan.

---

### &nbsp;&nbsp;&nbsp;&nbsp;5. Apa yang diamati pada Sesi 2 ketika Sesi 1 belum melakukan COMMIT? Jelaskan kaitannya dengan tingkat isolasi READ COMMITTED.
	Jawaban:
	Pada Sesi 2, kueri SELECT menampilkan nilai data lama yang telah di-commit sebelumnya (yaitu 'Belum Bayar' atau 'Sudah Bayar'), bukan nilai sementara yang sedang diubah oleh Sesi 1. Hal ini terjadi karena isolasi default PostgreSQL adalah READ COMMITTED, di mana kueri hanya diizinkan membaca snapshot data yang statusnya sudah berstatus committed sebelum kueri dimulai. Mekanisme ini mencegah anomali Dirty Read, yaitu pembacaan data yang belum sah dan masih berpotensi di-rollback oleh transaksi lain.

---

### &nbsp;&nbsp;&nbsp;&nbsp;6. Mengapa transaksi yang melibatkan beberapa server lebih kompleks daripada transaksi pada satu server?
	Jawaban:
	Kompleksitas meningkat karena faktor lingkungan terdistribusi:
	1. Ketidakandalan Jaringan (Network Partitions): Pesan antar-server dapat tertunda, hilang, atau terputus total.
	2. Kegagalan Parsial (Partial Failures): Satu node server bisa sukses mengeksekusi operasi lokal, sementara node lain crash di tengah jalan.
	3. Absennya Global Clock & Shared Memory: Tidak ada memori atau waktu bersama mutlak untuk menyinkronkan urutan eksekusi kejadian.
	4. Overhead Koordinasi: Memerlukan pertukaran pesan jaringan bolak-balik untuk protokol konsensus (seperti 2PC/Raft), yang menurunkan performa throughput.
	5. Distributed Deadlock: Deadlock dapat membentuk siklus ketergantungan kunci data lintas server yang memerlukan detektor terpusat atau algoritma deteksi terdistribusi.

---

### &nbsp;&nbsp;&nbsp;&nbsp;7. Jelaskan secara ringkas tahapan Prepare dan Commit/Abort pada Two-Phase Commit (2PC).
	Jawaban:
	* Tahap 1 – Prepare (Persiapan):
	  Koordinator transaksi mengirim pesan PREPARE ke seluruh peserta (participants). Tiap peserta mengeksekusi transaksi secara lokal, mengunci sumber daya (locks), menulis redo/undo log ke disk permanen, lalu mengirim suara balasan: VOTE_COMMIT (READY) jika siap, atau VOTE_ABORT (NO) jika gagal.
	* Tahap 2 – Commit / Abort (Keputusan Akhir):
	  - Jika seluruh peserta membalas READY, Koordinator mencatat keputusan commit dan mengirim perintah GLOBAL_COMMIT. Peserta mengesahkan perubahan secara permanen dan merilis locks.
	  - Jika terdapat satu saja peserta yang membalas NO atau terjadi batas waktu habis (timeout), Koordinator mengirimkan instruksi GLOBAL_ABORT. Seluruh peserta membatalkan transaksi secara serentak (rollback lokal).
