# Praktikum 8: Mengoptimalkan Query Menggunakan Index dan Konfigurasi `postgres_fdw`

## A. Tujuan
Memahami pengaruh pembuatan indeks (*index*) pada tabel remote, pembaruan statistik tabel (`ANALYZE`), serta aktivasi opsi `use_remote_estimate` pada `postgres_fdw` terhadap rencana eksekusi, estimasi biaya, dan performa kueri terdistribusi.

---

## B. Langkah-Langkah Pelaksanaan

### Langkah 1: Membuat Index pada Tabel Remote (Server B – `db_nilai`)
Jalankan pada database **`db_nilai`** di **Server B**:
```sql
CREATE INDEX idx_nilai_nim
ON nilai(nim);

CREATE INDEX idx_nilai_nilai
ON nilai(nilai);
```

---

### Langkah 2: Memperbarui Statistik Tabel
**Pada Server B (`db_nilai`):**
```sql
ANALYZE nilai;
```

**Pada Server A (`db_akademik`):**
```sql
ANALYZE mahasiswa;
```

---

### Langkah 3: Menguji Query dengan Kondisi Pencarian (Setelah Index)
Jalankan pada **`db_akademik`** di **Server A**:
```sql
EXPLAIN (ANALYZE, VERBOSE)
SELECT
    nim,
    nilai
FROM nilai
WHERE nilai >= 90;
```

**Hasil Output Aktual pada Server A:**
```text
                                                     QUERY PLAN                                                     
--------------------------------------------------------------------------------------------------------------------
 Foreign Scan on public.nilai  (cost=100.00..128.69 rows=325 width=60) (actual time=1.685..7.408 rows=2683 loops=1)
   Output: nim, nilai
   Remote SQL: SELECT nim, nilai FROM public.nilai WHERE ((nilai >= 90::numeric))
 Planning Time: 1.009 ms
 Execution Time: 18.940 ms
(5 rows)
```

> **Pemeriksaan Rencana Eksekusi pada Server B (`db_nilai`):**  
> Karena `EXPLAIN` pada Server A hanya menampilkan `Foreign Scan` + `Remote SQL`, pemeriksaan langsung di Server B membuktikan apakah index benar-benar dipakai pada sisi remote:
> ```text
>  Bitmap Heap Scan on public.nilai  (cost=57.08..164.62 rows=2683 width=12) (actual time=0.227..0.823 rows=2683 loops=1)
>    Output: nim, nilai
>    Recheck Cond: (nilai.nilai >= '90'::numeric)
>    Heap Blocks: exact=74
>    ->  Bitmap Index Scan on idx_nilai_nilai  (cost=0.00..56.41 rows=2683 width=0) (actual time=0.200..0.204 rows=2683 loops=1)
>          Index Cond: (nilai.nilai >= '90'::numeric)
>  Planning Time: 0.575 ms
>  Execution Time: 1.009 ms
> ```
> Terlihat bahwa di Server B, rencana eksekusi berubah dari `Seq Scan` (`cost=0.00..199.06`, `1.148 ms`) menjadi **`Bitmap Index Scan on idx_nilai_nilai`** + **`Bitmap Heap Scan`** (`cost=57.08..164.62`, `1.009 ms`).

---

### Langkah 4: Mengatur Estimasi Biaya Remote (`use_remote_estimate`)
Jalankan pada **`db_akademik`** di **Server A**:
```sql
ALTER SERVER server_nilai
OPTIONS (
    ADD use_remote_estimate 'true'
);
```

Selanjutnya jalankan kembali:
```sql
EXPLAIN (VERBOSE)
SELECT
    nim,
    nilai
FROM nilai
WHERE nilai >= 90;
```

**Hasil Output Aktual (`EXPLAIN VERBOSE`):**
```text
                                    QUERY PLAN                                    
----------------------------------------------------------------------------------
 Foreign Scan on public.nilai  (cost=157.08..318.28 rows=2683 width=12)
   Output: nim, nilai
   Remote SQL: SELECT nim, nilai FROM public.nilai WHERE ((nilai >= 90::numeric))
(3 rows)
```

Untuk mencatat waktu aktual pada Langkah 5, dijalankan juga `EXPLAIN (ANALYZE, VERBOSE)`:
```text
                                                      QUERY PLAN                                                      
----------------------------------------------------------------------------------------------------------------------
 Foreign Scan on public.nilai  (cost=157.08..318.28 rows=2683 width=12) (actual time=0.832..11.193 rows=2683 loops=1)
   Output: nim, nilai
   Remote SQL: SELECT nim, nilai FROM public.nilai WHERE ((nilai >= 90::numeric))
 Planning Time: 1.214 ms
 Execution Time: 11.441 ms
(5 rows)
```
*(Perhatikan perubahan signifikan pada estimasi optimizer Server A: nilai `rows` berubah dari tebakan meleset `325` menjadi **`2683`** yang 100% akurat, dan `cost` naik menjadi `157.08..318.28` sesuai biaya aktual Server B ditambah biaya jaringan FDW).*

---

## C. Langkah 5: Tabel Perbandingan & Analisis Hasil Optimasi

### Tabel Hasil Pengujian Aktual (`SELECT nim, nilai FROM nilai WHERE nilai >= 90`)

