CREATE DATABASE IF NOT EXISTS uqac_gestion_projets_db
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE uqac_gestion_projets_db;

CREATE TABLE IF NOT EXISTS ROLE (
    id_role INT AUTO_INCREMENT PRIMARY KEY,
    code_role VARCHAR(20) NOT NULL UNIQUE,
    description VARCHAR(255)
);

INSERT IGNORE INTO ROLE (id_role, code_role, description) VALUES
    (1, 'ADMIN', 'Administrateur'),
    (2, 'GESTIONNAIRE', 'Gestionnaire de projet'),
    (3, 'EMPLOYE', 'Employé');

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

INSERT IGNORE INTO UTILISATEUR (nom, prenom, courriel, mot_de_passe_hash, id_role) VALUES
    ('Harvey', 'Zachary', 'zachary.harvey@hotmail.com', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', 1),
    ('Simard', 'Lucie', 'lucie.simard@hotmail.com', 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855', 1),
    ('Villeneuve', 'Louise', 'louise.villeneuve@hotmail.com', '2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824', 2),
    ('Tremblay', 'Pierre', 'pierre.tremblay@hotmail.com', '4813494d137e163b7ba3a3253c4186365c14868e59275069eb85b881335b389f', 2),
    ('Renaud', 'Emeric', 'emeric.renaud@hotmail.com', '03ac674216f3e15c761ee1a5e255f067953623c8b388b4459e13f978d7c846f4', 3),
    ('Braw', 'Joe', 'joebraw@hotmail.com', '316cfd3172258e607cf2e654ed2f1846bbbd70c096bd590ae9f9c19db83b4b8c', 3)
    ;


-- Comptes de test simples (courriel = mot de passe) - à retirer avant la remise finale
INSERT IGNORE INTO UTILISATEUR (nom, prenom, courriel, mot_de_passe_hash, id_role) VALUES
    ('Test', 'Admin', 'admin', '8c6976e5b5410415bde908bd4dee15dfb167a9c873fc4bb8a81f6f2ab448a918', 1),
    ('Test', 'Gestionnaire', 'gestionnaire', 'f340e6820faa25216612579cca03588f1578f6eab6d7c509f246bf6180600ab1', 2),
    ('Test', 'Employé', 'employé', '62fb5018430a080b6a82cb8c82782a8c4dfc4fe50d359c774b84d63bbd15db2b', 3);

CREATE USER IF NOT EXISTS 'lag_app'@'localhost' IDENTIFIED BY 'LagApp2026!';
GRANT ALL PRIVILEGES ON uqac_gestion_projets_db.* TO 'lag_app'@'localhost';

CREATE TABLE IF NOT EXISTS PROJET (
    id_projet int AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(100) NOT NULL UNIQUE,
    description_projet TEXT,
    est_template BOOLEAN,
    budget_heures DECIMAL(10, 2),
    date_debut DATE,
    date_fin DATE
);

CREATE TABLE IF NOT EXISTS PROJET_GESTIONNAIRE (
    id_projet INT,
    id_utilisateur INT,
    PRIMARY KEY (id_projet, id_utilisateur),
    FOREIGN KEY (id_projet) REFERENCES PROJET(id_projet) ON DELETE CASCADE,
    FOREIGN KEY (id_utilisateur) REFERENCES UTILISATEUR(id_utilisateur) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS TACHE (
    id_tache INT AUTO_INCREMENT PRIMARY KEY,
    id_projet INT NOT NULL,
    id_tache_parente INT NULL,
    titre VARCHAR(150) NOT NULL, description TEXT,
    heures_prevues DECIMAL(10, 2) NOT NULL DEFAULT 0,
    date_debut DATE,
    date_fin DATE,
    statut_tache VARCHAR(20) NOT NULL DEFAULT 'EN_ATTENTE',
    heures_totales DECIMAL(10, 2) NOT NULL DEFAULT 0,
    FOREIGN KEY (id_projet) REFERENCES PROJET(id_projet),
    FOREIGN KEY (id_tache_parente) REFERENCES TACHE(id_tache)
);

CREATE TABLE IF NOT EXISTS AFFECTATION (
    id_affectation INT AUTO_INCREMENT PRIMARY KEY,
    id_utilisateur INT NOT NULL,
    id_tache INT NOT NULL,
    UNIQUE (id_utilisateur, id_tache),
    FOREIGN KEY (id_utilisateur) REFERENCES UTILISATEUR(id_utilisateur),
    FOREIGN KEY (id_tache) REFERENCES TACHE(id_tache) ON DELETE CASCADE
);
-- 1. Insertion des 3 projets
INSERT IGNORE INTO PROJET (nom, description_projet, est_template, budget_heures, date_debut, date_fin) VALUES 
('Gestion Employés PyQt', 'Développement de l''interface de gestion des employés et des temps de travail avec PyQt6 et MySQL.', 0, 120.50, '2026-11-15', '2026-12-15'),
('Système Surveillance Réseau', 'Application modulaire de capture vidéo et de notifications d''alerte par e-mail sans OpenCV.', 1, 85.00, '2026-11-20', '2026-12-30'),
('Portail de Suivi de Projet', 'Plateforme collaborative de suivi des tâches et des livrables pour l''équipe de développement.', 0, 150.00, '2026-12-01', '2027-01-31');

-- 2. Association des projets aux vrais gestionnaires (Louise Villeneuve et Pierre Tremblay) de manière sécurisée
INSERT IGNORE INTO PROJET_GESTIONNAIRE (id_projet, id_utilisateur) VALUES 
-- Projet 1 géré par Louise Villeneuve et Pierre Tremblay
((SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), (SELECT id_utilisateur FROM UTILISATEUR WHERE prenom = 'Louise' AND nom = 'Villeneuve')),
((SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), (SELECT id_utilisateur FROM UTILISATEUR WHERE prenom = 'Pierre' AND nom = 'Tremblay')),

-- Projet 2 géré par Louise Villeneuve uniquement
((SELECT id_projet FROM PROJET WHERE nom = 'Système Surveillance Réseau'), (SELECT id_utilisateur FROM UTILISATEUR WHERE prenom = 'Louise' AND nom = 'Villeneuve')),

-- Projet 3 géré par Pierre Tremblay uniquement
((SELECT id_projet FROM PROJET WHERE nom = 'Portail de Suivi de Projet'), (SELECT id_utilisateur FROM UTILISATEUR WHERE prenom = 'Pierre' AND nom = 'Tremblay'));

-- Le gestionnaire de test gère le projet 'Gestion Employés PyQt' (pour tester la création de tâches)
INSERT IGNORE INTO PROJET_GESTIONNAIRE (id_projet, id_utilisateur) VALUES
((SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), (SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'gestionnaire'));
