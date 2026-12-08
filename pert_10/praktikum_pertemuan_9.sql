-- =====================================================================
-- PRAKTIKUM SISTEM BASIS DATA TERDISTRIBUSI - PERTEMUAN 9
-- Topik: Query Processing dan Query Optimization Terdistribusi (Praktikum 1 - 4)
-- =====================================================================

-- =====================================================================
-- PRAKTIKUM 1: Membuat Database pada Server Lokal dan Remote
-- =====================================================================

-- [SERVER A - Port 5432 - Database: db_akademik]
-- Langkah 1: Buat database db_akademik (jika belum ada)
-- CREATE DATABASE db_akademik;

-- Langkah 3: Membuat tabel mahasiswa pada Server A
CREATE TABLE IF NOT EXISTS mahasiswa (
    nim VARCHAR(15) PRIMARY KEY,
    nama VARCHAR(100),
    prodi VARCHAR(50),
    kampus VARCHAR(30)
);

-- Langkah 4: Memasukkan data mahasiswa pada Server A
INSERT INTO mahasiswa (nim, nama, prodi, kampus)
VALUES
    ('20250801136', 'Darell Randy Pramudiato', 'Teknik Informatika', 'Jakarta'),
    ('20250801223', 'Muhammad Rifa''i', 'Sistem Informasi', 'Jakarta'),
    ('20250801083', 'Muhamad Dias Saputra', 'Teknik Informatika', 'Tangerang'),
    ('20250801084', 'Tedy Ferdiansyah', 'Sistem Informasi', 'Tangerang'),
    ('20250801105', 'Hadi Auliana', 'Teknik Informatika', 'Bekasi')
ON CONFLICT (nim) DO NOTHING;

-- Langkah 7a: Memeriksa data mahasiswa pada Server A
SELECT * FROM mahasiswa;


-- [SERVER B - Port 5433 - Database: db_nilai]
-- Langkah 2: Buat database db_nilai (jika belum ada)
-- CREATE DATABASE db_nilai;

-- Langkah 5: Membuat tabel nilai pada Server B
CREATE TABLE IF NOT EXISTS nilai (
    id_nilai SERIAL PRIMARY KEY,
    nim VARCHAR(15),
    mata_kuliah VARCHAR(100),
    nilai NUMERIC(5,2)
);

-- Langkah 6: Memasukkan data nilai pada Server B
INSERT INTO nilai (nim, mata_kuliah, nilai)
VALUES
    ('20250801136', 'Basis Data', 85),
    ('20250801223', 'Basis Data', 90),
    ('20250801083', 'Basis Data', 88),
    ('20250801084', 'Basis Data', 78),
    ('20250801105', 'Basis Data', 92);

-- Langkah 7b: Memeriksa data nilai pada Server B
SELECT * FROM nilai;


-- =====================================================================
-- PRAKTIKUM 2: Menghubungkan Database Remote Menggunakan postgres_fdw
-- Dijalankan pada SERVER A (db_akademik)
-- =====================================================================

-- Langkah 1: Mengaktifkan ekstensi postgres_fdw
CREATE EXTENSION IF NOT EXISTS postgres_fdw;

-- Langkah 2: Membuat foreign server mengarah ke Server B
CREATE SERVER IF NOT EXISTS server_nilai
FOREIGN DATA WRAPPER postgres_fdw
OPTIONS (
    host 'localhost',
    port '5433',
    dbname 'db_nilai'
);

-- Langkah 3: Membuat user mapping
CREATE USER MAPPING IF NOT EXISTS FOR CURRENT_USER
SERVER server_nilai
OPTIONS (
    user 'postgres',
    password 'postgres'
);

-- Langkah 4: Mengimpor skema / tabel remote
IMPORT FOREIGN SCHEMA public
LIMIT TO (nilai)
FROM SERVER server_nilai
INTO public;

-- Langkah 5: Menguji koneksi dan foreign table
SELECT * FROM nilai;


-- =====================================================================
-- PRAKTIKUM 3: Melakukan Distributed Query Processing
-- Dijalankan pada SERVER A (db_akademik)
-- =====================================================================

-- Langkah 1: Menampilkan seluruh mahasiswa (tabel lokal)
SELECT * FROM mahasiswa;

-- Langkah 2: Menampilkan seluruh nilai (tabel remote / foreign table)
SELECT * FROM nilai;

-- Langkah 3: Menggabungkan data mahasiswa (Server A) dan nilai (Server B)
SELECT
    m.nim,
    m.nama,
    m.prodi,
    n.mata_kuliah,
    n.nilai
FROM mahasiswa m
JOIN nilai n
ON m.nim = n.nim;


-- =====================================================================
-- PRAKTIKUM 4: Mengimplementasikan Query Localization dan Selection Pushdown
-- Dijalankan pada SERVER A (db_akademik)
-- =====================================================================

-- Langkah 1: Mengambil seluruh data remote
SELECT * FROM nilai;

-- Langkah 2: Mengambil data berdasarkan mata kuliah
SELECT
    nim,
    nilai
FROM nilai
WHERE mata_kuliah = 'Basis Data';

-- Langkah 3: Melakukan JOIN dengan kondisi filter
SELECT
    m.nim,
    m.nama,
    n.nilai
FROM mahasiswa m
JOIN nilai n
ON m.nim = n.nim
WHERE n.nilai >= 85;

-- Langkah 4: Mengamati query yang dikirim ke server remote (Selection Pushdown)
EXPLAIN (VERBOSE)
SELECT
    m.nim,
    m.nama,
    n.nilai
FROM mahasiswa m
JOIN nilai n
ON m.nim = n.nim
WHERE n.nilai >= 85;
