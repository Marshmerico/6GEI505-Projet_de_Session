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
    nb_echecs_connexion INT NOT NULL DEFAULT 0,
    est_verrouille BOOLEAN NOT NULL DEFAULT FALSE,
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
    code VARCHAR(20) NULL UNIQUE,
    statut_projet VARCHAR(20) NOT NULL DEFAULT 'EN_ATTENTE',
    nom VARCHAR(100) NOT NULL UNIQUE,
    description_projet TEXT,
    est_template BOOLEAN,
    budget_heures DECIMAL(10, 2),
    date_debut DATE,
    date_fin DATE,
    wip_max_active INT,
    wip_max_revision INT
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
    commentaires TEXT NULL,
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
CREATE TABLE IF NOT EXISTS SAISIE_TEMPS (
    id_saisie INT AUTO_INCREMENT PRIMARY KEY,
    id_utilisateur INT NOT NULL,
    id_tache INT NOT NULL,
    date_saisie DATE NOT NULL,
    heure_debut TIME NOT NULL,
    heure_fin TIME NOT NULL,
    heures DECIMAL (10,2) NOT NULL,
    approuve BOOLEAN NOT NULL DEFAULT FALSE,
    refuse BOOLEAN NOT NULL DEFAULT FALSE,
    FOREIGN KEY (id_utilisateur) REFERENCES UTILISATEUR(id_utilisateur),
    FOREIGN KEY (id_tache) REFERENCES TACHE(id_tache) ON DELETE CASCADE
);

-- =====================================================================
-- Mise à jour des bases existantes
-- CREATE TABLE IF NOT EXISTS ne modifie pas une table qui existe déjà.
-- Cette procédure ajoute les colonnes manquantes, seulement si elles n'existent pas :
-- le script peut donc être réexécuté après chaque git pull, sans ALTER TABLE à la main.
-- =====================================================================
DROP PROCEDURE IF EXISTS ajouter_colonne_si_absente;
DELIMITER $$
CREATE PROCEDURE ajouter_colonne_si_absente(IN p_table VARCHAR(64), IN p_colonne VARCHAR(64), IN p_definition VARCHAR(255))
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE()
          AND LOWER(TABLE_NAME) = LOWER(p_table)
          AND LOWER(COLUMN_NAME) = LOWER(p_colonne)
    ) THEN
        SET @requete = CONCAT('ALTER TABLE ', p_table, ' ADD COLUMN ', p_colonne, ' ', p_definition);
        PREPARE instruction FROM @requete;
        EXECUTE instruction;
        DEALLOCATE PREPARE instruction;
    END IF;
END$$
DELIMITER ;

CALL ajouter_colonne_si_absente('UTILISATEUR', 'nb_echecs_connexion', 'INT NOT NULL DEFAULT 0');
CALL ajouter_colonne_si_absente('UTILISATEUR', 'est_verrouille', 'BOOLEAN NOT NULL DEFAULT FALSE');
CALL ajouter_colonne_si_absente('TACHE', 'description', 'TEXT');
CALL ajouter_colonne_si_absente('TACHE', 'heures_prevues', 'DECIMAL(10, 2) NOT NULL DEFAULT 0');
CALL ajouter_colonne_si_absente('TACHE', 'date_debut', 'DATE');
CALL ajouter_colonne_si_absente('TACHE', 'date_fin', 'DATE');
CALL ajouter_colonne_si_absente('TACHE', 'heures_totales', 'DECIMAL(10, 2) NOT NULL DEFAULT 0');
CALL ajouter_colonne_si_absente('TACHE', 'commentaires', 'TEXT NULL');
CALL ajouter_colonne_si_absente('SAISIE_TEMPS', 'approuve', 'BOOLEAN NOT NULL DEFAULT FALSE');
CALL ajouter_colonne_si_absente('SAISIE_TEMPS', 'refuse', 'BOOLEAN NOT NULL DEFAULT FALSE');
CALL ajouter_colonne_si_absente('SAISIE_TEMPS', 'commentaire', 'TEXT NULL');
CALL ajouter_colonne_si_absente('PROJET', 'code', 'VARCHAR(20) NULL UNIQUE');
CALL ajouter_colonne_si_absente('PROJET', 'statut_projet', 'VARCHAR(20) NOT NULL DEFAULT ''EN_ATTENTE''');
CALL ajouter_colonne_si_absente('PROJET', 'wip_max_active', 'INT');
CALL ajouter_colonne_si_absente('PROJET', 'wip_max_revision', 'INT');

