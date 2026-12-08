# LAPORAN PRAKTIKUM
# SISTEM BASIS DATA TERDISTRIBUSI
### MODUL PERTEMUAN 9: QUERY PROCESSING DAN QUERY OPTIMIZATION TERDISTRIBUSI MENGGUNAKAN POSTGRESQL

<p align="center">
  <img src="praktikum/logo_esa_unggul.png" width="180" alt="Logo Universitas Esa Unggul">
</p>

| Identitas Mahasiswa | Keterangan |
| :--- | :--- |
| **Nama** | Fransiskus Desales Bayu Priatmoko |
| **NIM** | 20230801109 |

**PROGRAM STUDI TEKNIK INFORMATIKA**  
**FAKULTAS ILMU KOMPUTER**  
**UNIVERSITAS ESA UNGGUL**  
**TAHUN 2026**  

---

## Praktikum 1: Membuat Database pada Server Lokal dan Remote

### 1. Server A (Port 5432)

**Langkah 1: Membuat database `db_akademik` pada Server A**
```sql
CREATE DATABASE db_akademik;
```

**Langkah 3: Membuat tabel `mahasiswa` pada Server A**  
*(Hubungkan pgAdmin ke database `db_akademik`)*
```sql
CREATE TABLE mahasiswa (
    nim VARCHAR(15) PRIMARY KEY,
    nama VARCHAR(100),
    prodi VARCHAR(50),
    kampus VARCHAR(30)
);
```

**Langkah 4: Memasukkan data mahasiswa**
```sql
INSERT INTO mahasiswa (nim, nama, prodi, kampus)
VALUES
    ('20250801136', 'Darell Randy Pramudiato', 'Teknik Informatika', 'Jakarta'),
    ('20250801223', 'Muhammad Rifa''i', 'Sistem Informasi', 'Jakarta'),
    ('20250801083', 'Muhamad Dias Saputra', 'Teknik Informatika', 'Tangerang'),
    ('20250801084', 'Tedy Ferdiansyah', 'Sistem Informasi', 'Tangerang'),
    ('20250801105', 'Hadi Auliana', 'Teknik Informatika', 'Bekasi');
```

---

### 2. Server B (Port 5433)

**Langkah 2: Membuat database `db_nilai` pada Server B**
```sql
CREATE DATABASE db_nilai;
```

**Langkah 5: Membuat tabel `nilai` pada Server B**  
*(Hubungkan pgAdmin ke database `db_nilai`)*
```sql
CREATE TABLE nilai (
    id_nilai SERIAL PRIMARY KEY,
    nim VARCHAR(15),
    mata_kuliah VARCHAR(100),
    nilai NUMERIC(5,2)
);
```

**Langkah 6: Memasukkan data nilai**
```sql
INSERT INTO nilai (nim, mata_kuliah, nilai)
VALUES
    ('20250801136', 'Basis Data', 85),
    ('20250801223', 'Basis Data', 90),
    ('20250801083', 'Basis Data', 88),
    ('20250801084', 'Basis Data', 78),
    ('20250801105', 'Basis Data', 92);
```

---

### 3. Langkah 7: Memeriksa Data dan Dokumentasi Hasil

**Database `db_akademik` (Server A) dan `db_nilai` (Server B):**  
![Database db_akademik dan db_nilai](dokumentasi/db_akademik_dan_db_nilai.png)

**Tabel `mahasiswa` beserta datanya:**  
```sql
SELECT * FROM mahasiswa;
```
![Tabel Mahasiswa](dokumentasi/table_mahasiswa.png)

**Tabel `nilai` beserta datanya:**  
```sql
SELECT * FROM nilai;
```
![Tabel Nilai](dokumentasi/table_nilai.png)

---

## Praktikum 2: Menghubungkan Database Remote Menggunakan postgres_fdw

Perintah dijalankan pada Server A (`db_akademik`):

**Langkah 1: Mengaktifkan ekstensi postgres_fdw**
```sql
CREATE EXTENSION IF NOT EXISTS postgres_fdw;
```

**Langkah 2: Membuat foreign server mengarah ke Server B**
```sql
CREATE SERVER server_nilai
FOREIGN DATA WRAPPER postgres_fdw
OPTIONS (
    host 'localhost',
    port '5433',
    dbname 'db_nilai'
);
```

**Langkah 3: Membuat user mapping**
```sql
CREATE USER MAPPING FOR CURRENT_USER
SERVER server_nilai
OPTIONS (
    user 'postgres',
    password 'postgres'
);
```

