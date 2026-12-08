# Praktikum 2: Menghubungkan Database Remote Menggunakan `postgres_fdw`

## A. Tujuan
Mengakses dan memetakan tabel pada server remote (Server B) melalui server lokal (Server A) menggunakan ekstensi `postgres_fdw` (*Foreign Data Wrapper*) berbasis standar SQL/MED (*Management of External Data*).

---

## B. Konsep Dasar
`postgres_fdw` memungkinkan server PostgreSQL lokal membaca dan memanipulasi data yang berada di server PostgreSQL lain.
- **Foreign Server:** Objek yang menyimpan informasi koneksi jaringan (host, port, dbname) ke server tujuan.
- **User Mapping:** Pemetaan pengguna lokal ke pengguna pada server remote untuk kebutuhan autentikasi hak akses.
- **Foreign Table:** Tabel virtual/proxy di database lokal yang merefleksikan skema tabel remote tanpa menduplikasi data fisiknya di lokal.

---

## C. Langkah-Langkah Pelaksanaan
*(Seluruh perintah dieksekusi pada database **`db_akademik`** di **Server A**)*

### Langkah 1: Mengaktifkan Extension `postgres_fdw`
```sql
CREATE EXTENSION IF NOT EXISTS postgres_fdw;
```

### Langkah 2: Membuat Foreign Server
Mendefinisikan koneksi ke Server B (`db_nilai` port `5433`):
```sql
CREATE SERVER server_nilai
FOREIGN DATA WRAPPER postgres_fdw
OPTIONS (
    host 'localhost',
    port '5433',
    dbname 'db_nilai'
);
```

### Langkah 3: Membuat User Mapping
Menghubungkan user lokal yang sedang aktif ke user database Server B:
```sql
CREATE USER MAPPING FOR CURRENT_USER
SERVER server_nilai
OPTIONS (
    user 'postgres',
    password 'postgres'
);
```
*(Catatan: Sesuaikan nilai `password` dengan kredensial instance PostgreSQL Anda)*.

### Langkah 4: Mengimpor Tabel Remote
Mengimpor metadata tabel `nilai` dari Server B ke dalam skema `public` Server A:
```sql
IMPORT FOREIGN SCHEMA public
LIMIT TO (nilai)
FROM SERVER server_nilai
INTO public;
```

---

## D. Dokumentasi Hasil Pengujian (Langkah 5)
Sesuai instruksi tugas, screenshot/dokumentasikan hasil dari kueri pengujian koneksi foreign table dari Server A:

### Kueri Pengujian:
```sql
SELECT * FROM nilai;
```

### Hasil Output Aktual:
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

## E. Analisis & Kesimpulan Praktikum 2
1. **Transparansi Lokasi (*Location Transparency*):** Pengguna di Server A dapat membaca data tabel `nilai` menggunakan sintaks SQL standar seolah-olah tabel tersebut berada di server lokal.
2. **Efisiensi Penyimpanan:** Foreign table tidak memakan ruang penyimpanan untuk data (*zero storage overhead* untuk data baris), melainkan hanya menyimpan metadata pointer ke Server B.
3. **Ketergantungan Jaringan:** Data selalu ditarik secara dinamis dari Server B setiap kali kueri dijalankan.