DROP PROCEDURE ajouter_colonne_si_absente;

-- 1. Insertion des 3 projets
INSERT IGNORE INTO PROJET (nom, description_projet, est_template, budget_heures, date_debut, date_fin) VALUES 
('Gestion Employés PyQt', 'Développement de l''interface de gestion des employés et des temps de travail avec PyQt6 et MySQL.', 0, 120.50, '2026-11-15', '2026-12-15'),
('Système Surveillance Réseau', 'Application modulaire de capture vidéo et de notifications d''alerte par e-mail sans OpenCV.', 0, 85.00, '2026-11-20', '2026-12-30'),
('Portail de Suivi de Projet', 'Plateforme collaborative de suivi des tâches et des livrables pour l''équipe de développement.', 0, 150.00, '2026-12-01', '2027-01-31');

-- Codes des projets de démonstration (seulement s'ils n'en ont pas encore)
UPDATE PROJET SET code = 'GEP-001' WHERE nom = 'Gestion Employés PyQt' AND code IS NULL;
UPDATE PROJET SET code = 'SSR-001' WHERE nom = 'Système Surveillance Réseau' AND code IS NULL;
UPDATE PROJET SET code = 'PSP-001' WHERE nom = 'Portail de Suivi de Projet' AND code IS NULL;

-- États des projets de démonstration (seulement s'ils sont encore à l'état par défaut)
UPDATE PROJET SET statut_projet = 'ACTIF' WHERE nom = 'Gestion Employés PyQt' AND statut_projet = 'EN_ATTENTE';
UPDATE PROJET SET statut_projet = 'ACTIF' WHERE nom = 'Système Surveillance Réseau' AND statut_projet = 'EN_ATTENTE';

-- Anciennes versions : un projet créé à partir d'un modèle était enregistré comme modèle (est_template = 1).
-- Un vrai modèle n'a pas de dates, un projet en a toujours.
UPDATE PROJET SET est_template = 0 WHERE est_template = 1 AND date_debut IS NOT NULL;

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

-- =====================================================================
-- Données de démonstration (employés, tâches et affectations)
-- Mot de passe de tous les nouveaux comptes : lag2026
-- Les tâches ont des id fixes (1001+) : réexécuter le script ne crée pas de doublons.
-- =====================================================================

-- 3. Employés actifs
INSERT IGNORE INTO UTILISATEUR (nom, prenom, courriel, mot_de_passe_hash, id_role, est_actif) VALUES
    ('Gagnon',   'Marie-Ève', 'marie.gagnon@lag.ca',    '901350931a3348eb79b665e4bfdc56c2076098ea3ab951419ced193696a7cb13', 3, TRUE),
    ('Bouchard', 'Olivier',   'olivier.bouchard@lag.ca', '901350931a3348eb79b665e4bfdc56c2076098ea3ab951419ced193696a7cb13', 3, TRUE),
    ('Côté',     'Sophie',    'sophie.cote@lag.ca',      '901350931a3348eb79b665e4bfdc56c2076098ea3ab951419ced193696a7cb13', 3, TRUE),
    ('Lavoie',   'Mathieu',   'mathieu.lavoie@lag.ca',   '901350931a3348eb79b665e4bfdc56c2076098ea3ab951419ced193696a7cb13', 3, TRUE);

-- 4. Comptes en attente d'approbation (pour tester la page « Comptes en attente »)
INSERT IGNORE INTO UTILISATEUR (nom, prenom, courriel, mot_de_passe_hash, id_role, est_actif) VALUES
    ('Fortin',   'Julien',    'julien.fortin@lag.ca',    '901350931a3348eb79b665e4bfdc56c2076098ea3ab951419ced193696a7cb13', 3, FALSE),
    ('Gauthier', 'Noémie',    'noemie.gauthier@lag.ca',  '901350931a3348eb79b665e4bfdc56c2076098ea3ab951419ced193696a7cb13', 3, FALSE);

