# Praktikum 3: Melakukan Distributed Query Processing

## A. Tujuan
Memahami mekanisme pemrosesan kueri terdistribusi (*Distributed Query Processing*) di mana sistem database lokal menggabungkan data dari tabel lokal dengan tabel yang berada pada server remote melalui operasi relasional (JOIN).

---

## B. Langkah-Langkah Pelaksanaan
*(Seluruh perintah dieksekusi pada database **`db_akademik`** di **Server A**)*

### Langkah 1: Menampilkan Seluruh Mahasiswa (Tabel Lokal)
```sql
SELECT * FROM mahasiswa;
```
*Output:*
```text
     nim     |          nama           |       prodi        |  kampus   
-------------+-------------------------+--------------------+-----------
 20250801136 | Darell Randy Pramudiato | Teknik Informatika | Jakarta
 20250801223 | Muhammad Rifa'i         | Sistem Informasi   | Jakarta
 20250801083 | Muhamad Dias Saputra    | Teknik Informatika | Tangerang
 20250801084 | Tedy Ferdiansyah        | Sistem Informasi   | Tangerang
 20250801105 | Hadi Auliana            | Teknik Informatika | Bekasi
(5 rows)
```

---

### Langkah 2: Menampilkan Seluruh Nilai dari Server Remote (Foreign Table)
```sql
SELECT * FROM nilai;
```
*Output:*
```text
 id_nilai |     nim     | mata_kuliah | nilai 
----------+-------------+-------------+-------
        1 | 20250801136 | Basis Data  | 85.00
        2 | 20250801223 | Basis Data  | 90.00
        3 | 20250801083 | Basis Data  | 88.00
        4 | 20250801084 | Basis Data  | 78.00
        5 | 20250801105 | Basis Data  | 92.00
(5 rows)
```

---

### Langkah 3: Menggabungkan Data Mahasiswa dan Nilai (Distributed JOIN)
```sql
SELECT
    m.nim,
    m.nama,
    m.prodi,
    n.mata_kuliah,
    n.nilai
FROM mahasiswa m
JOIN nilai n
ON m.nim = n.nim;
```

*Output Hasil JOIN:*
```text
     nim     |          nama           |       prodi        | mata_kuliah | nilai 
-------------+-------------------------+--------------------+-------------+-------
 20250801136 | Darell Randy Pramudiato | Teknik Informatika | Basis Data  | 85.00
 20250801223 | Muhammad Rifa'i         | Sistem Informasi   | Basis Data  | 90.00
 20250801083 | Muhamad Dias Saputra    | Teknik Informatika | Basis Data  | 88.00
 20250801084 | Tedy Ferdiansyah        | Sistem Informasi   | Basis Data  | 78.00
 20250801105 | Hadi Auliana            | Teknik Informatika | Basis Data  | 92.00
(5 rows)
```

---

## C. Tugas Pertanyaan Analisis (Sesuai `gambar_2.jpeg`)

### Pertanyaan 1:
**Mengapa query dapat mengakses dua tabel dari server berbeda?**

**Jawaban:**
> Kueri dapat mengakses dua tabel dari server berbeda berkat ekstensi **`postgres_fdw`** (*Foreign Data Wrapper*) yang mengimplementasikan standar internasional SQL/MED (ISO/IEC 9075-9).  
> Server A memiliki konfigurasi objek `FOREIGN SERVER` dan `USER MAPPING` yang menjembatani protokol jaringan dan autentikasi ke Server B. Saat kueri `JOIN` dijalankan, *query processor* di Server A secara otomatis mengabstraksikan pemanggilan data: data lokal dibaca dari storage Server A, data remote ditarik melalui soket jaringan dari Server B, dan keduanya digabungkan di memori Server A tanpa perlu campur tangan aplikasi pemanggil. Hal ini menciptakan **transparansi lokasi (*location transparency*)**.

---

### Pertanyaan 2:
**Apa fungsi foreign table pada praktikum tersebut?**

**Jawaban:**
> Fungsi `foreign table` (`public.nilai` di Server A) adalah sebagai **skema virtual / proxy metadata** yang merepresentasikan tabel fisik asli di Server B.  
> Foreign table tidak menyimpan baris data secara fisik pada disk Server A (*zero data duplication*). Keberadaannya memungkinkan *query optimizer* lokal mengenali struktur kolom, nama atribut, serta tipe data tabel remote sehingga dapat diproses, divalidasi sintaksnya, dan digabungkan (`JOIN`) layaknya tabel lokal biasa.

---

### Pertanyaan 3:
**Server mana yang berperan sebagai query coordinator?**

**Jawaban:**
> **Server A (`db_akademik`)**.  
> Server A bertindak sebagai *query coordinator* karena kueri pengguna diinisiasi dan dieksekusi di server ini. Server A bertugas melakukan:
> 1. **Query Decomposition:** Mengurai bagian kueri yang harus dieksekusi di lokal vs yang dikirim ke remote.
> 2. **Query Localization:** Mengarahkan pembacaan data `nilai` ke Server B.
> 3. **Execution & Aggregation:** Mengambil data dari Server B, memproses operasi `JOIN` dengan data lokal, dan mengembalikan hasil akhirnya ke client/pgAdmin.

---

### Pertanyaan 4:
**Apa yang terjadi apabila Server B tidak dapat diakses?**

**Jawaban:**
> Apabila Server B mengalami *down*, terputus jaringannya, atau service PostgreSQL-nya mati:
> 1. **Kueri yang melibatkan Server B** (seperti `SELECT * FROM nilai;` maupun kueri `JOIN` terdistribusi) **akan gagal dieksekusi** dan memunculkan error kegagalan koneksi (misal `could not connect to server: Connection refused` atau socket timeout).
> 2. **Kueri murni tabel lokal di Server A** (`SELECT * FROM mahasiswa;`) **akan tetap berjalan normal** tanpa terpengaruh.  
> Peristiwa ini menggambarkan fenomena **kegagalan parsial (*partial failure*)** yang khas pada sistem terdistribusi. Tanpa arsitektur ketahanan tambahan seperti replikasi data atau mekanisme failover, ketersediaan (*availability*) kueri terdistribusi sangat bergantung pada keandalan node remote dan konektivitas jaringan.
