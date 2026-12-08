#!/usr/bin/env bash
# Mengatur status database pada container postgres_a & postgres_b
# sesuai tahap praktikum Pertemuan 10 (5, 6, 7, 8-index, atau 8).
set -euo pipefail

STAGE="${1:-}"

reset_to_5_rows() {
  docker exec -i postgres_a psql -v ON_ERROR_STOP=1 -U postgres -d db_akademik << 'EOF'
DO $$
BEGIN
  IF EXISTS (
    SELECT 1 FROM pg_foreign_server
    WHERE srvname = 'server_nilai'
      AND EXISTS (SELECT 1 FROM unnest(srvoptions) AS opt WHERE opt LIKE 'use_remote_estimate=%')
  ) THEN
    ALTER SERVER server_nilai OPTIONS (DROP use_remote_estimate);
  END IF;
END $$;
DELETE FROM mahasiswa WHERE nim LIKE 'MHS%';
ANALYZE mahasiswa;
EOF
  docker exec -i postgres_b psql -v ON_ERROR_STOP=1 -U postgres -d db_nilai << 'EOF'
DROP INDEX IF EXISTS idx_nilai_nim;
DROP INDEX IF EXISTS idx_nilai_nilai;
DELETE FROM nilai WHERE nim LIKE 'MHS%';
SELECT setval(pg_get_serial_sequence('nilai', 'id_nilai'), COALESCE((SELECT MAX(id_nilai) FROM nilai), 1));
ANALYZE nilai;
EOF
}

populate_10k_rows() {
  docker exec -i postgres_a psql -v ON_ERROR_STOP=1 -U postgres -d db_akademik << 'EOF'
INSERT INTO mahasiswa
SELECT
    'MHS' || i,
    'Mahasiswa ' || i,
    CASE WHEN i % 2 = 0 THEN 'Teknik Informatika' ELSE 'Sistem Informasi' END,
    CASE WHEN i % 3 = 0 THEN 'Jakarta' WHEN i % 3 = 1 THEN 'Tangerang' ELSE 'Bekasi' END
FROM generate_series(1, 10000) AS i
ON CONFLICT (nim) DO NOTHING;
EOF
  docker exec -i postgres_b psql -v ON_ERROR_STOP=1 -U postgres -d db_nilai << 'EOF'
INSERT INTO nilai (nim, mata_kuliah, nilai)
SELECT 'MHS' || i, 'Basis Data', (60 + (i % 41))::NUMERIC(5,2)
FROM generate_series(1, 10000) AS i
WHERE NOT EXISTS (SELECT 1 FROM nilai WHERE nim = 'MHS' || i);
EOF
}

apply_indexes_and_analyze() {
  docker exec -i postgres_b psql -v ON_ERROR_STOP=1 -U postgres -d db_nilai << 'EOF'
CREATE INDEX IF NOT EXISTS idx_nilai_nim ON nilai(nim);
CREATE INDEX IF NOT EXISTS idx_nilai_nilai ON nilai(nilai);
ANALYZE nilai;
EOF
  docker exec -i postgres_a psql -v ON_ERROR_STOP=1 -U postgres -d db_akademik << 'EOF'
ANALYZE mahasiswa;
EOF
}

enable_remote_estimate() {
  docker exec -i postgres_a psql -v ON_ERROR_STOP=1 -U postgres -d db_akademik << 'EOF'
DO $$
BEGIN
  IF NOT EXISTS (
    SELECT 1 FROM pg_foreign_server
    WHERE srvname = 'server_nilai' AND 'use_remote_estimate=true' = ANY(srvoptions)
  ) THEN
    ALTER SERVER server_nilai OPTIONS (ADD use_remote_estimate 'true');
  END IF;
END $$;
EOF
}

case "$STAGE" in
  5|6)
    reset_to_5_rows
    echo "Database siap untuk Praktikum $STAGE (5 baris awal, tanpa index tambahan, use_remote_estimate nonaktif)."
    ;;
  7)
    reset_to_5_rows
    populate_10k_rows
    echo "Database siap untuk Praktikum 7 (10.005 baris, sebelum index dan use_remote_estimate)."
    ;;
  8-index)
    reset_to_5_rows
    populate_10k_rows
    apply_indexes_and_analyze
    echo "Database siap untuk Praktikum 8 Langkah 1-3 (10.005 baris + index + ANALYZE, sebelum use_remote_estimate)."
    ;;
  8)
    reset_to_5_rows
    populate_10k_rows
    apply_indexes_and_analyze
    enable_remote_estimate
    echo "Database siap untuk Praktikum 8 Langkah 4-5 (10.005 baris + index + ANALYZE + use_remote_estimate aktif)."
    ;;
  *)
    echo "Penggunaan: $0 {5|6|7|8-index|8}"
    exit 1
    ;;
esac
