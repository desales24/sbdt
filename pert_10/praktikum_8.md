# Praktikum 8: Mengoptimalkan Query Menggunakan Index dan Konfigurasi `postgres_fdw`

## A. Tujuan
Memahami pengaruh pembuatan index pada tabel remote, pembaruan statistik tabel (`ANALYZE`), serta konfigurasi `use_remote_estimate` pada `postgres_fdw` terhadap rencana eksekusi dan performa kueri terdistribusi.

> **Perhatian:** Ikuti penanda **Server A (`db_akademik`)** vs **Server B (`db_nilai`)** dengan teliti agar index dan opsi FDW dibuat pada server yang tepat.

---

## B. Langkah-Langkah Pelaksanaan & Panduan Screenshot

### Langkah 1: Membuat Index pada Tabel Remote
> 📍 **Jalankan di:** `Server B` > `db_nilai` > `Query Tool` *(jalankan 1x saja)*

```sql
CREATE INDEX idx_nilai_nim
ON nilai(nim);

CREATE INDEX idx_nilai_nilai
ON nilai(nilai);
```

Untuk memverifikasi bahwa kedua index telah terbuat pada tabel `nilai`, jalankan di **Server B (`db_nilai`)**:
```sql
SELECT indexname, indexdef
FROM pg_indexes
WHERE tablename = 'nilai';
```

> 📸 **Ambil Screenshot (SS 8.1):** Tampilkan daftar index (`nilai_pkey`, `idx_nilai_nim`, `idx_nilai_nilai`) dari hasil query `pg_indexes` di atas (atau dari panel kiri pgAdmin: **Server B > `db_nilai` > Schemas > public > Tables > `nilai` > Indexes**).

---

### Langkah 2: Memperbarui Statistik Tabel (`ANALYZE`)
- 📍 **Pada Server B (`db_nilai` > `Query Tool`):**
  ```sql
  ANALYZE nilai;
  ```
- 📍 **Pada Server A (`db_akademik` > `Query Tool`):**
  ```sql
  ANALYZE mahasiswa;
  ```

---

### Langkah 3: Menguji Query dengan Kondisi Pencarian (Setelah Index)
> 📍 **Jalankan di:** `Server A` > `db_akademik` > `Query Tool`

```sql
EXPLAIN (ANALYZE, VERBOSE)
SELECT
    nim,
    nilai
FROM nilai
WHERE nilai >= 90;
```

> 📸 **Ambil Screenshot (SS 8.2a):** Pastikan terlihat **`Remote SQL`**, **`Planning Time`**, dan **`Execution Time`** pada **Server A**. Catat nilai waktu ini untuk baris **"Setelah index"** pada tabel Langkah 5!

**Cek Penggunaan Index di Server Remote (Sangat Disarankan untuk Bukti Laporan):**  
Karena dari Server A hanya tampil `Foreign Scan`, jalankan kueri yang sama langsung di **Server B (`db_nilai` > `Query Tool`)** untuk melihat bagaimana Server B mengeksekusinya secara lokal:
```sql
EXPLAIN (ANALYZE, VERBOSE)
SELECT
    nim,
    nilai
FROM nilai
WHERE nilai >= 90;
```

> 📸 **Ambil Screenshot (SS 8.2b – Opsional/Disarankan):** Di **Server B**, akan terlihat rencana eksekusi berubah menjadi **`Bitmap Index Scan on idx_nilai_nilai`** + **`Bitmap Heap Scan`** (sebagai bukti nyata bahwa index di Server B benar-benar dipakai!).

---

### Langkah 4: Mengatur Estimasi Biaya Remote (`use_remote_estimate`)
> 📍 **Jalankan di:** `Server A` > `db_akademik` > `Query Tool`

1. Aktifkan opsi `use_remote_estimate` pada foreign server *(jalankan 1x saja)*:
   ```sql
   ALTER SERVER server_nilai
   OPTIONS (
       ADD use_remote_estimate 'true'
   );
   ```

2. Jalankan kembali perintah `EXPLAIN (VERBOSE)` sesuai modul:
   ```sql
   EXPLAIN (VERBOSE)
   SELECT
       nim,
       nilai
   FROM nilai
   WHERE nilai >= 90;
   ```

> 📸 **Ambil Screenshot (SS 8.3a):** Perhatikan angka **`rows`** pada `Foreign Scan` yang berubah drastis menjadi akurat (**`rows=2683`**, bukan lagi `325`) serta perubahan nilai **`cost`**.

