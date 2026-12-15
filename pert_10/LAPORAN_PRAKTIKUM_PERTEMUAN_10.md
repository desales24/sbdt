# LAPORAN PRAKTIKUM
# SISTEM BASIS DATA TERDISTRIBUSI
### MODUL PERTEMUAN 10: QUERY PROCESSING DAN QUERY OPTIMIZATION TERDISTRIBUSI (PRAKTIKUM 5 – 8) MENGGUNAKAN POSTGRESQL

<p align="center">
  <img src="praktikum/logo_esa_unggul.png" width="180" alt="Logo Universitas Esa Unggul">
</p>

| Identitas Mahasiswa | Keterangan |
| :--- | :--- |
| **Nama** | Fransiskus Desales Bayu Priatmoko |
| **NIM** | 20230801109 |

**PROGRAM STUDI TEKNIK INFORMATIKA**  
**FAKULTAS ILMU KOMPUTER**  
**UNIVERSITAS ESA UNGGUL**  
**TAHUN 2026**  

---

## Praktikum 5: Menerapkan Distributed Join

*Perintah dijalankan pada Server A (`db_akademik`):*

**Langkah 1: Melakukan INNER JOIN**
```sql
SELECT
    m.nim,
    m.nama,
    n.nilai
FROM mahasiswa m
INNER JOIN nilai n
ON m.nim = n.nim;
```
![INNER JOIN](dokumentasi/INNER%20JOIN.png)  
*Gambar 5.1: Hasil eksekusi INNER JOIN tabel lokal mahasiswa dan foreign table nilai pada Server A*

**Langkah 2: Melakukan LEFT JOIN**
```sql
SELECT
    m.nim,
    m.nama,
    n.nilai
FROM mahasiswa m
LEFT JOIN nilai n
ON m.nim = n.nim;
```
![LEFT JOIN](dokumentasi/LEFT%20JOIN.png)  
*Gambar 5.2: Hasil eksekusi LEFT JOIN tabel lokal mahasiswa dan foreign table nilai pada Server A*

**Langkah 3: Menampilkan mahasiswa dengan nilai minimal 80**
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
![Mahasiswa dengan Nilai Minimal 80](dokumentasi/Menampilkan%20Mahasiswa%20dengan%20Nilai%20Minimal%2080.png)  
*Gambar 5.3: Hasil eksekusi kueri mahasiswa dengan nilai >= 80 (4 baris data)*

**Langkah 4: Menampilkan rata-rata nilai mahasiswa per program studi**
```sql
SELECT
    m.prodi,
    AVG(n.nilai) AS rata_rata
FROM mahasiswa m
JOIN nilai n
ON m.nim = n.nim
GROUP BY m.prodi;
```
![Rata-Rata Nilai per Program Studi](dokumentasi/Menampilkan%20Rata-Rata%20Nilai%20Mahasiswa%20per%20Program%20Studi.png)  
*Gambar 5.4: Hasil perhitungan rata-rata nilai per program studi menggunakan AVG dan GROUP BY*

### Langkah 5: Analisis Hasil Query

**1. Perbandingan hasil INNER JOIN dan LEFT JOIN:**  
Pada pengujian menggunakan 5 data awal, seluruh mahasiswa di tabel lokal `mahasiswa` (Server A) telah memiliki pasangan data nilai pada tabel remote `nilai` (Server B), sehingga hasil `INNER JOIN` (Gambar 5.1) dan `LEFT JOIN` (Gambar 5.2) sama-sama menampilkan 5 baris data yang identik. Namun, apabila terdapat suatu mahasiswa di tabel `mahasiswa` yang belum memiliki data nilai di tabel `nilai`, maka `INNER JOIN` tidak akan menampilkan mahasiswa tersebut karena tidak memiliki kecocokan `nim` di kedua tabel. Sebaliknya, `LEFT JOIN` tetap menampilkan seluruh baris dari tabel kiri (`mahasiswa`), dengan kolom `n.nilai` terisi nilai `NULL` bagi mahasiswa yang belum memiliki nilai.

