#!/bin/bash
# Script koneksi cepat psql ke container PostgreSQL
# Penggunaan: ./connect-psql.sh [nama_database] (default: db_distributed_transaction, fallback: postgres)

DB_NAME=${1:-db_distributed_transaction}

# Coba konek ke db_distributed_transaction, jika belum dibuat konek ke db default (postgres)
docker exec -it postgres_db psql -U postgres -d "$DB_NAME" 2>/dev/null || docker exec -it postgres_db psql -U postgres
