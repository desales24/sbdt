# Praktikum 4: Mengimplementasikan Query Localization dan Selection Pushdown

## A. Tujuan
Mengurangi jumlah data yang diambil melalui jaringan (*Data Transfer Cost*) dengan melakukan penyaringan data sedekat mungkin ke sumber data aslinya melalui mekanisme **Selection Pushdown** dan **Projection Pushdown**.

---

## B. Konsep Teori Dasar
Dalam sistem basis data terdistribusi:
1. **Selection Pushdown:** Kemampuan *query planner* untuk mendorong kondisi filter (`WHERE`) ke server remote, sehingga baris yang tidak memenuhi kriteria tidak perlu dikirim melalui jaringan.
2. **Projection Pushdown:** Kemampuan untuk hanya meminta kolom-kolom yang benar-benar dibutuhkan oleh kueri, bukan seluruh kolom (`SELECT *`).
3. **Reduksi Biaya Transfer Jaringan (*Data Transfer Cost*):** Menghemat bandwidth jaringan dan mempercepat waktu transmisi data antar server.

---

## C. Langkah-Langkah Pelaksanaan (Langkah 1 s.d. Langkah 4)
*(Seluruh perintah dieksekusi pada database **`db_akademik`** di **Server A**)*

### Langkah 1: Mengambil Seluruh Data Remote (Tanpa Filter)
```sql
SELECT * FROM nilai;
```
*Hasil:* Seluruh 4 kolom dan 5 baris data ditransfer dari Server B ke Server A.

---

### Langkah 2: Mengambil Data Berdasarkan Mata Kuliah
```sql
SELECT
    nim,
    nilai
FROM nilai
WHERE mata_kuliah = 'Basis Data';
```
*Hasil Output:*
```text
     nim     | nilai 
-------------+-------
 20250801136 | 85.00
 20250801223 | 90.00
 20250801083 | 88.00
 20250801084 | 78.00
 20250801105 | 92.00
(5 rows)
```

---

### Langkah 3: Melakukan JOIN dengan Kondisi Filter
Menggabungkan data mahasiswa dengan nilai yang memenuhi syarat `nilai >= 85`:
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
*Hasil Output:*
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

### Langkah 4: Mengamati Rencana Eksekusi Remote (`EXPLAIN VERBOSE`)
Untuk membuktikan apakah filter pushdown berhasil dilakukan oleh PostgreSQL FDW:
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

---

## D. Dokumentasi Bukti Eksekusi Sampai Langkah 4

Sesuai instruksi tugas, screenshot / simpan hasil eksekusi kueri pada Langkah 4:

### Rencana Eksekusi Aktual (Query Plan):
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

## E. Analisis Rencana Eksekusi (Query Plan Analysis)

1. **Bukti Selection Pushdown:**
   Perhatikan atribut `Remote SQL` pada node `Foreign Scan`:
   ```sql
   Remote SQL: SELECT nim, nilai FROM public.nilai WHERE ((nilai >= 85::numeric))
   ```
   Filter `WHERE ((nilai >= 85::numeric))` **tidak** dilakukan di Server A, melainkan didorong dan dieksekusi langsung pada CPU Server B. Hanya baris yang lolos seleksi yang dikirim melalui jaringan.

2. **Bukti Projection Pushdown:**
   Remote SQL hanya meminta kolom `nim, nilai`, bukan `SELECT *` atau kolom yang tidak dibutuhkan (`mata_kuliah` atau `id_nilai`). Hal ini menghemat ukuran payload transmisi (*network bandwidth*).

3. **Mekanisme Join Lokal:**
   Tabel lokal `mahasiswa` dibaca menggunakan `Seq Scan`, lalu dibentuk struktur `Hash` di memori Server A. Data hasil penyaringan dari Server B kemudian digabungkan menggunakan algoritma `Hash Join`.

---

> [!NOTE]
> Rangkaian praktikum untuk **Pertemuan 9** selesai pada Praktikum 4 Langkah 4.  
> Praktikum berikutnya (**Praktikum 5: Distributed Join Lanjutan, Praktikum 6: Analisis EXPLAIN, Praktikum 7: Pengujian Skala Besar EXPLAIN ANALYZE, dan Praktikum 8: Optimasi Indeks & FDW**) akan dilanjutkan pada **Pertemuan 10**.
