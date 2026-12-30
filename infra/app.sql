\getenv app_password APP_USER_PASSWORD
BEGIN;
REVOKE ALL ON DATABASE text2sql_app FROM PUBLIC;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
CREATE ROLE app_user LOGIN PASSWORD :'app_password';
GRANT CONNECT ON DATABASE text2sql_app TO app_user;
CREATE SCHEMA app AUTHORIZATION app_user;
ALTER ROLE app_user IN DATABASE text2sql_app SET search_path = app, public;
COMMIT;
