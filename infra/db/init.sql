-- Enable pgvector on database bootstrap. Alembic still owns table schema.
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
