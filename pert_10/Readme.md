# Panduan Praktikum Pertemuan 10 (Praktikum 5 – 8)

**Topik:** Distributed Join, Query Plan (`EXPLAIN`), Benchmark (`EXPLAIN ANALYZE`), dan Optimasi Index / `postgres_fdw`

---

## 1. Kondisi Awal & Akses pgAdmin 4

Lingkungan database **Pertemuan 9 (Praktikum 1–4)** sudah disiapkan:
- **Server A (`postgres_a`)** → Database **`db_akademik`** (berisi `5` data awal `mahasiswa` + ekstensi `postgres_fdw` & *foreign table* `nilai`).
- **Server B (`postgres_b`)** → Database **`db_nilai`** (berisi `5` data awal `nilai`).

**Cara Akses pgAdmin 4:**
1. Buka browser ke: `http://localhost:8080/browser/`
2. Login pgAdmin (jika diminta): Email **`admin@admin.com`**, Password **`admin`**.
3. Pada panel kiri (**Object Explorer > Servers**), klik **Server A** dan **Server B** (jika diminta password database, masukkan **`postgres`**).

---

## 2. Urutan Pengerjaan (Wajib Berurutan)

> [!IMPORTANT]
> Jalankan file panduan berikut **secara berurutan** dari Praktikum 5 hingga Praktikum 8 karena jumlah data dan konfigurasi index berubah di setiap tahap:

| Urutan | Panduan | Kondisi Data | Jumlah Screenshot |
| :---: | :--- | :--- | :---: |
| **1** | **[praktikum_5.md](praktikum_5.md)** | 5 baris awal | **4 Screenshot** (SS 5.1 – 5.4) |
| **2** | **[praktikum_6.md](praktikum_6.md)** | 5 baris awal *(sebelum insert 10.000 data)* | **4 Screenshot** (SS 6.1 – 6.4) |
| **3** | **[praktikum_7.md](praktikum_7.md)** | 10.005 baris *(sebelum index)* | **4–5 Screenshot** (SS 7.1 – 7.4) |
| **4** | **[praktikum_8.md](praktikum_8.md)** | 10.005 baris + Index + `use_remote_estimate` | **3–4 Screenshot** (SS 8.1 – 8.3) |

---

## 3. Tips Penting Sebelum Mulai

1. **Perhatikan Lokasi Eksekusi (Server A vs Server B):**  
   Di setiap langkah sudah ditandai lokasi Query Tool yang harus dipakai (**Server A > `db_akademik`** atau **Server B > `db_nilai`**). Jangan sampai salah server!
2. **Tips Screenshot Hasil `EXPLAIN`:**  
   Pada pgAdmin 4, hasil `EXPLAIN` dan `EXPLAIN ANALYZE` muncul di tab **Data Output**. **Tarik/lebarkan kolom `QUERY PLAN`** terlebih dahulu agar teks seperti `Remote SQL`, `Planning Time`, dan `Execution Time` terlihat utuh sebelum di-screenshot.
3. **Jika Salah Eksekusi atau Ingin Mengulang:**  
   Jalankan perintah berikut di terminal untuk mengembalikan database ke posisi awal (sebelum Praktikum 5):
   ```bash
   /home/desales/sbdt/pert_10/set_stage.sh 5
   ```
4. **Penyimpanan Hasil Screenshot:**  
   Simpan seluruh hasil tangkapan layar ke dalam folder dokumentasi (misalnya `dokumentasi/`) dengan nama yang jelas agar mudah disusun ke dalam laporan.
