# Database Schema & ER Diagram

The Text Analyzer application uses PostgreSQL (Neon or Supabase) managed via SQLAlchemy 2.0 and Alembic migrations.

## Entity-Relationship Diagram

```mermaid
erDiagram
    USERS ||--o{ SUBMISSIONS : "submits"

    USERS {
        int id PK "Auto-increment primary key"
        varchar(255) email UK "Unique, non-empty, indexed"
        varchar(255) hashed_password "Bcrypt password hash"
        timestamptz created_at "Default CURRENT_TIMESTAMP"
    }

    SUBMISSIONS {
        int id PK "Auto-increment primary key"
        int user_id FK "References users(id) ON DELETE CASCADE, indexed"
        jsonb texts "JSONB array of exactly 10 strings"
        varchar(64) content_hash "SHA-256 hex digest of normalized texts, indexed"
        text analysis "Gemini analysis capped at <= 100 words, non-empty"
        timestamptz created_at "Default CURRENT_TIMESTAMP, indexed"
    }

    REVOKED_TOKENS {
        int id PK "Auto-increment primary key"
        varchar(64) jti UK "Revoked JWT unique identifier, indexed"
        timestamptz expires_at "Original JWT expiration timestamp, indexed"
        timestamptz created_at "Default CURRENT_TIMESTAMP"
    }
```

## Table Constraints & Indexes

### `users`
- **Primary Key**: `id`
- **Unique Constraint**: `email` (`ix_users_email`)
- **Check Constraint**: `ck_users_email_nonempty` (`length(trim(email)) > 0`)

### `submissions`
- **Primary Key**: `id`
- **Foreign Key**: `user_id` -> `users.id` with `ON DELETE CASCADE`
- **Check Constraints**:
  - `ck_submissions_texts_array_10` (PostgreSQL): `jsonb_typeof(texts) = 'array' AND jsonb_array_length(texts) = 10`
  - `ck_submissions_analysis_nonempty`: `length(trim(analysis)) > 0`
  - `ck_submissions_content_hash_len`: `length(content_hash) = 64`
- **Indexes**:
  - `ix_submissions_user_id` on `(user_id)`
  - `ix_submissions_content_hash` on `(content_hash)` (supports identical-submission caching)
  - `ix_submissions_created_at` on `(created_at)`
  - `ix_submissions_user_id_created_at` on `(user_id, created_at)` (optimizes paginated user history queries)

### `revoked_tokens`
- **Primary Key**: `id`
- **Unique Constraint**: `jti` (`ix_revoked_tokens_jti`)
- **Index**: `ix_revoked_tokens_expires_at` on `(expires_at)`