-- 5. Tâches (un peu dans chaque colonne du Kanban)
INSERT IGNORE INTO TACHE (id_tache, id_projet, titre, description, heures_prevues, date_debut, date_fin, statut_tache) VALUES
-- Projet 'Gestion Employés PyQt' (en cours)
(1001, (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), 'Maquettes des écrans', 'Maquettes de la connexion, de la liste des employés et de la feuille de temps.', 8.00, '2026-11-15', '2026-11-17', 'TERMINEE'),
(1002, (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), 'Schéma de la base de données', 'Tables UTILISATEUR, PROJET, TACHE et AFFECTATION.', 6.00, '2026-11-15', '2026-11-18', 'TERMINEE'),
(1003, (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), 'Page de connexion', 'Connexion par courriel et mot de passe haché, nom et rôle dans l''entête.', 10.00, '2026-11-17', '2026-11-21', 'ACTIVE'),
(1004, (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), 'Liste des employés', 'Affichage et recherche des employés actifs.', 8.00, '2026-11-18', '2026-11-24', 'ACTIVE'),
(1005, (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), 'Feuille de temps hebdomadaire', 'Saisie des heures par tâche et par jour, avec une note.', 16.00, '2026-11-20', '2026-12-02', 'EN_ATTENTE'),
(1006, (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), 'Approbation des feuilles de temps', 'Le gestionnaire approuve la feuille, qui devient verrouillée.', 10.00, '2026-11-25', '2026-12-05', 'EN_ATTENTE'),
(1007, (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), 'Tests unitaires', 'Tests des fonctions de database.py.', 12.00, '2026-12-01', '2026-12-10', 'EN_ATTENTE'),
(1008, (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), 'Revue de la création de compte', 'Relecture du code et vérification des validations.', 3.00, '2026-11-16', '2026-11-19', 'REVISION'),
-- Projet 'Système Surveillance Réseau' (démarre bientôt)
(1009, (SELECT id_projet FROM PROJET WHERE nom = 'Système Surveillance Réseau'), 'Capture vidéo des caméras', 'Lecture des flux vidéo sans OpenCV.', 20.00, '2026-11-20', '2026-12-05', 'ACTIVE'),
(1010, (SELECT id_projet FROM PROJET WHERE nom = 'Système Surveillance Réseau'), 'Détection de mouvement', 'Comparaison d''images successives pour détecter un mouvement.', 16.00, '2026-11-25', '2026-12-12', 'EN_ATTENTE'),
(1011, (SELECT id_projet FROM PROJET WHERE nom = 'Système Surveillance Réseau'), 'Alertes par courriel', 'Envoi d''un courriel lors d''une détection.', 10.00, '2026-11-20', '2026-11-27', 'REVISION'),
(1012, (SELECT id_projet FROM PROJET WHERE nom = 'Système Surveillance Réseau'), 'Journal des événements', 'Historique des alertes avec la date et l''heure.', 6.00, '2026-12-10', '2026-12-20', 'EN_ATTENTE'),
-- Projet 'Portail de Suivi de Projet' (pas encore commencé)
(1013, (SELECT id_projet FROM PROJET WHERE nom = 'Portail de Suivi de Projet'), 'Analyse des besoins', 'Rencontres avec les équipes pour définir les fonctionnalités.', 12.00, '2026-12-01', '2026-12-08', 'EN_ATTENTE'),
(1014, (SELECT id_projet FROM PROJET WHERE nom = 'Portail de Suivi de Projet'), 'Tableau de bord des livrables', 'Vue d''ensemble des livrables et de leur échéance.', 24.00, '2026-12-08', '2027-01-10', 'EN_ATTENTE'),
(1015, (SELECT id_projet FROM PROJET WHERE nom = 'Portail de Suivi de Projet'), 'Gestion des droits d''accès', 'Règles d''accès selon le rôle (RBAC).', 14.00, '2026-12-15', '2027-01-15', 'EN_ATTENTE');