**2. Analisis mekanisme eksekusi Distributed Join:**  
Sesuai catatan teknis pada modul, PostgreSQL dapat melakukan *join pushdown* apabila tabel-tabel yang digabungkan berasal dari *foreign server* yang sama. Karena pada skenario ini `JOIN` dilakukan antara tabel lokal (`mahasiswa` di Server A) dan *foreign table* (`nilai` di Server B), maka Server A berperan menarik kolom yang dibutuhkan dari Server B melalui `postgres_fdw` dan mengeksekusi penggabungan (`JOIN`) serta agregasi (`GROUP BY`) di Server A.

---

## Praktikum 6: Menganalisis Query Optimization Menggunakan EXPLAIN

*Perintah dijalankan pada Server A (`db_akademik`) sebelum penambahan 10.000 data:*

**Langkah 1: Mengamati rencana eksekusi query sederhana (tabel lokal)**
```sql
EXPLAIN
SELECT *
FROM mahasiswa;
```
![EXPLAIN Tabel Lokal](dokumentasi/Mengamati%20Rencana%20Eksekusi%20Query%20Sederhana%20(Tabel%20Lokal).png)  
*Gambar 6.1: Hasil EXPLAIN pada tabel lokal mahasiswa menggunakan Seq Scan*

**Langkah 2: Mengamati rencana eksekusi query remote**
```sql
EXPLAIN (VERBOSE)
SELECT *
FROM nilai;
```
![EXPLAIN Query Remote](dokumentasi/Mengamati%20Rencana%20Eksekusi%20Query%20Remote.png)  
*Gambar 6.2: Hasil EXPLAIN (VERBOSE) pada foreign table nilai menggunakan Foreign Scan*

**Langkah 3: Mengamati rencana eksekusi JOIN**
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
![EXPLAIN JOIN](dokumentasi/Mengamati%20Rencana%20Eksekusi%20JOIN.png)  
*Gambar 6.3: Rencana eksekusi EXPLAIN (VERBOSE) kueri Distributed JOIN (Hash Join)*

**Langkah 4: Mengamati query dengan filter**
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
![EXPLAIN JOIN dengan Filter](dokumentasi/Mengamati%20Query%20dengan%20Filter%20(`WHERE%20n.nilai%20=%2085`).png)  
*Gambar 6.4: Rencana eksekusi EXPLAIN (VERBOSE) JOIN dengan filter nilai >= 85*

### Langkah 5: Identifikasi Informasi Eksekusi

| Informasi | Keterangan | Hasil Pengamatan pada Praktikum 6 |
| :--- | :--- | :--- |
| **Foreign Scan** | Operasi membaca data dari foreign table | Muncul pada pembacaan tabel `public.nilai` dengan startup cost `100.00` (overhead koneksi jaringan ke Server B). |
| **Seq Scan** | Operasi membaca tabel secara berurutan | Muncul pada tabel lokal `mahasiswa` (`cost=0.00..11.60 rows=160`). |
| **Hash Join** | Operasi JOIN menggunakan tabel hash di memori | Dipilih pada Langkah 3 & 4: Server A membuat `Hash` dari `mahasiswa` lalu mencocokkan hasil `Foreign Scan` `nilai`. |
| **Nested Loop** | Operasi JOIN dengan perulangan | Tidak dipilih pada rencana ini karena `Hash Join` dinilai lebih efisien oleh optimizer PostgreSQL. |
| **Cost** | Estimasi biaya eksekusi internal optimizer | Total cost JOIN turun dari `155.47` (tanpa filter) menjadi `143.16` (dengan filter `WHERE n.nilai >= 85`). |
| **Rows** | Estimasi jumlah baris keluaran | Estimasi baris pada `Foreign Scan` turun dari `975` baris menjadi `325` baris saat kondisi `WHERE` ditambahkan. |
| **Remote SQL** | Query yang dikirim ke server remote | Pada Langkah 4 terlihat `SELECT nim, nilai FROM public.nilai WHERE ((nilai >= 85::numeric))`, membuktikan *Selection Pushdown* dan *Projection Pushdown*. |