3. Untuk melengkapi catatan waktu aktual (*Planning Time* & *Execution Time*) pada tabel Langkah 5, jalankan juga versi `EXPLAIN (ANALYZE, VERBOSE)`:
   ```sql
   EXPLAIN (ANALYZE, VERBOSE)
   SELECT
       nim,
       nilai
   FROM nilai
   WHERE nilai >= 90;
   ```

> 📸 **Ambil Screenshot (SS 8.3b):** Catat **`Planning Time`** dan **`Execution Time`** aktual saat `use_remote_estimate` aktif untuk mengisi baris ketiga pada tabel Langkah 5!

---

## C. Langkah 5: Tabel Perbandingan & Analisis Hasil Optimasi

### Tabel Pengujian Aktual (`SELECT nim, nilai FROM nilai WHERE nilai >= 90`)
Isikan tabel berikut berdasarkan hasil screenshot aktual yang Anda peroleh dari **SS 7.3**, **SS 8.2a/8.2b**, dan **SS 8.3a/8.3b**:

| Pengujian | Planning Time | Execution Time | Jenis Scan |
| :--- | :---: | :---: | :--- |
| **Sebelum optimasi** *(dari SS 7.3)* | `... ms` | `... ms` | `Foreign Scan` *(Server B: `Seq Scan`)* |
| **Setelah index** *(dari SS 8.2)* | `... ms` | `... ms` | `Foreign Scan` *(Server B: `Bitmap Index Scan` / `Bitmap Heap Scan`)* |
| **Remote estimate aktif** *(dari SS 8.3)* | `... ms` | `... ms` | `Foreign Scan` *(estimasi `rows=2683` akurat)* |

---

### Pertanyaan Analisis & Panduan Jawaban

**1. Apakah penggunaan index memengaruhi rencana eksekusi?**  
- **Ya, pada sisi server penyimpanan data (Server B).** Setelah index `idx_nilai_nilai` dibuat dan `ANALYZE nilai;` dijalankan, planner PostgreSQL di Server B beralih dari `Seq Scan` (memindai seluruh 10.005 baris) menjadi menggunakan index (`Bitmap Index Scan on idx_nilai_nilai` + `Bitmap Heap Scan`). Di Server A (*coordinator*), node eksekusi tetap tampil sebagai `Foreign Scan` karena pemrosesan index dieksekusi secara remote oleh Server B.

**2. Apakah penggunaan index selalu mempercepat query?**  
- **Tidak selalu.** Pada kondisi `nilai >= 90`, jumlah data yang lolos mencapai **2.683 dari 10.005 baris (~26,8%)** sehingga selektivitasnya tergolong rendah. Pada tabel ukuran ~10 ribu baris, selisih eksekusi di Server B antara `Seq Scan` dan `Bitmap Heap Scan` sangat kecil, sementara waktu total di Server A lebih banyak dipengaruhi oleh latensi dan transfer jaringan 2.683 baris lewat FDW. Selain itu, index menambah beban penulisan saat `INSERT`/`UPDATE`/`DELETE`.

**3. Apa pengaruh `use_remote_estimate` terhadap perencanaan query?**  
- Dengan `use_remote_estimate 'true'`, Server A mengirimkan perintah `EXPLAIN` ke Server B **saat tahap perencanaan** untuk mendapatkan estimasi biaya (`cost`) dan jumlah baris (`rows`) aktual dari server remote.
  - **Manfaat:** Estimasi baris pada Server A menjadi sangat akurat (`rows=2683` alih-alih `rows=325`), membantu optimizer memilih strategi `JOIN` yang lebih tepat pada kueri kompleks.
  - **Trade-off:** Menambah komunikasi jaringan di tahap perencanaan sehingga **`Planning Time` meningkat**.

**4. Mengapa biaya komunikasi jaringan perlu diperhatikan dalam optimasi query terdistribusi?**  
- Pada sistem terdistribusi, latensi jaringan dan besarnya volume data (*payload*) yang ditransfer antarserver jauh lebih mahal daripada pembacaan memori/disk lokal. Oleh karena itu, optimasi kueri terdistribusi harus menyeimbangkan pengurangan *Data Transfer Cost* (*Selection Pushdown*, *Projection Pushdown*) dengan overhead komunikasi perencanaan (`use_remote_estimate`).
