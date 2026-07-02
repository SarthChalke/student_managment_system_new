-- ==========================================================
-- Run this as a PostgreSQL superuser (e.g. the "postgres" user)
-- to create the database and application role.
--
--   psql -U postgres -f scripts/create_db.sql
--
-- Adjust the username/password/database name to match your .env
-- ==========================================================

CREATE USER sms_user WITH PASSWORD 'sms_password';
CREATE DATABASE sms_db OWNER sms_user;
GRANT ALL PRIVILEGES ON DATABASE sms_db TO sms_user;

-- Optional: a separate database for running automated tests
CREATE DATABASE sms_test_db OWNER sms_user;
GRANT ALL PRIVILEGES ON DATABASE sms_test_db TO sms_user;