---

## Praktikum 7: Membandingkan Performa Query Menggunakan EXPLAIN ANALYZE

### 1. Penambahan dan Verifikasi 10.000 Data Uji

**Langkah 1: Menambahkan 10.000 data mahasiswa pada Server A (`db_akademik`)**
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

**Langkah 2: Menambahkan 10.000 data nilai pada Server B (`db_nilai`)**
```sql
INSERT INTO nilai
(nim, mata_kuliah, nilai)
SELECT
    'MHS' || i,
    'Basis Data',
    (60 + (i % 41))::NUMERIC(5,2)
FROM generate_series(1, 10000) AS i;
```

**Langkah 3: Memeriksa jumlah data pada Server A dan Server B**
```sql
-- Pada Server A (db_akademik):
SELECT COUNT(*) FROM mahasiswa;

-- Pada Server B (db_nilai):
SELECT COUNT(*) FROM nilai;
```
![Cek Jumlah Data Server A](dokumentasi/Memeriksa%20Jumlah%20Data%20serve%20a.png)  
*Gambar 7.1: Verifikasi jumlah data pada Server A (`db_akademik`) sebanyak 10005 baris*

![Cek Jumlah Data Server B](dokumentasi/Memeriksa%20Jumlah%20Data%20server%20b.png)  
*Gambar 7.2: Verifikasi jumlah data pada Server B (`db_nilai`) sebanyak 10005 baris*

### 2. Pengukuran Performa Query pada Server A (`db_akademik`)

**Langkah 4: Mengukur query tanpa filter**
```sql
EXPLAIN ANALYZE
SELECT *
FROM nilai;
```
![Query Tanpa Filter](dokumentasi/Mengukur%20Query%20Tanpa%20Filter.png)  
*Gambar 7.3: Hasil EXPLAIN ANALYZE SELECT * FROM nilai (`Planning Time: 2.134 ms`, `Execution Time: 40.979 ms`)*

**Langkah 5: Mengukur query dengan filter (`nilai >= 90`)**
```sql
EXPLAIN ANALYZE
SELECT
    nim,
    nilai
FROM nilai
WHERE nilai >= 90;
```
![Query dengan Filter](dokumentasi/Mengukur%20Query%20dengan%20Filter%20(`nilai%20=%2090`).png)  
*Gambar 7.4: Hasil EXPLAIN ANALYZE dengan filter nilai >= 90 (`Planning Time: 0.347 ms`, `Execution Time: 11.960 ms`)*

**Langkah 6: Mengukur query JOIN (`nilai >= 90`)**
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
![Query JOIN dengan Filter](dokumentasi/Mengukur%20Query%20JOIN%20(`nilai%20=%2090`).png)  
*Gambar 7.5: Hasil EXPLAIN ANALYZE JOIN lokal dan remote dengan filter nilai >= 90 (`Planning Time: 2.062 ms`)*

### Langkah 7: Perbandingan Hasil Pengujian

| No. | Jenis Query | Planning Time | Execution Time |
| :---: | :--- | :---: | :--- |
| 1 | `SELECT` seluruh data remote (Langkah 4) | `2.134 ms` | `40.979 ms` |
| 2 | `SELECT` dengan filter `nilai >= 90` (Langkah 5) | `0.347 ms` | `11.960 ms` |
| 3 | `JOIN` lokal dan remote `nilai >= 90` (Langkah 6) | `2.062 ms` | Baris ke-8 terpotong scroll pada gambar (`Hash Join actual time: 4.824..10.976 ms`; total query runtime pgAdmin: `79 msec`) |

Analisis Perbandingan Performa:
- Kueri `SELECT * FROM nilai` tanpa filter mentransfer seluruh 4 kolom dan `10.005` baris dari Server B sehingga memerlukan *Execution Time* sebesar `40.979 ms`.
- Kueri dengan filter `WHERE nilai >= 90` hanya meminta 2 kolom (`nim`, `nilai`) dan menyaring baris langsung di Server B menjadi `2.683` baris aktual, sehingga *Execution Time* turun menjadi `11.960 ms` (~3,4 kali lebih cepat).
- Kueri `JOIN` menggabungkan `2.683` baris hasil `Foreign Scan` (`6.249 ms`) dengan `10.005` baris lokal tabel `mahasiswa` (`Seq Scan 2.689 ms`, pembentukan Hash table `664 kB` dalam `4.079 ms`), menyelesaikan `Hash Join` pada `10.976 ms` dengan total runtime pgAdmin `79 msec`.

