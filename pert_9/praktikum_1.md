# Praktikum 1: Membuat Database pada Server Lokal dan Remote

## A. Tujuan
Menyiapkan dua instans database PostgreSQL yang akan digunakan dalam simulasi *distributed query processing*, yaitu Server A sebagai server lokal (*query coordinator*) dan Server B sebagai server remote (*remote data source*).

---

## B. Arsitektur Lingkungan Praktikum

| Komponen | Server A (Lokal / Coordinator) | Server B (Remote / Data Source) |
| :--- | :--- | :--- |
| **Nama Koneksi di pgAdmin** | `Server A` (atau `Server A - Coordinator`) | `Server B` (atau `Server B - Remote`) |
| **Host (pgAdmin Desktop)** | `localhost` / `127.0.0.1` | `localhost` / `127.0.0.1` |
| **Port (pgAdmin Desktop)** | `5432` | `5433` |
| **Host (pgAdmin Web Docker)** | `postgres_a` | `postgres_b` |
| **Port (pgAdmin Web Docker)** | `5432` | `5432` |
| **Username / Password** | `postgres` / `postgres` | `postgres` / `postgres` |
| **Nama Database** | `db_akademik` | `db_nilai` |
| **Tabel Utama** | `mahasiswa` | `nilai` |
| **Fungsi Sistem** | Query Coordinator (Penyimpan Data Mahasiswa) | Remote Data Source (Penyimpan Data Nilai) |

---

## C. Panduan Lengkap: Menghubungkan Server di pgAdmin 4 (Add New Server)

Buka aplikasi **pgAdmin 4** (baik melalui pgAdmin Desktop atau melalui browser di `http://localhost:8080` dengan email `admin@admin.com` & password `admin`).

```
pgAdmin 4
 └── Servers
      ├── [Klik Kanan] > Register > Server...  ──> Daftarkan Server A
      └── [Klik Kanan] > Register > Server...  ──> Daftarkan Server B
```

---

### Langkah 1: Mendaftarkan Server A (Coordinator)

1. Pada panel sebelah kiri (**Object Explorer** / **Browser**), klik kanan pada folder **Servers**.
2. Pilih menu **Register** > **Server...**.
3. Muncul jendela *Register - Server*:
   - **Tab "General":**
     - **Name:** Ketik `Server A`
   - **Tab "Connection":**
     - **Host name/address:** 
       - Jika pakai **pgAdmin Desktop**: ketik `localhost` (atau `127.0.0.1`)
       - Jika pakai **pgAdmin Web Docker (`localhost:8080`)**: ketik `postgres_a`
     - **Port:** `5432`
     - **Maintenance database:** `postgres` (atau langsung `db_akademik`)
     - **Username:** `postgres`
     - **Password:** `postgres`
     - Centang opsi **Save password?**
4. Klik tombol **Save**.
5. Server A sekarang muncul di daftar panel kiri.

---

### Langkah 2: Mendaftarkan Server B (Remote Data Source)

1. Klik kanan kembali pada folder **Servers** di panel sebelah kiri.
2. Pilih menu **Register** > **Server...**.
3. Muncul jendela *Register - Server*:
   - **Tab "General":**
     - **Name:** Ketik `Server B`
   - **Tab "Connection":**
     - **Host name/address:** 
       - Jika pakai **pgAdmin Desktop**: ketik `localhost` (atau `127.0.0.1`)
       - Jika pakai **pgAdmin Web Docker (`localhost:8080`)**: ketik `postgres_b`
     - **Port:** 
       - Jika pakai **pgAdmin Desktop**: `5433`
       - Jika pakai **pgAdmin Web Docker**: `5432`
     - **Maintenance database:** `postgres` (atau langsung `db_nilai`)
     - **Username:** `postgres`
     - **Password:** `postgres`
     - Centang opsi **Save password?**
4. Klik tombol **Save**.
5. Server B sekarang telah terdaftar di panel kiri.

---

## D. Cara Membuka Query Tool di pgAdmin

