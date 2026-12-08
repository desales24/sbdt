# Praktikum 6: Menganalisis Query Optimization Menggunakan `EXPLAIN`

## A. Tujuan
Menganalisis rencana eksekusi (*query execution plan*) yang disusun oleh *query optimizer* PostgreSQL 16 serta membandingkan estimasi biaya (*cost*) dan jumlah baris (*rows*) antara kueri lokal, kueri remote, *distributed join*, dan *distributed join* dengan filter.

---

## B. Langkah-Langkah Pelaksanaan
*(Seluruh perintah dieksekusi pada database **`db_akademik`** di **Server A** sebelum penambahan 10.000 data)*

### Langkah 1: Mengamati Rencana Eksekusi Query Sederhana (Tabel Lokal)
```sql
EXPLAIN
SELECT *
FROM mahasiswa;
```

**Hasil Output Aktual:**
```text
                          QUERY PLAN                          
--------------------------------------------------------------
 Seq Scan on mahasiswa  (cost=0.00..11.60 rows=160 width=462)
(1 row)
```

---

### Langkah 2: Mengamati Rencana Eksekusi Query Remote
```sql
EXPLAIN (VERBOSE)
SELECT *
FROM nilai;
```

**Hasil Output Aktual:**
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

**Hasil Output Aktual:**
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

**Hasil Output Aktual:**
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

| Informasi | Keterangan | Temuan Aktual pada Praktikum 6 |
| :--- | :--- | :--- |
| **`Seq Scan`** | Operasi membaca seluruh baris tabel lokal secara berurutan. | Muncul pada tabel `mahasiswa` (`cost=0.00..11.60`). |
| **`Foreign Scan`** | Operasi mengambil data dari *foreign table* di server remote melalui FDW. | Muncul pada `public.nilai` dengan *startup cost* `100.00` (overhead koneksi/komunikasi jaringan). |
| **`Hash Join`** | Operasi penggabungan dua tabel menggunakan tabel hash di memori. | Server A membangun hash dari tabel lokal `mahasiswa`, lalu mencocokkan hasil `Foreign Scan` dari `nilai`. |
| **`Nested Loop`** | Operasi JOIN dengan perulangan bersarang. | Tidak dipilih pada rencana ini karena `Hash Join` lebih efisien untuk menggabungkan kedua himpunan baris tersebut tanpa indeks pada join key. |
| **`Cost`** | Estimasi biaya internal optimizer (`startup..total`), bukan milidetik. | Total cost JOIN tanpa filter: `155.47` -> turun menjadi `143.16` saat diberi filter `nilai >= 85`. |
| **`Rows`** | Perkiraan jumlah baris keluaran oleh optimizer. | Estimasi `Foreign Scan` turun dari `975` baris menjadi `325` baris karena adanya filter. *(Catatan: nilai estimasi default ini masih belum akurat karena statistik/estimasi remote belum diperbarui).* |
| **`Remote SQL`** | Kueri SQL aktual yang dikirim ke Server B. | Pada Langkah 4 terlihat `SELECT nim, nilai FROM public.nilai WHERE ((nilai >= 85::numeric))`, membuktikan **Selection Pushdown** dan **Projection Pushdown** aktif. |