---

## Praktikum 8: Mengoptimalkan Query Menggunakan Index dan Konfigurasi `postgres_fdw`

**Langkah 1: Membuat index pada tabel remote (Server B – `db_nilai`)**
```sql
CREATE INDEX idx_nilai_nim
ON nilai(nim);

CREATE INDEX idx_nilai_nilai
ON nilai(nilai);

-- Verifikasi daftar index pada tabel nilai:
SELECT indexname, indexdef
FROM pg_indexes
WHERE tablename = 'nilai';
```
![Index pada Tabel Remote](dokumentasi/Membuat%20Index%20pada%20Tabel%20Remote.png)  
*Gambar 8.1: Daftar index yang terbentuk pada tabel nilai di Server B (`nilai_pkey`, `idx_nilai_nim`, `idx_nilai_nilai`)*

**Langkah 2: Memperbarui statistik tabel pada Server B dan Server A**
```sql
-- Pada Server B (db_nilai):
ANALYZE nilai;

-- Pada Server A (db_akademik):
ANALYZE mahasiswa;
```

**Langkah 3: Menguji query dengan kondisi pencarian setelah index (Server A – `db_akademik`)**
```sql
EXPLAIN (ANALYZE, VERBOSE)
SELECT
    nim,
    nilai
FROM nilai
WHERE nilai >= 90;
```
![Uji Setelah Index Bagian 1](dokumentasi/Menguji%20Query%20dengan%20Kondisi%20Pencarian%20(Setelah%20Index)%20bagian%201.png)  
*Gambar 8.2: Pengujian setelah index eksekusi ke-1 (`Planning Time: 5.791 ms`, `Execution Time: 25.620 ms`)*

![Uji Setelah Index Bagian 2](dokumentasi/Menguji%20Query%20dengan%20Kondisi%20Pencarian%20(Setelah%20Index)%20bagian%202.png)  
*Gambar 8.3: Pengujian setelah index eksekusi ke-2 / warm cache (`Planning Time: 0.224 ms`, `Execution Time: 8.320 ms`)*

**Langkah 4: Mengatur estimasi biaya remote (`use_remote_estimate`) pada Server A**
```sql
ALTER SERVER server_nilai
OPTIONS (
    ADD use_remote_estimate 'true'
);

EXPLAIN (VERBOSE)
SELECT
    nim,
    nilai
FROM nilai
WHERE nilai >= 90;
```
![use_remote_estimate Bagian 1](dokumentasi/Mengatur%20Estimasi%20Biaya%20Remote%20(`use_remote_estimate`)%20bagian%201.png)  
*Gambar 8.4: Hasil EXPLAIN (VERBOSE) setelah use_remote_estimate aktif (estimasi akurat `rows=2683`, `cost=157.08..318.28`)*

Selanjutnya dilakukan pengukuran waktu aktual dengan `EXPLAIN (ANALYZE, VERBOSE)` setelah `use_remote_estimate` aktif:
```sql
EXPLAIN (ANALYZE, VERBOSE)
SELECT
    nim,
    nilai
FROM nilai
WHERE nilai >= 90;
```
![use_remote_estimate Bagian b](dokumentasi/Mengatur%20Estimasi%20Biaya%20Remote%20(`use_remote_estimate`)%20bagian%20b.png)  
*Gambar 8.5: Hasil EXPLAIN (ANALYZE, VERBOSE) setelah use_remote_estimate aktif (`Planning Time: 0.867 ms`, `Execution Time: 4.994 ms`)*

### Langkah 5: Menganalisis Hasil Optimasi