-- 5b. Sous-tâches (id_tache_parente = id de la tâche parente)
INSERT IGNORE INTO TACHE (id_tache, id_projet, id_tache_parente, titre, description, heures_prevues, date_debut, date_fin, statut_tache) VALUES
-- Sous-tâches de 1003 « Page de connexion »
(1016, (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), 1003, 'Formulaire de connexion', 'Champs courriel et mot de passe, bouton de connexion.', 3.00, '2026-11-17', '2026-11-18', 'TERMINEE'),
(1017, (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), 1003, 'Hachage du mot de passe', 'Hachage SHA-256 et comparaison avec la base de données.', 2.00, '2026-11-17', '2026-11-19', 'TERMINEE'),
(1018, (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), 1003, 'Validation et messages d''erreur', 'Champs vides, compte inactif, identifiants invalides.', 3.00, '2026-11-18', '2026-11-20', 'ACTIVE'),
(1019, (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), 1003, 'Redirection selon le rôle', 'Ouverture de la bonne fenêtre selon Admin, Gestionnaire ou Employé.', 2.00, '2026-11-20', '2026-11-21', 'EN_ATTENTE'),
-- Sous-tâches de 1004 « Liste des employés »
(1020, (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), 1004, 'Requête des employés actifs', 'Fonction chercher_list_employes() dans database.py.', 2.00, '2026-11-18', '2026-11-20', 'TERMINEE'),
(1021, (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), 1004, 'Tableau avec recherche', 'QTableWidget et filtre par prénom, nom ou rôle.', 4.00, '2026-11-19', '2026-11-23', 'ACTIVE'),
(1022, (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), 1004, 'Bouton Nouvel employé', 'Visible seulement pour l''administrateur.', 2.00, '2026-11-22', '2026-11-24', 'EN_ATTENTE'),
-- Sous-tâches de 1005 « Feuille de temps hebdomadaire »
(1023, (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), 1005, 'Grille hebdomadaire', 'Tableau avec une colonne par jour de la semaine.', 6.00, '2026-11-20', '2026-11-26', 'EN_ATTENTE'),
(1024, (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), 1005, 'Saisie des heures et note', 'Heure de début, heure de fin et note par entrée.', 6.00, '2026-11-26', '2026-12-01', 'EN_ATTENTE'),
(1025, (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), 1005, 'Totaux par jour et par semaine', 'Calcul et affichage des totaux.', 4.00, '2026-11-28', '2026-12-02', 'EN_ATTENTE');

-- Sous-sous-tâche : doit venir APRÈS son parent 1018 (clé étrangère)
INSERT IGNORE INTO TACHE (id_tache, id_projet, id_tache_parente, titre, description, heures_prevues, date_debut, date_fin, statut_tache) VALUES
(1026, (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt'), 1018, 'Message « mot de passe incorrect »', 'Affichage d''un QMessageBox clair sans révéler quel champ est faux.', 1.00, '2026-11-19', '2026-11-20', 'ACTIVE');

-- 6. Affectations (employé -> tâche)
INSERT IGNORE INTO AFFECTATION (id_utilisateur, id_tache) VALUES
-- Compte de test 'employé' : tâches dans 2 projets (le 3e projet ne doit pas apparaître)
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'employé'), 1003),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'employé'), 1005),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'employé'), 1009),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'employé'), 1011),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'emeric.renaud@hotmail.com'), 1002),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'emeric.renaud@hotmail.com'), 1003),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'joebraw@hotmail.com'), 1001),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'joebraw@hotmail.com'), 1004),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'marie.gagnon@lag.ca'), 1001),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'marie.gagnon@lag.ca'), 1008),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'marie.gagnon@lag.ca'), 1013),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'olivier.bouchard@lag.ca'), 1004),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'olivier.bouchard@lag.ca'), 1005),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'olivier.bouchard@lag.ca'), 1007),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'olivier.bouchard@lag.ca'), 1010),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'sophie.cote@lag.ca'), 1009),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'sophie.cote@lag.ca'), 1010),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'sophie.cote@lag.ca'), 1012),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'mathieu.lavoie@lag.ca'), 1006),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'mathieu.lavoie@lag.ca'), 1014),
((SELECT id_utilisateur FROM UTILISATEUR WHERE courriel = 'mathieu.lavoie@lag.ca'), 1015);

UPDATE TACHE
SET commentaires = 'Première version des maquettes déposée.'
WHERE id_tache = 1001;

UPDATE TACHE
SET commentaires = 'Hachage SHA-256 testé avec succès.'
WHERE id_tache = 1003;
