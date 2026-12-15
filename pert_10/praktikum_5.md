# Praktikum 5: Menerapkan Distributed Join

## A. Tujuan
Menggabungkan data dari tabel lokal (`mahasiswa` di Server A) dan tabel remote (`nilai` di Server B melalui *foreign table*) menggunakan operasi `JOIN` serta fungsi agregasi pada arsitektur basis data terdistribusi.

> **Prasyarat:** Kondisi database masih berisi **5 data awal** dari Pertemuan 9.  
> **Lokasi Eksekusi:** Semua perintah di bawah dijalankan pada **Server A > Databases > `db_akademik` > Query Tool**.

---

## B. Langkah-Langkah Pelaksanaan & Panduan Screenshot

### Langkah 1: Melakukan `INNER JOIN`
> 📍 **Jalankan di:** `Server A` > `db_akademik` > `Query Tool`

```sql
SELECT
    m.nim,
    m.nama,
    n.nilai
FROM mahasiswa m
INNER JOIN nilai n
ON m.nim = n.nim;
```

> 📸 **Ambil Screenshot (SS 5.1):** Pastikan terlihat kueri SQL `INNER JOIN` di atas dan **Data Output berisi 5 baris** hasil penggabungan.

**Hasil Output yang Diharapkan:**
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
> 📍 **Jalankan di:** `Server A` > `db_akademik` > `Query Tool`

```sql
SELECT
    m.nim,
    m.nama,
    n.nilai
FROM mahasiswa m
LEFT JOIN nilai n
ON m.nim = n.nim;
```

> 📸 **Ambil Screenshot (SS 5.2):** Pastikan terlihat kueri `LEFT JOIN` dan **Data Output berisi 5 baris**.

**Hasil Output yang Diharapkan:**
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
> 📍 **Jalankan di:** `Server A` > `db_akademik` > `Query Tool`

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

> 📸 **Ambil Screenshot (SS 5.3):** Pastikan terlihat filter `WHERE n.nilai >= 80;` dan **Data Output berisi 4 baris** (nilai `78.00` tersaring keluar).

**Hasil Output yang Diharapkan:**
```text
     nim     |          nama           | nilai 
-------------+-------------------------+-------
 20250801136 | Darell Randy Pramudiato | 85.00
 20250801223 | Muhammad Rifa'i         | 90.00
 20250801083 | Muhamad Dias Saputra    | 88.00
 20250801105 | Hadi Auliana            | 92.00
(4 rows)
```

---

### Langkah 4: Menampilkan Rata-Rata Nilai Mahasiswa per Program Studi
> 📍 **Jalankan di:** `Server A` > `db_akademik` > `Query Tool`

```sql
SELECT
    m.prodi,
    AVG(n.nilai) AS rata_rata
FROM mahasiswa m
JOIN nilai n
ON m.nim = n.nim
GROUP BY m.prodi;
```

> 📸 **Ambil Screenshot (SS 5.4):** Pastikan terlihat fungsi agregasi `AVG(n.nilai)` dan `GROUP BY m.prodi`, serta **Data Output berisi 2 baris**.

**Hasil Output yang Diharapkan:**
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

### 2. Catatan Teknis Join Pushdown
- Pada PostgreSQL 16 (`postgres_fdw`), *join pushdown* hanya terjadi apabila tabel-tabel yang digabungkan berada pada *foreign server* yang sama dan operasinya didukung oleh server remote.
- Untuk `JOIN` antara tabel lokal (`mahasiswa` di Server A) dan *foreign table* (`nilai` di Server B), Server A menarik kolom yang dibutuhkan (`nim`, `nilai`) dari Server B lalu mengeksekusi penggabungan (`Hash Join`) serta agregasi (`HashAggregate`) di Server A.

---

**Selanjutnya:** Lanjutkan ke **[praktikum_6.md](praktikum_6.md)** *(jangan menambahkan 10.000 data dulu sebelum Praktikum 6 selesai).*