| Pengujian | Planning Time | Execution Time | Jenis Scan |
| :--- | :---: | :---: | :--- |
| Sebelum optimasi (Praktikum 7 Langkah 5) | `0.347 ms` | `11.960 ms` | `Foreign Scan` *(estimasi lokal `rows=325`, `cost=100.00..128.69`)* |
| Setelah index (eksekusi ke-1) | `5.791 ms` | `25.620 ms` | `Foreign Scan` *(estimasi lokal `rows=325`, Remote SQL `WHERE nilai >= 90`)* |
| Setelah index (eksekusi ke-2 / warm) | `0.224 ms` | `8.320 ms` | `Foreign Scan` *(estimasi lokal `rows=325`, Remote SQL `WHERE nilai >= 90`)* |
| Remote estimate aktif | `0.867 ms` | `4.994 ms` | `Foreign Scan` *(estimasi remote akurat `rows=2683`, `cost=157.08..318.28`)* |

### Jawaban Pertanyaan Analisis:

**1. Apakah penggunaan index memengaruhi rencana eksekusi?**  
Ya, pada sisi server penyimpanan data (Server B). Ketika index `idx_nilai_nilai` dibuat dan statistik diperbarui dengan `ANALYZE nilai`, optimizer PostgreSQL di Server B dapat memilih rencana berbasis index (seperti *Bitmap Index Scan* / *Index Scan*) dibandingkan pemindaian berurutan (`Seq Scan`) saat mengeksekusi *Remote SQL* yang dikirim oleh Server A. Namun pada output `EXPLAIN` di Server A, operator tetap tertulis sebagai `Foreign Scan` karena eksekusi index berlangsung secara internal di Server B.

**2. Apakah penggunaan index selalu mempercepat query?**  
Tidak selalu. Pada pengujian ini, kondisi `WHERE nilai >= 90` mengembalikan `2.683` dari `10.005` baris (~26,8% data), sehingga selektivitasnya cukup rendah dan selisih waktu eksekusi index vs `Seq Scan` pada tabel berukuran 10 ribu baris tergolong kecil. Selain itu, total waktu eksekusi pada kueri terdistribusi juga dipengaruhi oleh overhead koneksi jaringan dan kondisi cache (terlihat pada eksekusi awal `25.620 ms` sebelum cache hangat vs `8.320 ms` saat eksekusi kedua). Pada tabel yang sangat kecil atau operasi tulis intensif, index juga menambah overhead penyimpanan dan pemeliharaan.

**3. Apa pengaruh `use_remote_estimate` terhadap perencanaan query?**  
Mengaktifkan `use_remote_estimate 'true'` membuat *query planner* Server A meminta estimasi biaya dan jumlah baris secara langsung ke Server B pada tahap perencanaan. Dampaknya, estimasi optimizer menjadi jauh lebih akurat (pada Gambar 8.4 dan 8.5, perkiraan baris berubah dari tebakan lokal yang keliru yaitu `rows=325` menjadi `rows=2683` yang tepat sesuai jumlah baris aktual, dengan `cost=157.08..318.28`). *Trade-off*-nya adalah bertambahnya komunikasi jaringan saat fase *planning* sehingga *Planning Time* naik dibandingkan cache lokal tanpa *remote estimate* (`0.867 ms` vs `0.224 ms`).

**4. Mengapa biaya komunikasi jaringan perlu diperhatikan dalam optimasi query terdistribusi?**  
Dalam sistem basis data terdistribusi, pengiriman data melalui jaringan memiliki latensi dan konsumsi *bandwidth* yang jauh lebih mahal dibandingkan pemrosesan di memori atau disk lokal. Seperti terlihat pada Praktikum 7, pengurangan jumlah kolom dan baris yang ditransfer melalui *Selection Pushdown* dan *Projection Pushdown* mampu memangkas *Execution Time* dari `40.979 ms` menjadi `11.960 ms`. Oleh sebab itu, optimasi kueri terdistribusi harus memperhitungkan *Data Transfer Cost* di setiap langkah eksekusi maupun perencanaan (termasuk overhead komunikasi tambahan dari `use_remote_estimate`).