| Pengujian | Planning Time | Execution Time | Jenis Scan |
| :--- | :---: | :---: | :--- |
| **Sebelum optimasi** | `0.125 ms` | `14.673 ms` | `Foreign Scan` *(Server B: `Seq Scan`, estimasi `rows=325`)* |
| **Setelah index** | `1.009 ms` | `18.940 ms` | `Foreign Scan` *(Server B: `Bitmap Index Scan` pada `idx_nilai_nilai` + `Bitmap Heap Scan`, estimasi di Server A masih `rows=325`)* |
| **Remote estimate aktif** | `1.214 ms` | `11.441 ms` | `Foreign Scan` *(Server B: `Bitmap Index Scan` + `Bitmap Heap Scan`, estimasi di Server A akurat `rows=2683`, `cost=157.08..318.28`)* |

*(Catatan: Fluktuasi `Execution Time` antar-pengujian pada kisaran 11–18 ms dipengaruhi oleh variasi latensi koneksi jaringan container dan transfer 2.683 baris lewat FDW, sedangkan pada sisi Server B sendiri eksekusi kueri lokal membaik tipis dari `1.148 ms` menjadi `1.009 ms`.)*

---

### Jawaban Pertanyaan Analisis:

**1. Apakah penggunaan index memengaruhi rencana eksekusi?**  
> **Ya, memengaruhi di sisi server penyimpanan data (Server B).**  
> Sebelum ada index, Server B melakukan **`Seq Scan`** (memindai seluruh 10.005 baris lalu menyaring 7.322 baris yang tidak cocok). Setelah index `idx_nilai_nilai` dibuat dan `ANALYZE nilai` dijalankan, Server B mengubah rencana eksekusinya menjadi **`Bitmap Index Scan on idx_nilai_nilai`** yang dipadukan dengan **`Bitmap Heap Scan`**, sehingga biaya internal (*cost*) di Server B turun dari `199.06` menjadi `164.62`. Namun di sisi Server A (*coordinator*), jenis operator tetap tampil sebagai `Foreign Scan` karena proses pemindaian indeks terjadi secara remote di Server B.

**2. Apakah penggunaan index selalu mempercepat query?**  
> **Tidak selalu.** Beberapa kondisi di mana index tidak memberikan percepatan signifikan atau justru memperlambat:
> - **Selektivitas rendah (banyak baris lolos filter):** Pada kueri `nilai >= 90`, jumlah data yang lolos mencapai **2.683 dari 10.005 baris (~26,8%)**. Untuk persentase sebesar ini pada tabel berukuran kecil (~10 ribu baris), `Seq Scan` hanya memakan `1.148 ms` dan `Bitmap Index Scan` memakan `1.009 ms`—perbedaannya sangat tipis, sementara di sisi Server A total waktu (`14–18 ms`) jauh lebih didominasi oleh *overhead* transfer jaringan 2.683 baris.
> - **Tabel sangat kecil:** Membaca indeks lalu melompat ke *heap page* bisa lebih lambat daripada membaca tabel kecil secara berurutan.
> - **Beban tulis (*write overhead*):** Index menambah biaya waktu dan ruang penyimpanan setiap kali operasi `INSERT`, `UPDATE`, atau `DELETE` dilakukan.

**3. Apa pengaruh `use_remote_estimate` terhadap perencanaan query?**  
> Opsi `use_remote_estimate 'true'` membuat *query planner* di Server A mengirimkan perintah `EXPLAIN` ke Server B **pada tahap perencanaan (*planning phase*)** guna mendapatkan estimasi *cost*, *row count*, dan lebar baris (*width*) aktual langsung dari server remote.
> - **Dampak positif:** Estimasi jumlah baris di Server A menjadi sangat akurat (dari tebakan salah `rows=325` menjadi `rows=2683` yang persis sama dengan jumlah baris aktual), sehingga pada kueri kompleks seperti *multi-table JOIN*, optimizer dapat memilih algoritma join (`Hash Join` vs `Nested Loop`) yang jauh lebih tepat. (Terlihat juga pada uji JOIN dengan `use_remote_estimate`, estimasi `rows` menjadi akurat `2683`).
> - **Trade-off / biaya:** Menambah komunikasi jaringan saat tahap perencanaan, sehingga **`Planning Time` meningkat** (dari `0.125–1.009 ms` menjadi `1.214 ms` untuk kueri tunggal, dan naik dari `2.479 ms` menjadi `5.774 ms` pada kueri `JOIN`).

**4. Mengapa biaya komunikasi jaringan perlu diperhatikan dalam optimasi query terdistribusi?**  
> Pada basis data terpusat, hambatan utama adalah CPU dan I/O disk. Namun pada sistem terdistribusi, latensi jaringan dan ukuran *payload* yang dikirim antarserver sering kali jauh lebih lambat dibandingkan pembacaan memori atau disk lokal (seperti terlihat pada data praktikum: pemrosesan lokal di Server B hanya `~1 ms`, sedangkan total waktu melewati FDW di Server A mencapai `11–66 ms`).  
> Oleh karena itu, optimasi kueri terdistribusi berfokus meminimalkan **Data Transfer Cost** (melalui *Selection Pushdown*, *Projection Pushdown*, serta strategi `JOIN` yang tepat) dan menyeimbangkan antara manfaat akurasi perencanaan (`use_remote_estimate`) dengan tambahan *round-trip* jaringan pada tahap perencanaan.
