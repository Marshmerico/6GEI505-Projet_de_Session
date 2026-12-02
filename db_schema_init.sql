-- =====================================================================
-- LAG Inc. - Gestion de projets et du temps
-- Script de la base de données : schéma complet + données de démonstration finales.
--
-- ATTENTION : ce script SUPPRIME puis recrée la base uqac_gestion_projets_db.
-- Toutes les données locales sont remplacées par les données de démonstration.
--
-- Mot de passe de tous les comptes de démonstration : Lag2026!
-- =====================================================================

DROP DATABASE IF EXISTS uqac_gestion_projets_db;
CREATE DATABASE uqac_gestion_projets_db
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE uqac_gestion_projets_db;

CREATE USER IF NOT EXISTS 'lag_app'@'localhost' IDENTIFIED BY 'LagApp2026!';
GRANT ALL PRIVILEGES ON uqac_gestion_projets_db.* TO 'lag_app'@'localhost';

-- =====================================================================
-- Schéma
-- =====================================================================

CREATE TABLE ROLE (
    id_role INT AUTO_INCREMENT PRIMARY KEY,
    code_role VARCHAR(20) NOT NULL UNIQUE,
    description VARCHAR(255)
);

CREATE TABLE UTILISATEUR (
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

CREATE TABLE PROJET (
    id_projet INT AUTO_INCREMENT PRIMARY KEY,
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

CREATE TABLE PROJET_GESTIONNAIRE (
    id_projet INT,
    id_utilisateur INT,
    PRIMARY KEY (id_projet, id_utilisateur),
    FOREIGN KEY (id_projet) REFERENCES PROJET(id_projet) ON DELETE CASCADE,
    FOREIGN KEY (id_utilisateur) REFERENCES UTILISATEUR(id_utilisateur) ON DELETE CASCADE
);

CREATE TABLE TACHE (
    id_tache INT AUTO_INCREMENT PRIMARY KEY,
    id_projet INT NOT NULL,
    id_tache_parente INT NULL,
    titre VARCHAR(150) NOT NULL,
    description TEXT,
    heures_prevues DECIMAL(10, 2) NOT NULL DEFAULT 0,
    date_debut DATE,
    date_fin DATE,
    statut_tache VARCHAR(20) NOT NULL DEFAULT 'EN_ATTENTE',
    heures_totales DECIMAL(10, 2) NOT NULL DEFAULT 0,
    commentaires TEXT NULL,
    FOREIGN KEY (id_projet) REFERENCES PROJET(id_projet),
    FOREIGN KEY (id_tache_parente) REFERENCES TACHE(id_tache)
);

CREATE TABLE AFFECTATION (
    id_affectation INT AUTO_INCREMENT PRIMARY KEY,
    id_utilisateur INT NOT NULL,
    id_tache INT NOT NULL,
    UNIQUE (id_utilisateur, id_tache),
    FOREIGN KEY (id_utilisateur) REFERENCES UTILISATEUR(id_utilisateur),
    FOREIGN KEY (id_tache) REFERENCES TACHE(id_tache) ON DELETE CASCADE
);

CREATE TABLE SAISIE_TEMPS (
    id_saisie INT AUTO_INCREMENT PRIMARY KEY,
    id_utilisateur INT NOT NULL,
    id_tache INT NOT NULL,
    date_saisie DATE NOT NULL,
    heure_debut TIME NOT NULL,
    heure_fin TIME NOT NULL,
    heures DECIMAL(10, 2) NOT NULL,
    approuve BOOLEAN NOT NULL DEFAULT FALSE,
    refuse BOOLEAN NOT NULL DEFAULT FALSE,
    commentaire TEXT NULL,
    FOREIGN KEY (id_utilisateur) REFERENCES UTILISATEUR(id_utilisateur),
    FOREIGN KEY (id_tache) REFERENCES TACHE(id_tache) ON DELETE CASCADE
);

-- =====================================================================
-- Données de démonstration
-- =====================================================================

INSERT INTO ROLE (id_role, code_role, description) VALUES
    (1, 'ADMIN', 'Administrateur'),
    (2, 'GESTIONNAIRE', 'Gestionnaire de projet'),
    (3, 'EMPLOYE', 'Employé');

-- Utilisateurs : 2 administrateurs, 2 gestionnaires, 6 employés actifs
-- (Catherine Roy est verrouillée après 3 échecs) et 2 comptes en attente d'approbation.
INSERT INTO UTILISATEUR (id_utilisateur, prenom, nom, courriel, mot_de_passe_hash, id_role, est_actif, nb_echecs_connexion, est_verrouille) VALUES
    (1, 'Zachary', 'Harvey', 'zachary.harvey@lag.ca', '4c78a74c881bc210b57c8f228898669c9872a1f104b2f7a55fa9ae3c70291664', 1, TRUE, 0, FALSE),
    (2, 'Lucie', 'Simard', 'lucie.simard@lag.ca', '4c78a74c881bc210b57c8f228898669c9872a1f104b2f7a55fa9ae3c70291664', 1, TRUE, 0, FALSE),
    (3, 'Louise', 'Villeneuve', 'louise.villeneuve@lag.ca', '4c78a74c881bc210b57c8f228898669c9872a1f104b2f7a55fa9ae3c70291664', 2, TRUE, 0, FALSE),
    (4, 'Pierre', 'Tremblay', 'pierre.tremblay@lag.ca', '4c78a74c881bc210b57c8f228898669c9872a1f104b2f7a55fa9ae3c70291664', 2, TRUE, 0, FALSE),
    (5, 'Marie-Ève', 'Gagnon', 'marie.gagnon@lag.ca', '4c78a74c881bc210b57c8f228898669c9872a1f104b2f7a55fa9ae3c70291664', 3, TRUE, 0, FALSE),
    (6, 'Olivier', 'Bouchard', 'olivier.bouchard@lag.ca', '4c78a74c881bc210b57c8f228898669c9872a1f104b2f7a55fa9ae3c70291664', 3, TRUE, 0, FALSE),
    (7, 'Sophie', 'Côté', 'sophie.cote@lag.ca', '4c78a74c881bc210b57c8f228898669c9872a1f104b2f7a55fa9ae3c70291664', 3, TRUE, 0, FALSE),
    (8, 'Mathieu', 'Lavoie', 'mathieu.lavoie@lag.ca', '4c78a74c881bc210b57c8f228898669c9872a1f104b2f7a55fa9ae3c70291664', 3, TRUE, 0, FALSE),
    (9, 'Antoine', 'Girard', 'antoine.girard@lag.ca', '4c78a74c881bc210b57c8f228898669c9872a1f104b2f7a55fa9ae3c70291664', 3, TRUE, 0, FALSE),
    (10, 'Catherine', 'Roy', 'catherine.roy@lag.ca', '4c78a74c881bc210b57c8f228898669c9872a1f104b2f7a55fa9ae3c70291664', 3, TRUE, 3, TRUE),
    (11, 'Julien', 'Fortin', 'julien.fortin@lag.ca', '4c78a74c881bc210b57c8f228898669c9872a1f104b2f7a55fa9ae3c70291664', 3, FALSE, 0, FALSE),
    (12, 'Noémie', 'Gauthier', 'noemie.gauthier@lag.ca', '4c78a74c881bc210b57c8f228898669c9872a1f104b2f7a55fa9ae3c70291664', 3, FALSE, 0, FALSE);

-- Projets : 2 actifs, 1 en attente, 1 complété et 1 modèle
INSERT INTO PROJET (id_projet, code, statut_projet, nom, description_projet, est_template, budget_heures, date_debut, date_fin) VALUES
    (1, 'GEP-001', 'ACTIF', 'Gestion des employés et du temps', 'Application de bureau pour gérer les employés, les projets et les feuilles de temps de LAG Inc.', 0, 160, '2026-11-02', '2026-12-23'),
    (2, 'SSR-001', 'ACTIF', 'Système de surveillance réseau', 'Capture des caméras du réseau, détection de mouvement et alertes par courriel.', 0, 90, '2026-11-16', '2027-01-22'),
    (3, 'PSL-001', 'EN_ATTENTE', 'Portail de suivi des livrables', 'Portail web pour suivre les livrables et leurs échéances avec les clients.', 0, 140, '2026-12-14', '2027-02-26'),
    (4, 'MSC-001', 'COMPLETE', 'Migration du serveur de courriel', 'Migration des boîtes courriel vers le nouveau serveur de l''entreprise.', 0, 40, '2026-10-05', '2026-11-13'),
    (5, NULL, 'EN_ATTENTE', 'Modèle - Application de bureau', 'Étapes habituelles d''un projet d''application de bureau.', 1, 120, NULL, NULL);

-- Gestionnaires : Louise Villeneuve (3) et Pierre Tremblay (4)
INSERT INTO PROJET_GESTIONNAIRE (id_projet, id_utilisateur) VALUES
    (1, 3), (1, 4), (2, 3), (3, 4), (4, 4);

-- Tâches de premier niveau (projets 1 à 4, puis le modèle)
INSERT INTO TACHE (id_tache, id_projet, id_tache_parente, titre, description, heures_prevues, date_debut, date_fin, statut_tache) VALUES
    (101, 1, NULL, 'Analyse et maquettes des écrans', 'Maquettes de la connexion, des projets, du Kanban et de la feuille de temps.', 12.00, '2026-11-02', '2026-11-09', 'TERMINEE'),
    (102, 1, NULL, 'Base de données', 'Schéma MySQL : utilisateurs, projets, tâches, affectations et saisies de temps.', 10.00, '2026-11-02', '2026-11-11', 'TERMINEE'),
    (103, 1, NULL, 'Module de connexion', 'Connexion, verrouillage du compte et redirection selon le rôle.', 14.00, '2026-11-09', '2026-12-22', 'ACTIVE'),
    (104, 1, NULL, 'Gestion des projets et des tâches', 'Liste des projets, Kanban, sous-tâches et modèles de projets.', 30.00, '2026-11-09', '2026-12-22', 'ACTIVE'),
    (105, 1, NULL, 'Feuille de temps', 'Saisie des heures par les employés et approbation par le gestionnaire.', 16.00, '2026-11-16', '2026-12-22', 'ACTIVE'),
    (106, 1, NULL, 'Revue du code de création de compte', 'Relecture du code et vérification des validations du formulaire.', 4.00, '2026-11-16', '2026-12-11', 'REVISION'),
    (107, 1, NULL, 'Tests et correctifs', 'Tests de bout en bout et correction des anomalies.', 12.00, '2026-12-07', '2026-12-21', 'EN_ATTENTE'),
    (108, 1, NULL, 'Guide d''utilisation', 'Rédaction du guide d''utilisation avec captures d''écran.', 8.00, '2026-12-01', '2026-12-22', 'EN_ATTENTE'),
    (109, 1, NULL, 'Rapport de suivi des heures', 'Comparaison des heures prévues et réelles par tâche.', 6.00, '2026-11-16', '2026-11-27', 'REVISION'),
    (201, 2, NULL, 'Capture des flux vidéo', 'Lecture des flux des caméras IP du réseau.', 20.00, '2026-11-16', '2027-01-08', 'ACTIVE'),
    (202, 2, NULL, 'Détection de mouvement', 'Comparaison d''images successives pour détecter un mouvement.', 16.00, '2026-12-07', '2027-01-15', 'EN_ATTENTE'),
    (203, 2, NULL, 'Alertes par courriel', 'Envoi d''un courriel au responsable lors d''une détection.', 8.00, '2026-11-16', '2026-12-18', 'REVISION'),
    (204, 2, NULL, 'Journal des événements', 'Historique des alertes avec la date et l''heure.', 6.00, '2027-01-04', '2027-01-22', 'EN_ATTENTE'),
    (205, 2, NULL, 'Choix des caméras', 'Comparaison des modèles de caméras compatibles.', 4.00, '2026-11-16', '2026-11-20', 'TERMINEE'),
    (301, 3, NULL, 'Analyse des besoins', 'Rencontres avec les clients pour définir les fonctionnalités du portail.', 12.00, '2026-12-14', '2026-12-23', 'EN_ATTENTE'),
    (302, 3, NULL, 'Tableau de bord des livrables', 'Vue d''ensemble des livrables et de leurs échéances.', 24.00, '2027-01-04', '2027-02-05', 'EN_ATTENTE'),
    (303, 3, NULL, 'Droits d''accès par rôle', 'Accès au portail selon le rôle de l''utilisateur.', 14.00, '2027-01-11', '2027-02-12', 'EN_ATTENTE'),
    (401, 4, NULL, 'Inventaire des boîtes courriel', 'Liste des comptes et de leur taille avant la migration.', 6.00, '2026-10-05', '2026-10-09', 'TERMINEE'),
    (402, 4, NULL, 'Configuration du nouveau serveur', 'Installation et sécurisation du nouveau serveur de courriel.', 14.00, '2026-10-13', '2026-10-30', 'TERMINEE'),
    (403, 4, NULL, 'Migration des comptes', 'Transfert des boîtes courriel et vérification avec chaque employé.', 12.00, '2026-11-02', '2026-11-11', 'TERMINEE'),
    (404, 4, NULL, 'Formation des employés', 'Présentation du nouveau webmail aux employés.', 4.00, '2026-11-12', '2026-11-13', 'TERMINEE'),
    (501, 5, NULL, 'Analyse des besoins', 'Rencontres avec le client et liste des fonctionnalités.', 10.00, NULL, NULL, 'EN_ATTENTE'),
    (502, 5, NULL, 'Maquettes des écrans', 'Maquettes de chaque écran de l''application.', 8.00, NULL, NULL, 'EN_ATTENTE'),
    (503, 5, NULL, 'Base de données', 'Schéma et script de création de la base de données.', 10.00, NULL, NULL, 'EN_ATTENTE'),
    (504, 5, NULL, 'Développement', 'Programmation des fonctionnalités.', 60.00, NULL, NULL, 'EN_ATTENTE'),
    (508, 5, NULL, 'Tests', 'Tests de bout en bout et correction des anomalies.', 20.00, NULL, NULL, 'EN_ATTENTE'),
    (509, 5, NULL, 'Documentation', 'Guide d''utilisation et documentation technique.', 12.00, NULL, NULL, 'EN_ATTENTE');

-- Sous-tâches (après leur tâche parente, à cause de la clé étrangère)
INSERT INTO TACHE (id_tache, id_projet, id_tache_parente, titre, description, heures_prevues, date_debut, date_fin, statut_tache) VALUES
    (111, 1, 103, 'Formulaire de connexion', 'Champs courriel et mot de passe, bouton de connexion.', 3.00, '2026-11-09', '2026-11-13', 'TERMINEE'),
    (112, 1, 103, 'Hachage des mots de passe', 'Hachage SHA-256 et comparaison avec la base de données.', 2.00, '2026-11-10', '2026-11-13', 'TERMINEE'),
    (113, 1, 103, 'Verrouillage après 3 échecs', 'Compteur d''échecs et verrouillage du compte.', 4.00, '2026-11-16', '2026-12-22', 'ACTIVE'),
    (114, 1, 103, 'Redirection selon le rôle', 'Affichage des pages permises selon le rôle de l''utilisateur.', 2.00, '2026-11-16', '2026-12-11', 'REVISION'),
    (115, 1, 104, 'Kanban des tâches', 'Colonnes En attente, Active, Révision et Terminée avec glisser-déposer.', 10.00, '2026-11-16', '2026-12-22', 'ACTIVE'),
    (116, 1, 104, 'Arborescence des sous-tâches', 'Navigation dans les tâches et les sous-tâches.', 8.00, '2026-11-23', '2026-12-22', 'EN_ATTENTE'),
    (117, 1, 104, 'Modèles de projets', 'Enregistrer un projet comme modèle et créer un projet à partir d''un modèle.', 6.00, '2026-11-30', '2026-12-22', 'EN_ATTENTE'),
    (119, 1, 105, 'Saisie des heures', 'Ajout, modification et suppression des saisies de la semaine.', 8.00, '2026-11-16', '2026-12-22', 'ACTIVE'),
    (120, 1, 105, 'Totaux de la semaine', 'Calcul et affichage du total des heures de la semaine.', 4.00, '2026-11-23', '2026-12-22', 'EN_ATTENTE'),
    (122, 1, 105, 'Approbation des heures', 'Le gestionnaire approuve ou refuse les saisies en attente.', 6.00, '2026-11-30', '2026-12-22', 'EN_ATTENTE'),
    (505, 5, 504, 'Connexion et comptes', 'Connexion, création de compte et gestion des rôles.', 10.00, NULL, NULL, 'EN_ATTENTE'),
    (506, 5, 504, 'Écrans principaux', 'Écrans propres au besoin du client.', 30.00, NULL, NULL, 'EN_ATTENTE'),
    (507, 5, 504, 'Rapports', 'Rapports et exportations.', 20.00, NULL, NULL, 'EN_ATTENTE');

-- Sous-sous-tâche
INSERT INTO TACHE (id_tache, id_projet, id_tache_parente, titre, description, heures_prevues, date_debut, date_fin, statut_tache) VALUES
    (121, 1, 113, 'Message « compte verrouillé »', 'Message clair qui indique de contacter l''administrateur.', 1.00, '2026-11-23', '2026-12-22', 'EN_ATTENTE');

-- Affectations (les employés d'une sous-tâche sont aussi affectés à la tâche parente)
INSERT INTO AFFECTATION (id_utilisateur, id_tache) VALUES
    (5, 101),
    (6, 101),
    (9, 102),
    (5, 103),
    (9, 103),
    (6, 104),
    (7, 104),
    (6, 105),
    (8, 105),
    (9, 106),
    (7, 107),
    (8, 107),
    (5, 108),
    (10, 108),
    (8, 109),
    (7, 201),
    (9, 201),
    (7, 202),
    (9, 203),
    (8, 204),
    (7, 205),
    (5, 301),
    (8, 301),
    (6, 302),
    (9, 303),
    (6, 401),
    (9, 402),
    (6, 403),
    (9, 403),
    (7, 404),
    (5, 111),
    (9, 112),
    (5, 113),
    (9, 114),
    (6, 115),
    (6, 116),
    (7, 117),
    (8, 119),
    (8, 120),
    (6, 122),
    (5, 121);

-- Saisies de temps : approuvées (semaines passées), en attente (semaine en cours) et refusées
INSERT INTO SAISIE_TEMPS (id_utilisateur, id_tache, date_saisie, heure_debut, heure_fin, heures, approuve, refuse, commentaire) VALUES
    (5, 101, '2026-11-03', '08:30', '12:00', 3.50, TRUE, FALSE, 'Maquettes de la connexion et des projets'),
    (5, 101, '2026-11-04', '13:00', '16:30', 3.50, TRUE, FALSE, NULL),
    (6, 101, '2026-11-05', '08:30', '12:00', 3.50, TRUE, FALSE, 'Maquettes du Kanban'),
    (6, 101, '2026-11-06', '13:00', '15:00', 2.00, TRUE, FALSE, NULL),
    (9, 102, '2026-11-03', '08:30', '12:00', 3.50, TRUE, FALSE, NULL),
    (9, 102, '2026-11-04', '08:30', '12:00', 3.50, TRUE, FALSE, NULL),
    (9, 102, '2026-11-05', '13:00', '16:00', 3.00, TRUE, FALSE, 'Script de création des tables'),
    (5, 111, '2026-11-10', '08:30', '11:30', 3.00, TRUE, FALSE, NULL),
    (9, 112, '2026-11-11', '13:00', '15:00', 2.00, TRUE, FALSE, NULL),
    (5, 113, '2026-11-17', '08:30', '10:30', 2.00, TRUE, FALSE, NULL),
    (5, 113, '2026-11-24', '13:00', '14:30', 1.50, FALSE, FALSE, 'Tests du verrouillage'),
    (9, 114, '2026-11-18', '08:30', '10:00', 1.50, TRUE, FALSE, NULL),
    (6, 115, '2026-11-17', '08:30', '12:00', 3.50, TRUE, FALSE, 'Colonnes du Kanban'),
    (6, 115, '2026-11-19', '13:00', '16:30', 3.50, TRUE, FALSE, 'Glisser-déposer'),
    (6, 115, '2026-11-25', '08:30', '11:00', 2.50, FALSE, FALSE, NULL),
    (6, 116, '2026-11-26', '13:00', '14:00', 1.00, FALSE, TRUE, 'Saisie faite sur la mauvaise tâche'),
    (6, 115, '2026-12-01', '08:30', '12:00', 3.50, FALSE, FALSE, NULL),
    (8, 119, '2026-11-17', '09:00', '12:00', 3.00, TRUE, FALSE, NULL),
    (8, 119, '2026-11-18', '13:00', '16:00', 3.00, TRUE, FALSE, 'Fenêtre « Ajouter des heures »'),
    (8, 119, '2026-11-26', '09:00', '11:00', 2.00, FALSE, FALSE, NULL),
    (8, 119, '2026-11-27', '09:00', '10:30', 1.50, FALSE, TRUE, 'Doublon de la saisie du 26 novembre'),
    (8, 109, '2026-11-20', '13:00', '16:00', 3.00, TRUE, FALSE, NULL),
    (9, 106, '2026-11-20', '13:00', '16:45', 3.75, TRUE, FALSE, 'Revue complète du formulaire'),
    (5, 108, '2026-12-01', '08:30', '10:00', 1.50, FALSE, FALSE, 'Plan du guide'),
    (7, 205, '2026-11-16', '09:00', '12:00', 3.00, TRUE, FALSE, NULL),
    (7, 205, '2026-11-19', '13:00', '14:00', 1.00, TRUE, FALSE, NULL),
    (7, 201, '2026-11-17', '08:30', '12:00', 3.50, TRUE, FALSE, NULL),
    (7, 201, '2026-11-18', '08:30', '12:00', 3.50, TRUE, FALSE, NULL),
    (9, 201, '2026-11-19', '08:30', '12:00', 3.50, TRUE, FALSE, NULL),
    (7, 201, '2026-11-24', '08:30', '12:00', 3.50, FALSE, FALSE, NULL),
    (7, 201, '2026-11-30', '08:30', '12:00', 3.50, FALSE, FALSE, 'Caméras du 2e étage'),
    (9, 203, '2026-11-17', '13:00', '16:30', 3.50, TRUE, FALSE, NULL),
    (9, 203, '2026-11-18', '13:00', '16:00', 3.00, TRUE, FALSE, NULL),
    (6, 401, '2026-10-06', '08:30', '12:00', 3.50, TRUE, FALSE, NULL),
    (6, 401, '2026-10-07', '08:30', '11:00', 2.50, TRUE, FALSE, NULL),
    (9, 402, '2026-10-14', '08:30', '12:00', 3.50, TRUE, FALSE, NULL),
    (9, 402, '2026-10-15', '08:30', '12:00', 3.50, TRUE, FALSE, NULL),
    (9, 402, '2026-10-20', '13:00', '16:30', 3.50, TRUE, FALSE, NULL),
    (9, 402, '2026-10-22', '13:00', '16:30', 3.50, TRUE, FALSE, NULL),
    (9, 403, '2026-11-06', '08:30', '12:00', 3.50, TRUE, FALSE, NULL),
    (9, 403, '2026-11-09', '13:00', '16:30', 3.50, TRUE, FALSE, NULL),
    (6, 403, '2026-11-10', '08:30', '12:00', 3.50, TRUE, FALSE, NULL),
    (7, 404, '2026-11-12', '13:00', '16:00', 3.00, TRUE, FALSE, 'Formation de deux groupes');

-- Heures réelles d'une tâche = somme de ses saisies approuvées
UPDATE TACHE t
SET heures_totales = (
    SELECT COALESCE(SUM(s.heures), 0)
    FROM SAISIE_TEMPS s
    WHERE s.id_tache = t.id_tache AND s.approuve = TRUE
)
WHERE t.id_tache > 0;  -- condition sur la clé : compatible avec le « safe update mode » de Workbench

-- Commentaires sur quelques tâches
UPDATE TACHE SET commentaires = 'Maquettes validées par Louise le 9 novembre.' WHERE id_tache = 101;
UPDATE TACHE SET commentaires = 'Prévoir un test avec un compte verrouillé avant la remise.' WHERE id_tache = 113;
UPDATE TACHE SET commentaires = 'Presque toutes les heures prévues sont utilisées : terminer la revue cette semaine.' WHERE id_tache = 106;
UPDATE TACHE SET commentaires = 'Les caméras du 1er étage sont fonctionnelles.' WHERE id_tache = 201;
