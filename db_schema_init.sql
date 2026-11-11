CREATE DATABASE IF NOT EXISTS uqac_gestion_projets_db
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE uqac_gestion_projets_db;

CREATE TABLE IF NOT EXISTS ROLE (
    id_role INT AUTO_INCREMENT PRIMARY KEY,
    code_role VARCHAR(20) NOT NULL UNIQUE,
    description VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS UTILISATEUR (
    id_utilisateur INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(50) NOT NULL,
    prenom VARCHAR(50) NOT NULL,
    courriel VARCHAR(100) NOT NULL UNIQUE,
    mot_de_passe_hash VARCHAR(255) NOT NULL,
    id_role INT NOT NULL,
    est_actif BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (id_role) REFERENCES ROLE(id_role)
);

INSERT IGNORE INTO ROLE (id_role, code_role, description) VALUES
    (1, 'ADMIN', 'Administrateur'),
    (2, 'GESTIONNAIRE', 'Gestionnaire de projet'),
    (3, 'EMPLOYE', 'Employé');

INSERT IGNORE INTO UTILISATEUR (nom, prenom, courriel, mot_de_passe_hash, id_role) VALUES
    ('Renaud', 'Emeric', 'emeric.renaud@hotmail.com', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 3),
    ('Braw', 'Joe', 'joebraw@hotmail.com', '316cfd3172258e607cf2e654ed2f1846bbbd70c096bd590ae9f9c19db83b4b8c', 3)
    ;

CREATE USER IF NOT EXISTS 'lag_app'@'localhost' IDENTIFIED BY 'LagApp2026!';
GRANT ALL PRIVILEGES ON uqac_gestion_projets_db.* TO 'lag_app'@'localhost';
