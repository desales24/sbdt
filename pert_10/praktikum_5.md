# Praktikum 5: Menerapkan Distributed Join

## A. Tujuan
Menggabungkan data dari tabel lokal (`mahasiswa` di Server A) dan tabel remote (`nilai` di Server B melalui *foreign table*) menggunakan berbagai jenis operasi `JOIN` serta fungsi agregasi pada arsitektur basis data terdistribusi.

---

## B. Langkah-Langkah Pelaksanaan
*(Seluruh perintah dieksekusi pada database **`db_akademik`** di **Server A**)*

### Langkah 1: Melakukan `INNER JOIN`
Menampilkan data mahasiswa yang memiliki pasangan data nilai di tabel remote:
```sql
SELECT
    m.nim,
    m.nama,
    n.nilai
FROM mahasiswa m
INNER JOIN nilai n
ON m.nim = n.nim;
```

**Hasil Output Aktual:**
```text
     nim     |          nama           | nilai 
-------------+-------------------------+-------
 20250801136 | Darell Randy Pramudiato | 85.00
 20250801223 | Muhammad Rifa'i         | 90.00
 20250801083 | Muhamad Dias Saputra    | 88.00
 20250801084 | Tedy Ferdiansyah        | 78.00
 20250801105 | Hadi Auliana            | 92.00
(5 rows)
```

---

### Langkah 2: Melakukan `LEFT JOIN`
Menampilkan seluruh data mahasiswa dari tabel lokal beserta nilainya jika tersedia:
```sql
SELECT
    m.nim,
    m.nama,
    n.nilai
FROM mahasiswa m
LEFT JOIN nilai n
ON m.nim = n.nim;
```

**Hasil Output Aktual:**
```text
     nim     |          nama           | nilai 
-------------+-------------------------+-------
 20250801136 | Darell Randy Pramudiato | 85.00
 20250801223 | Muhammad Rifa'i         | 90.00
 20250801083 | Muhamad Dias Saputra    | 88.00
 20250801084 | Tedy Ferdiansyah        | 78.00
 20250801105 | Hadi Auliana            | 92.00
(5 rows)
```

---

### Langkah 3: Menampilkan Mahasiswa dengan Nilai Minimal 80
Menggabungkan tabel lokal dan remote disertai kondisi penyaringan (`WHERE`):
```sql
SELECT
    m.nim,
    m.nama,
    n.nilai
FROM mahasiswa m
JOIN nilai n
ON m.nim = n.nim
WHERE n.nilai >= 80;
```

**Hasil Output Aktual:**
```text
     nim     |          nama           | nilai 
-------------+-------------------------+-------
 20250801136 | Darell Randy Pramudiato | 85.00
 20250801223 | Muhammad Rifa'i         | 90.00
 20250801083 | Muhamad Dias Saputra    | 88.00
 20250801105 | Hadi Auliana            | 92.00
(4 rows)
```
*(Mahasiswa dengan NIM `20250801084` bernilai `78.00` tidak ditampilkan karena di bawah batas `80`.)*

---

### Langkah 4: Menampilkan Rata-Rata Nilai Mahasiswa per Program Studi
Menggabungkan data lintas server lalu mengelompokkan dan menghitung rata-rata (`AVG`):
```sql
SELECT
    m.prodi,
    AVG(n.nilai) AS rata_rata
FROM mahasiswa m
JOIN nilai n
ON m.nim = n.nim
GROUP BY m.prodi;
```

**Hasil Output Aktual:**
```text
       prodi        |      rata_rata      
--------------------+---------------------
 Teknik Informatika | 88.3333333333333333
 Sistem Informasi   | 84.0000000000000000
(2 rows)
```

---

## C. Langkah 5: Analisis Hasil Query

### 1. Perbandingan `INNER JOIN` dan `LEFT JOIN`
- **Pada data uji saat ini (5 mahasiswa):**  
  Seluruh 5 mahasiswa di tabel `mahasiswa` (Server A) telah memiliki catatan nilai yang cocok berdasarkan `nim` pada tabel `nilai` (Server B). Oleh karena itu, hasil eksekusi `INNER JOIN` dan `LEFT JOIN` sama-sama mengembalikan **5 baris** yang identik.
- **Ketika suatu mahasiswa belum memiliki data nilai:**  
  Misalkan terdapat mahasiswa baru di Server A yang belum mengikuti ujian atau belum memiliki record pada tabel `nilai` di Server B:
  - **`INNER JOIN`** hanya mengembalikan baris yang memiliki pasangan `nim` yang cocok di kedua server. Mahasiswa tanpa data nilai **tidak akan muncul** pada hasil kueri.
  - **`LEFT JOIN`** mempertahankan seluruh baris dari tabel kiri (`mahasiswa` di Server A) meskipun tidak ada pasangan yang cocok di tabel kanan (`nilai` di Server B). Mahasiswa tersebut **tetap ditampilkan**, namun kolom `n.nilai` akan bernilai **`NULL`**.

### 2. Analisis Strategi Eksekusi (`EXPLAIN VERBOSE` pada Distributed JOIN)
Jika diperiksa dengan `EXPLAIN (VERBOSE)` pada kueri agregasi Langkah 4:
```text
 HashAggregate  (cost=159.36..161.36 rows=160 width=150)
   Output: m.prodi, avg(n.nilai)
   Group Key: m.prodi
   ->  Hash Join  (cost=113.60..155.47 rows=780 width=130)
         Output: m.prodi, n.nilai
         Inner Unique: true
         Hash Cond: ((n.nim)::text = (m.nim)::text)
         ->  Foreign Scan on public.nilai n  (cost=100.00..139.25 rows=975 width=60)
               Output: n.id_nilai, n.nim, n.mata_kuliah, n.nilai
               Remote SQL: SELECT nim, nilai FROM public.nilai
         ->  Hash  (cost=11.60..11.60 rows=160 width=166)
               Output: m.prodi, m.nim
               ->  Seq Scan on public.mahasiswa m  (cost=0.00..11.60 rows=160 width=166)
                     Output: m.prodi, m.nim
```
- Karena tabel `mahasiswa` berada di **lokal (Server A)** dan `nilai` berada di **remote (Server B)**, PostgreSQL tidak memindahkan operasi `JOIN` maupun `GROUP BY` ke Server B (*join pushdown* pada `postgres_fdw` umumnya hanya terjadi apabila tabel-tabel yang di-join berasal dari *foreign server* yang sama).
- Sebagai gantinya, Server A bertindak sebagai *query coordinator*: menarik kolom yang dibutuhkan saja (`SELECT nim, nilai FROM public.nilai`) lewat jaringan, melakukan `Hash Join` di memori Server A, lalu menghitung `HashAggregate` untuk menghasilkan rata-rata per program studi.
