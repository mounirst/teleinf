-- Création de la base de données
CREATE DATABASE energie;

-- Connexion à la base de données
\c energie

-- Création de la table
CREATE TABLE tic (
    id SERIAL PRIMARY KEY,
    tsz TIMESTAMP with time zone NOT NULL,
    HCHC INTEGER,
    HCHP INTEGER,
    PTEC TEXT,
    PAPP INTEGER
);

-- Création de l'utilisateur et attribution des droits
CREATE USER tic_user WITH PASSWORD '********';
GRANT ALL PRIVILEGES ON DATABASE energie TO tic_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO tic_user;
GRANT USAGE, SELECT, UPDATE ON SEQUENCE tic_id_seq to tic_user;
