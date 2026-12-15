# Praktikum 6: Menganalisis Query Optimization Menggunakan `EXPLAIN`

## A. Tujuan
Menganalisis rencana eksekusi (*query execution plan*) yang disusun oleh *query optimizer* PostgreSQL serta membandingkan estimasi biaya (*cost*) dan jumlah baris (*rows*) antara kueri lokal, kueri remote, *distributed join*, dan *distributed join* dengan filter.

> **Prasyarat:** Dijalankan pada kondisi **5 data awal** (sebelum penambahan 10.000 data di Praktikum 7).  
> **Lokasi Eksekusi:** Semua perintah di bawah dijalankan pada **Server A > Databases > `db_akademik` > Query Tool**.  
> **Tips Screenshot:** Tarik/lebarkan kolom `QUERY PLAN` pada panel *Data Output* agar seluruh teks rencana eksekusi terbaca utuh tanpa terpotong.

---

## B. Langkah-Langkah Pelaksanaan & Panduan Screenshot

### Langkah 1: Mengamati Rencana Eksekusi Query Sederhana (Tabel Lokal)
> 📍 **Jalankan di:** `Server A` > `db_akademik` > `Query Tool`

```sql
EXPLAIN
SELECT *
FROM mahasiswa;
```

> 📸 **Ambil Screenshot (SS 6.1):** Pastikan terlihat operasi `Seq Scan on mahasiswa` beserta `cost` dan `rows`.

**Referensi Output:**
```text
                          QUERY PLAN                          
--------------------------------------------------------------
 Seq Scan on mahasiswa  (cost=0.00..11.60 rows=160 width=462)
(1 row)
```

---

### Langkah 2: Mengamati Rencana Eksekusi Query Remote
> 📍 **Jalankan di:** `Server A` > `db_akademik` > `Query Tool`

```sql
EXPLAIN (VERBOSE)
SELECT *
FROM nilai;
```

> 📸 **Ambil Screenshot (SS 6.2):** Pastikan terlihat `Foreign Scan on public.nilai`, baris `Output`, dan `Remote SQL`.

**Referensi Output:**
```text
                                QUERY PLAN                                
--------------------------------------------------------------------------
 Foreign Scan on public.nilai  (cost=100.00..118.01 rows=267 width=282)
   Output: id_nilai, nim, mata_kuliah, nilai
   Remote SQL: SELECT id_nilai, nim, mata_kuliah, nilai FROM public.nilai
(3 rows)
```

---

### Langkah 3: Mengamati Rencana Eksekusi JOIN
> 📍 **Jalankan di:** `Server A` > `db_akademik` > `Query Tool`

```sql
EXPLAIN (VERBOSE)
SELECT
    m.nim,
    m.nama,
    n.nilai
FROM mahasiswa m
JOIN nilai n
ON m.nim = n.nim;
```

> 📸 **Ambil Screenshot (SS 6.3):** Pastikan terlihat keseluruhan 11 baris `QUERY PLAN` (`Hash Join`, `Foreign Scan`, `Remote SQL`, dan `Seq Scan`).

**Referensi Output:**
```text
                                    QUERY PLAN                                     
-----------------------------------------------------------------------------------
 Hash Join  (cost=113.60..155.47 rows=780 width=278)
   Output: m.nim, m.nama, n.nilai
   Inner Unique: true
   Hash Cond: ((n.nim)::text = (m.nim)::text)
   ->  Foreign Scan on public.nilai n  (cost=100.00..139.25 rows=975 width=60)
         Output: n.id_nilai, n.nim, n.mata_kuliah, n.nilai
         Remote SQL: SELECT nim, nilai FROM public.nilai
   ->  Hash  (cost=11.60..11.60 rows=160 width=266)
         Output: m.nim, m.nama
         ->  Seq Scan on public.mahasiswa m  (cost=0.00..11.60 rows=160 width=266)
               Output: m.nim, m.nama
(11 rows)
```

---

### Langkah 4: Mengamati Query dengan Filter (`WHERE n.nilai >= 85`)
> 📍 **Jalankan di:** `Server A` > `db_akademik` > `Query Tool`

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

> 📸 **Ambil Screenshot (SS 6.4):** Pastikan terlihat `Remote SQL: SELECT nim, nilai FROM public.nilai WHERE ((nilai >= 85::numeric))` serta penurunan `cost` (`155.47` → `143.16`) dan `rows` (`780` → `260`).

**Referensi Output:**
```text
                                       QUERY PLAN                                       
----------------------------------------------------------------------------------------
 Hash Join  (cost=113.60..143.16 rows=260 width=278)
   Output: m.nim, m.nama, n.nilai
   Inner Unique: true
   Hash Cond: ((n.nim)::text = (m.nim)::text)
   ->  Foreign Scan on public.nilai n  (cost=100.00..128.69 rows=325 width=60)
         Output: n.id_nilai, n.nim, n.mata_kuliah, n.nilai
         Remote SQL: SELECT nim, nilai FROM public.nilai WHERE ((nilai >= 85::numeric))
   ->  Hash  (cost=11.60..11.60 rows=160 width=266)
         Output: m.nim, m.nama
         ->  Seq Scan on public.mahasiswa m  (cost=0.00..11.60 rows=160 width=266)
               Output: m.nim, m.nama
(11 rows)
```

---

## C. Langkah 5: Identifikasi Informasi Eksekusi

| Informasi | Keterangan | Pengamatan pada Praktikum 6 |
| :--- | :--- | :--- |
| **`Foreign Scan`** | Operasi membaca data dari *foreign table*. | Muncul pada `public.nilai` dengan *startup cost* `100.00` (overhead koneksi/komunikasi ke Server B). |
| **`Seq Scan`** | Operasi membaca tabel lokal secara berurutan. | Muncul pada tabel `mahasiswa` (`cost=0.00..11.60`). |
| **`Hash Join`** | Operasi penggabungan menggunakan tabel hash di memori. | Server A membangun tabel hash dari `mahasiswa`, lalu mencocokkan hasil `Foreign Scan` dari `nilai`. |
| **`Nested Loop`** | Operasi JOIN dengan perulangan bersarang. | Tidak dipilih pada kueri ini karena `Hash Join` lebih efisien untuk struktur data tanpa indeks pada join key. |
| **`Cost`** | Estimasi biaya internal optimizer (bukan milidetik). | Total cost JOIN turun dari `155.47` (tanpa filter) menjadi `143.16` (dengan filter `nilai >= 85`). |
| **`Rows`** | Estimasi jumlah baris keluaran. | Estimasi `Foreign Scan` turun dari `975` menjadi `325` baris ketika filter diterapkan. |
| **`Remote SQL`** | Query aktual yang dikirim ke Server B. | Pada Langkah 4 terlihat `WHERE ((nilai >= 85::numeric))` dan hanya kolom `nim, nilai` yang diambil (*Selection & Projection Pushdown*). |

---

**Selanjutnya:** Lanjutkan ke **[praktikum_7.md](praktikum_7.md)** untuk menambahkan 10.000 data dan menguji performa aktual dengan `EXPLAIN ANALYZE`.
