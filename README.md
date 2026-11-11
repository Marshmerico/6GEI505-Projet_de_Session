# 6GEI505-Projet_de_Session
Projet de session pour le cours - 6GEI505 - Méthodes de gestion de projets informatiques - Automne 2026

## Installation de la base de données
1. Exécuter `db_schema_init.sql` dans MySQL Workbench (connecté avec votre compte root).
2. Installer le connecteur : `py -m pip install mysql-connector-python`
3. Lancer l'application : `py app.py`

L'application se connecte avec le compte commun `lag_app` créé par le script.
Les paramètres de connexion sont dans `database.py` (`DB_CONFIG`).


SELECT u.id_utilisateur, u.prenom, u.nom, u.courriel, r.code_role, u.mot_de_passe_hash
FROM UTILISATEUR u
JOIN ROLE r ON r.id_role = u.id_role;