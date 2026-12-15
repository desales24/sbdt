# Praktikum 7: Membandingkan Performa Query Menggunakan `EXPLAIN ANALYZE`

## A. Tujuan
Mengukur waktu perencanaan (*Planning Time*) dan waktu eksekusi aktual (*Execution Time*) pada dataset berukuran lebih besar (10.005 baris) serta menganalisis pengaruh strategi penyaringan dan `JOIN` terhadap performa.

> **Perhatian:** Pada praktikum ini Anda akan berpindah antara **Server A (`db_akademik`)** dan **Server B (`db_nilai`)**. Ikuti penanda lokasi di setiap langkah dan jalankan perintah `INSERT` **hanya satu kali** agar data tidak ganda.

---

## B. Langkah-Langkah Pelaksanaan & Panduan Screenshot

### Langkah 1: Menambahkan 10.000 Data Mahasiswa
> 📍 **Jalankan di:** `Server A` > `db_akademik` > `Query Tool` *(jalankan 1x saja)*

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

---

### Langkah 2: Menambahkan 10.000 Data Nilai
> 📍 **Jalankan di:** `Server B` > `db_nilai` > `Query Tool` *(jalankan 1x saja — jangan dijalankan dua kali karena tidak ada `ON CONFLICT`)*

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
Jalankan kueri pengecekan di masing-masing server:

- 📍 **Pada Server A (`db_akademik` > `Query Tool`):**
  ```sql
  SELECT COUNT(*)
  FROM mahasiswa;
  ```
- 📍 **Pada Server B (`db_nilai` > `Query Tool`):**
  ```sql
  SELECT COUNT(*)
  FROM nilai;
  ```

> 📸 **Ambil Screenshot (SS 7.1a & SS 7.1b):** Ambil tangkapan layar hasil `COUNT(*)` pada **Server A** (`db_akademik`) dan **Server B** (`db_nilai`) yang sama-sama menunjukkan angka **`10005`**.

---

### Langkah 4: Mengukur Query Tanpa Filter
> 📍 **Jalankan di:** `Server A` > `db_akademik` > `Query Tool`  
> *(Lebarkan kolom `QUERY PLAN` agar `Planning Time` dan `Execution Time` terlihat utuh)*

```sql
EXPLAIN ANALYZE
SELECT *
FROM nilai;
```

> 📸 **Ambil Screenshot (SS 7.2):** Pastikan terlihat jumlah baris aktual (`rows=10005`), **`Planning Time`**, dan **`Execution Time`**. Catat kedua nilai waktu tersebut!

---

### Langkah 5: Mengukur Query dengan Filter (`nilai >= 90`)
> 📍 **Jalankan di:** `Server A` > `db_akademik` > `Query Tool`

```sql
EXPLAIN ANALYZE
SELECT
    nim,
    nilai
FROM nilai
WHERE nilai >= 90;
```

> 📸 **Ambil Screenshot (SS 7.3):** Pastikan terlihat jumlah baris aktual (`rows=2683`), **`Planning Time`**, dan **`Execution Time`**. Catat kedua nilai waktu tersebut (akan dipakai lagi sebagai pembanding "Sebelum optimasi" di Praktikum 8)!

---

### Langkah 6: Mengukur Query JOIN (`nilai >= 90`)
> 📍 **Jalankan di:** `Server A` > `db_akademik` > `Query Tool`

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

> 📸 **Ambil Screenshot (SS 7.4):** Pastikan terlihat seluruh baris rencana eksekusi (`Hash Join`, `Foreign Scan`, `Hash`, `Seq Scan`), **`Planning Time`**, dan **`Execution Time`**. Catat kedua nilai waktu tersebut!

---

## C. Langkah 7: Membandingkan Hasil Pengujian

> [!IMPORTANT]
> **Aturan Modul:** Jangan mengisi waktu eksekusi dengan angka perkiraan. Isikan tabel di bawah menggunakan angka **Planning Time** dan **Execution Time aktual** yang muncul di layar pgAdmin Anda pada SS 7.2, SS 7.3, dan SS 7.4.

### Tabel Dokumentasi Pengujian (Isi Sesuai Hasil Screenshot Anda):

| No. | Jenis Query | Planning Time | Execution Time |
| :---: | :--- | :---: | :---: |
| 1 | `SELECT` seluruh data remote (Langkah 4) | `... ms` | `... ms` |
| 2 | `SELECT` dengan filter `nilai >= 90` (Langkah 5) | `... ms` | `... ms` |
| 3 | `JOIN` lokal dan remote `nilai >= 90` (Langkah 6) | `... ms` | `... ms` |

### Poin Analisis yang Dapat Diamati:
1. **Perbandingan Query 1 vs Query 2:** Query tanpa filter menarik seluruh `4` kolom dan `10.005` baris dari Server B melalui jaringan, sedangkan Query 2 hanya menarik `2` kolom (`nim`, `nilai`) dan `2.683` baris yang memenuhi kondisi `nilai >= 90`. Pengurangan jumlah kolom (*Projection Pushdown*) dan baris (*Selection Pushdown*) secara signifikan menurunkan biaya transfer jaringan sehingga *Execution Time* menjadi lebih cepat.
2. **Perbandingan Query 2 vs Query 3:** Query 3 (`JOIN`) umumnya sedikit lebih lama dibanding Query 2 karena selain mengambil `2.683` baris dari Server B, Server A juga melakukan `Seq Scan` terhadap `10.005` baris lokal tabel `mahasiswa` dan membangun tabel hash di memori sebelum melakukan `Hash Join`.

---

**Selanjutnya:** Lanjutkan ke **[praktikum_8.md](praktikum_8.md)** untuk menambahkan index pada Server B dan mengaktifkan `use_remote_estimate` pada Server A.
