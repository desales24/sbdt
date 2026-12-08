# Praktikum 7: Membandingkan Performa Query Menggunakan `EXPLAIN ANALYZE`

## A. Tujuan
Mengukur waktu perencanaan (*Planning Time*) dan waktu eksekusi aktual (*Execution Time*) pada dataset yang lebih besar (10.005 baris) serta menganalisis pengaruh teknik optimasi (*Selection Pushdown*, *Projection Pushdown*, dan *Distributed JOIN*) terhadap performa kueri.

---

## B. Langkah-Langkah Pelaksanaan

### Langkah 1: Menambahkan 10.000 Data Mahasiswa (Server A – `db_akademik`)
```sql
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
```

### Langkah 2: Menambahkan 10.000 Data Nilai (Server B – `db_nilai`)
```sql
INSERT INTO nilai
(nim, mata_kuliah, nilai)
SELECT
    'MHS' || i,
    'Basis Data',
    (60 + (i % 41))::NUMERIC(5,2)
FROM generate_series(1, 10000) AS i;
```

---

### Langkah 3: Memeriksa Jumlah Data
**Pada Server A (`db_akademik`):**
```sql
SELECT COUNT(*)
FROM mahasiswa;
```
*Output:* `10005` baris (5 data awal + 10.000 data tambahan).

**Pada Server B (`db_nilai`):**
```sql
SELECT COUNT(*)
FROM nilai;
```
*Output:* `10005` baris (5 data awal + 10.000 data tambahan).

---

### Langkah 4: Mengukur Query Tanpa Filter (Server A)
```sql
EXPLAIN ANALYZE
SELECT *
FROM nilai;
```

**Hasil Output Aktual:**
```text
                                                   QUERY PLAN                                                   
----------------------------------------------------------------------------------------------------------------
 Foreign Scan on nilai  (cost=100.00..118.01 rows=267 width=282) (actual time=2.425..48.506 rows=10005 loops=1)
 Planning Time: 2.415 ms
 Execution Time: 66.499 ms
(3 rows)
```

---

### Langkah 5: Mengukur Query dengan Filter (Server A)
```sql
EXPLAIN ANALYZE
SELECT
    nim,
    nilai
FROM nilai
WHERE nilai >= 90;
```

**Hasil Output Aktual:**
```text
                                                  QUERY PLAN                                                  
--------------------------------------------------------------------------------------------------------------
 Foreign Scan on nilai  (cost=100.00..128.69 rows=325 width=60) (actual time=1.435..14.485 rows=2683 loops=1)
 Planning Time: 0.274 ms
 Execution Time: 15.149 ms
(3 rows)
```

---

### Langkah 6: Mengukur Query JOIN (Server A)
```sql
EXPLAIN ANALYZE
SELECT
    m.nim,
    m.nama,
    n.nilai
FROM mahasiswa m
JOIN nilai n
ON m.nim = n.nim
WHERE n.nilai >= 90;
```

**Hasil Output Aktual:**
```text
                                                         QUERY PLAN                                                         
----------------------------------------------------------------------------------------------------------------------------
 Hash Join  (cost=425.11..454.65 rows=325 width=33) (actual time=4.813..14.773 rows=2683 loops=1)
   Hash Cond: ((n.nim)::text = (m.nim)::text)
   ->  Foreign Scan on nilai n  (cost=100.00..128.69 rows=325 width=60) (actual time=1.411..10.382 rows=2683 loops=1)
   ->  Hash  (cost=200.05..200.05 rows=10005 width=21) (actual time=3.304..3.305 rows=10005 loops=1)
         Buckets: 16384  Batches: 1  Memory Usage: 664kB
         ->  Seq Scan on mahasiswa m  (cost=0.00..200.05 rows=10005 width=21) (actual time=0.013..1.098 rows=10005 loops=1)
 Planning Time: 2.479 ms
 Execution Time: 16.328 ms
(8 rows)
```

---

## C. Langkah 7: Tabel Dokumentasi & Analisis Hasil Pengujian

| No. | Jenis Query | Planning Time | Execution Time | Actual Rows |
| :---: | :--- | :---: | :---: | :---: |
| 1 | `SELECT` seluruh data remote (`SELECT * FROM nilai`) | `2.415 ms` | `66.499 ms` | `10.005` |
| 2 | `SELECT` dengan filter (`WHERE nilai >= 90`) | `0.274 ms` | `15.149 ms` | `2.683` |
| 3 | `JOIN` lokal dan remote (`WHERE n.nilai >= 90`) | `2.479 ms` | `16.328 ms` | `2.683` |

### Analisis Perbandingan:
1. **Pengaruh Filter dan Proyeksi terhadap Transfer Jaringan:**  
   Query 1 menarik seluruh **4 kolom** dan **10.005 baris** dari Server B melalui jaringan, sehingga membutuhkan waktu eksekusi **`66.499 ms`**. Query 2 hanya meminta **2 kolom** (`nim`, `nilai`) dan menyaring baris di Server B (`WHERE nilai >= 90`), sehingga jumlah baris yang ditransfer berkurang sekitar 73% menjadi **2.683 baris** dan waktu eksekusi turun drastis menjadi **`15.149 ms`** (~4,4 kali lebih cepat).
2. **Overhead Distributed JOIN:**  
   Query 3 membutuhkan **`16.328 ms`** (sedikit lebih lama daripada Query 2) karena selain mengambil 2.683 baris dari `nilai` (`10.382 ms`), Server A juga harus memindai 10.005 baris lokal tabel `mahasiswa` (`Seq Scan`: `1.098 ms`) dan membangun tabel hash sebesar `664 kB` di memori (`3.304 ms`) sebelum melakukan `Hash Join`.
3. **Ketidakakuratan Estimasi Awal (`rows`):**  
   Perhatikan bahwa pada Query 1 dan 2, optimizer memperkirakan `rows=267` dan `rows=325`, padahal baris aktualnya adalah `10.005` dan `2.683`. Hal ini terjadi karena tabel remote belum diperbarui statistiknya dan opsi `use_remote_estimate` pada `postgres_fdw` belum diaktifkan (yang akan ditangani pada Praktikum 8).