**Langkah 4: Mengimpor tabel remote (nilai)**
```sql
IMPORT FOREIGN SCHEMA public
LIMIT TO (nilai)
FROM SERVER server_nilai
INTO public;
```

**Langkah 5: Menguji koneksi dan dokumentasi hasil**
```sql
SELECT * FROM nilai;
```
![Pengujian FDW di Server A](dokumentasi/Pengujian%20FDW%20di%20Server%20A.png)

Data dari tabel `nilai` pada Server B berhasil ditampilkan melalui Server A.

---

## Praktikum 3: Melakukan Distributed Query Processing

Perintah dijalankan pada Server A (`db_akademik`):

**Langkah 1: Menampilkan seluruh mahasiswa**
```sql
SELECT * FROM mahasiswa;
```

**Langkah 2: Menampilkan seluruh nilai dari server remote**
```sql
SELECT * FROM nilai;
```

**Langkah 3: Menggabungkan data mahasiswa dan nilai (Distributed JOIN)**
```sql
SELECT
    m.nim,
    m.nama,
    m.prodi,
    n.mata_kuliah,
    n.nilai
FROM mahasiswa m
JOIN nilai n
ON m.nim = n.nim;
```

**Dokumentasi Hasil JOIN:**  
![Distributed JOIN di Server A](dokumentasi/Distributed%20JOIN%20di%20Server%20A.png)

### Jawaban Pertanyaan Analisis:

**1. Mengapa query dapat mengakses dua tabel dari server berbeda?**  
Karena adanya ekstensi `postgres_fdw` (Foreign Data Wrapper) di Server A yang mengabstraksikan koneksi ke Server B. Server A mengambil data lokal dari tabel `mahasiswa` dan mengambil data remote dari tabel `nilai` melalui jaringan, lalu menggabungkannya secara otomatis di memori Server A.

**2. Apa fungsi foreign table pada praktikum tersebut?**  
Sebagai representasi atau pointer metadata tabel remote di server lokal tanpa menyimpan salinan data fisiknya. Foreign table memungkinkan PostgreSQL mengenali struktur kolom tabel `nilai` agar bisa digunakan dalam kueri SQL dan operasi JOIN.

**3. Server mana yang berperan sebagai query coordinator?**  
Server A (`db_akademik`), karena kueri dijalankan dari Server A. Server A bertugas membagi eksekusi kueri, mengambil data dari Server B, memproses operasi JOIN, dan menampilkan hasilnya ke pengguna.

**4. Apa yang terjadi apabila Server B tidak dapat diakses?**  
Kueri yang membutuhkan data dari Server B (seperti `SELECT * FROM nilai` atau kueri JOIN) akan gagal dan memunculkan error koneksi jaringan. Namun, kueri yang hanya mengakses tabel lokal Server A (`SELECT * FROM mahasiswa`) tetap dapat berjalan normal.

---

## Praktikum 4: Mengimplementasikan Query Localization dan Selection Pushdown

Perintah dijalankan pada Server A (`db_akademik`):

### Langkah 1: Mengambil seluruh data remote
```sql
SELECT * FROM nilai;
```

### Langkah 2: Mengambil data berdasarkan mata kuliah
```sql
SELECT
    nim,
    nilai
FROM nilai
WHERE mata_kuliah = 'Basis Data';
```

### Langkah 3: Melakukan JOIN dengan kondisi filter
```sql
SELECT
    m.nim,
    m.nama,
    n.nilai
FROM mahasiswa m
JOIN nilai n
ON m.nim = n.nim
WHERE n.nilai >= 85;
```

### Langkah 4: Mengamati kueri yang dikirim ke server remote
```sql
EXPLAIN (VERBOSE)
SELECT
    m.nim,
    m.nama,
    n.nilai
FROM mahasiswa m
JOIN nilai n
ON m.nim = n.nim
WHERE n.nilai >= 85;
```

### Dokumentasi Hasil Rencana Eksekusi (Langkah 4):
![Selection Pushdown - Langkah 4](dokumentasi/Selection%20Pushdown%20-%20Langkah%204.png)

Pada bagian `Foreign Scan` terdapat baris:  
`Remote SQL: SELECT nim, nilai FROM public.nilai WHERE ((nilai >= 85::numeric))`

Hal ini membuktikan terjadinya:
- **Selection Pushdown:** Kondisi `WHERE nilai >= 85` dikirim dan dieksekusi langsung di Server B sebelum data ditransfer melalui jaringan.
- **Projection Pushdown:** Hanya kolom yang dibutuhkan (`nim` dan `nilai`) yang ditarik dari Server B.
