-- One database for two sites: run this once in the SQL editor (Supabase: SQL Editor -> New query -> Run).
-- It gives this site a database user of its own and a schema of its own. The tables that are already there stay as they
-- are, and the new user has no right to read or change them.
-- Put a long password of letters and digits in the place of PASSWORD first. The same password goes into DB_PASSWORD;
-- DB_USER is sterrmarketing.<project ref> with the session pooler, port 5432.
create role sterrmarketing with login password 'PASSWORD';
grant sterrmarketing to postgres;
create schema sterrmarketing authorization sterrmarketing;
alter role sterrmarketing set search_path = sterrmarketing;
