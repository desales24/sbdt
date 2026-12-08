-- =====================================================================
-- PRAKTIKUM SISTEM BASIS DATA TERDISTRIBUSI - PERTEMUAN 10
-- Kelanjutan: Query Processing dan Query Optimization Terdistribusi (Praktikum 5 - 8)
-- Prasyarat: Praktikum 1 - 4 (db_akademik, db_nilai, postgres_fdw) sudah aktif
-- =====================================================================


-- =====================================================================
-- PRAKTIKUM 5: Menerapkan Distributed Join (Dataset Awal 5 Baris)
-- Dijalankan pada SERVER A (db_akademik)
-- =====================================================================

-- Langkah 1: Melakukan INNER JOIN
SELECT
    m.nim,
    m.nama,
    n.nilai
FROM mahasiswa m
INNER JOIN nilai n
ON m.nim = n.nim;

-- Langkah 2: Melakukan LEFT JOIN
SELECT
    m.nim,
    m.nama,
    n.nilai
FROM mahasiswa m
LEFT JOIN nilai n
ON m.nim = n.nim;

-- Langkah 3: Menampilkan mahasiswa dengan nilai minimal 80
SELECT
    m.nim,
    m.nama,
    n.nilai
FROM mahasiswa m
JOIN nilai n
ON m.nim = n.nim
WHERE n.nilai >= 80;

-- Langkah 4: Menampilkan rata-rata nilai mahasiswa per prodi
SELECT
    m.prodi,
    AVG(n.nilai) AS rata_rata
FROM mahasiswa m
JOIN nilai n
ON m.nim = n.nim
GROUP BY m.prodi;


-- =====================================================================
-- PRAKTIKUM 6: Menganalisis Query Optimization Menggunakan EXPLAIN
-- Dijalankan pada SERVER A (db_akademik) - Sebelum Penambahan 10.000 Baris
-- =====================================================================

-- Langkah 1: Mengamati rencana eksekusi query sederhana (tabel lokal)
EXPLAIN
SELECT *
FROM mahasiswa;

-- Langkah 2: Mengamati rencana eksekusi query remote
EXPLAIN (VERBOSE)
SELECT *
FROM nilai;

-- Langkah 3: Mengamati rencana eksekusi JOIN
EXPLAIN (VERBOSE)
SELECT
    m.nim,
    m.nama,
    n.nilai
FROM mahasiswa m
JOIN nilai n
ON m.nim = n.nim;

-- Langkah 4: Mengamati query dengan filter
EXPLAIN (VERBOSE)
SELECT
    m.nim,
    m.nama,
    n.nilai
FROM mahasiswa m
JOIN nilai n
ON m.nim = n.nim
WHERE n.nilai >= 85;


-- =====================================================================
-- PRAKTIKUM 7: Membandingkan Performa Query Menggunakan EXPLAIN ANALYZE
-- =====================================================================

-- Langkah 1: Menambahkan 10.000 data mahasiswa (Jalankan pada SERVER A - db_akademik)
INSERT INTO mahasiswa
SELECT
    'MHS' || i,
    'Mahasiswa ' || i,
    CASE
        WHEN i % 2 = 0
        THEN 'Teknik Informatika'
        ELSE 'Sistem Informasi'
    END,
    CASE
        WHEN i % 3 = 0 THEN 'Jakarta'
        WHEN i % 3 = 1 THEN 'Tangerang'
        ELSE 'Bekasi'
    END
FROM generate_series(1, 10000) AS i
ON CONFLICT (nim) DO NOTHING;

-- Langkah 2: Menambahkan 10.000 data nilai (Jalankan pada SERVER B - db_nilai)
INSERT INTO nilai
(nim, mata_kuliah, nilai)
SELECT
    'MHS' || i,
    'Basis Data',
    (60 + (i % 41))::NUMERIC(5,2)
FROM generate_series(1, 10000) AS i;

-- Langkah 3a: Memeriksa jumlah data pada SERVER A (db_akademik)
SELECT COUNT(*)
FROM mahasiswa;

-- Langkah 3b: Memeriksa jumlah data pada SERVER B (db_nilai)
SELECT COUNT(*)
FROM nilai;

-- Langkah 4: Mengukur query tanpa filter (Jalankan pada SERVER A - db_akademik)
EXPLAIN ANALYZE
SELECT *
FROM nilai;

-- Langkah 5: Mengukur query dengan filter (Jalankan pada SERVER A - db_akademik)
EXPLAIN ANALYZE
SELECT
    nim,
    nilai
FROM nilai
WHERE nilai >= 90;

-- Langkah 6: Mengukur query JOIN (Jalankan pada SERVER A - db_akademik)
EXPLAIN ANALYZE
SELECT
    m.nim,
    m.nama,
    n.nilai
FROM mahasiswa m
JOIN nilai n
ON m.nim = n.nim
WHERE n.nilai >= 90;


-- =====================================================================
-- PRAKTIKUM 8: Mengoptimalkan Query Menggunakan Index dan Konfigurasi postgres_fdw
-- =====================================================================

-- Langkah 1: Membuat index pada tabel remote (Jalankan pada SERVER B - db_nilai)
CREATE INDEX idx_nilai_nim
ON nilai(nim);

CREATE INDEX idx_nilai_nilai
ON nilai(nilai);

-- Langkah 2a: Memperbarui statistik tabel pada SERVER B (db_nilai)
ANALYZE nilai;

-- Langkah 2b: Memperbarui statistik tabel pada SERVER A (db_akademik)
ANALYZE mahasiswa;

-- Langkah 3: Menguji query dengan kondisi pencarian (Jalankan pada SERVER A - db_akademik)
EXPLAIN (ANALYZE, VERBOSE)
SELECT
    nim,
    nilai
FROM nilai
WHERE nilai >= 90;

-- (Opsional - Verifikasi index di SERVER B db_nilai)
-- EXPLAIN (ANALYZE, VERBOSE) SELECT nim, nilai FROM public.nilai WHERE nilai >= 90;

-- Langkah 4a: Mengatur estimasi biaya remote (Jalankan pada SERVER A - db_akademik)
ALTER SERVER server_nilai
OPTIONS (
    ADD use_remote_estimate 'true'
);

-- Langkah 4b: Mengamati rencana eksekusi setelah use_remote_estimate aktif (SERVER A)
EXPLAIN (VERBOSE)
SELECT
    nim,
    nilai
FROM nilai
WHERE nilai >= 90;

-- Langkah 5: Pengukuran waktu aktual setelah use_remote_estimate aktif (SERVER A)
EXPLAIN (ANALYZE, VERBOSE)
SELECT
    nim,
    nilai
FROM nilai
WHERE nilai >= 90;