Untuk menjalankan perintah SQL pada database tertentu:
1. Klik tanda panah `>` di samping **Server A** (atau **Server B**).
2. Klik tanda panah `>` di samping **Databases**.
3. Klik kanan pada database target (misalnya `db_akademik` di Server A, atau `db_nilai` di Server B).
4. Pilih **Query Tool** (ikon petir/terminal di menu atas atau klik kanan).
5. Tulis / tempelkan kueri SQL di editor kueri.
6. Tekan tombol **Execute** (ikon segitiga / Play / tombol `F5`).

---

## E. Langkah-Langkah Pelaksanaan Praktikum

### 1. Eksekusi pada Server A (db_akademik)

Buka **Query Tool** pada database **`db_akademik`** di **Server A**:

#### Langkah 1: Membuat database `db_akademik` (jika belum ada)
*(Jika database `db_akademik` sudah otomatis dibuat saat docker berjalan, langkah ini dapat dilewati)*:
```sql
CREATE DATABASE db_akademik;
```

#### Langkah 3: Membuat tabel `mahasiswa`
Jalankan kueri berikut di dalam database `db_akademik`:
```sql
CREATE TABLE IF NOT EXISTS mahasiswa (
    nim VARCHAR(15) PRIMARY KEY,
    nama VARCHAR(100),
    prodi VARCHAR(50),
    kampus VARCHAR(30)
);
```

#### Langkah 4: Memasukkan data mahasiswa
```sql
INSERT INTO mahasiswa (nim, nama, prodi, kampus)
VALUES
    ('20250801136', 'Darell Randy Pramudiato', 'Teknik Informatika', 'Jakarta'),
    ('20250801223', 'Muhammad Rifa''i', 'Sistem Informasi', 'Jakarta'),
    ('20250801083', 'Muhamad Dias Saputra', 'Teknik Informatika', 'Tangerang'),
    ('20250801084', 'Tedy Ferdiansyah', 'Sistem Informasi', 'Tangerang'),
    ('20250801105', 'Hadi Auliana', 'Teknik Informatika', 'Bekasi');
```

---

### 2. Eksekusi pada Server B (db_nilai)

Buka **Query Tool** pada database **`db_nilai`** di **Server B**:

#### Langkah 2: Membuat database `db_nilai` (jika belum ada)
*(Jika database `db_nilai` sudah otomatis dibuat saat docker berjalan, langkah ini dapat dilewati)*:
```sql
CREATE DATABASE db_nilai;
```

#### Langkah 5: Membuat tabel `nilai`
Jalankan kueri berikut di dalam database `db_nilai`:
```sql
CREATE TABLE IF NOT EXISTS nilai (
    id_nilai SERIAL PRIMARY KEY,
    nim VARCHAR(15),
    mata_kuliah VARCHAR(100),
    nilai NUMERIC(5,2)
);
```

#### Langkah 6: Memasukkan data nilai
```sql
INSERT INTO nilai (nim, mata_kuliah, nilai)
VALUES
    ('20250801136', 'Basis Data', 85),
    ('20250801223', 'Basis Data', 90),
    ('20250801083', 'Basis Data', 88),
    ('20250801084', 'Basis Data', 78),
    ('20250801105', 'Basis Data', 92);
```

---

## F. Tugas Dokumentasi (Sesuai `gambar_1.jpeg`)

Ambil tangkapan layar (screenshot) untuk 4 poin berikut di pgAdmin:

### 1. Database `db_akademik`
- Tampilkan hirarki panel kiri pgAdmin pada **Server A > Databases > db_akademik**.

### 2. Database `db_nilai`
- Tampilkan hirarki panel kiri pgAdmin pada **Server B > Databases > db_nilai**.

### 3. Tabel `mahasiswa` Beserta Datanya (Server A)
Buka Query Tool di `db_akademik` lalu jalankan:
```sql
SELECT * FROM mahasiswa;
```
**Output Data:**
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

### 4. Tabel `nilai` Beserta Datanya (Server B)
Buka Query Tool di `db_nilai` lalu jalankan:
```sql
SELECT * FROM nilai;
```
**Output Data:**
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

## G. Kesimpulan Praktikum 1
Server A dan Server B berhasil didaftarkan ke pgAdmin 4. Skema basis data `db_akademik` (tabel `mahasiswa`) dan `db_nilai` (tabel `nilai`) telah terisi masing-masing 5 rekaman dan siap dilanjutkan ke konfigurasi `postgres_fdw` pada Praktikum 2.

