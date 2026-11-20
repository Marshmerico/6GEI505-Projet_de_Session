# 6GEI505-Projet_de_Session
Projet de session pour le cours - 6GEI505 - Méthodes de gestion de projets informatiques - Automne 2026

## Installation de la base de données
1. Exécuter `db_schema_init.sql` dans MySQL Workbench (connecté avec votre compte root).
2. Installer le connecteur : `py -m pip install mysql-connector-python`
3. Lancer l'application : `py app.py`

L'application se connecte avec le compte commun `lag_app` créé par le script.
Les paramètres de connexion sont dans `database.py` (`DB_CONFIG`).


# Voir bd utilisateur
SELECT u.id_utilisateur, u.prenom, u.nom, u.courriel, r.code_role, u.mot_de_passe_hash
FROM UTILISATEUR u
JOIN ROLE r ON r.id_role = u.id_role;

# Voir bd projet
SELECT
    p.id_projet,
    p.nom AS nom_projet,
    p.description_projet,
    p.budget_heures,
    GROUP_CONCAT(CONCAT(u.prenom, ' ', u.nom) SEPARATOR ', ') AS gestionnaires
FROM PROJET p
LEFT JOIN PROJET_GESTIONNAIRE pg ON p.id_projet = pg.id_projet
LEFT JOIN UTILISATEUR u ON pg.id_utilisateur = u.id_utilisateur
GROUP BY p.id_projet, p.nom, p.description_projet, p.budget_heures;

# Voir bd tache
SELECT
    t.id_tache,
    t.titre,
    t.statut_tache,
    t.id_tache_parente,
    parent.titre AS titre_parent,
    t.commentaires
FROM TACHE t
LEFT JOIN TACHE parent ON parent.id_tache = t.id_tache_parente
WHERE t.id_projet = (SELECT id_projet FROM PROJET WHERE nom = 'Gestion Employés PyQt')
ORDER BY COALESCE(t.id_tache_parente, t.id_tache), t.id_tache_parente IS NOT NULL, t.id_tache;