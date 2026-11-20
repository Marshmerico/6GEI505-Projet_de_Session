# 6GEI505-Projet_de_Session
Projet de session pour le cours - 6GEI505 - Méthodes de gestion de projets informatiques - Automne 2026

Application de bureau de gestion de projets et du temps pour LAG Inc. (Python, PyQt6, MySQL).

## Installation (Windows 11)
1. Installer **Python 3** et **MySQL Server + MySQL Workbench**.
2. Installer les dépendances Python (depuis le dossier du projet) :
   ```
   py -m pip install -r requirements.txt
   ```
3. Dans MySQL Workbench, connecté avec votre compte **root**, ouvrir `db_schema_init.sql`
   et l'exécuter au complet (bouton éclair).
4. Lancer l'application :
   ```
   py app.py
   ```

L'application se connecte avec le compte MySQL commun `lag_app`, créé par le script.
Les paramètres de connexion sont dans `database.py` (`DB_CONFIG`).

## Mise à jour après un `git pull`
Réexécuter `db_schema_init.sql` au complet dans Workbench. Le script peut être relancé
sans risque :
- les tables existantes sont conservées (`CREATE TABLE IF NOT EXISTS`) ;
- les colonnes ajoutées depuis sont créées automatiquement si elles manquent ;
- les données de démonstration ne sont pas dupliquées (`INSERT IGNORE`).

## Comptes de test
| Courriel | Mot de passe | Rôle |
|---|---|---|
| `admin` | `admin` | Administrateur |
| `gestionnaire` | `gestionnaire` | Gestionnaire (projet « Gestion Employés PyQt ») |
| `employé` | `employé` | Employé (tâches dans 2 projets) |
| `marie.gagnon@lag.ca`, `olivier.bouchard@lag.ca`, `sophie.cote@lag.ca`, `mathieu.lavoie@lag.ca` | `lag2026` | Employés |

Les comptes `admin`, `gestionnaire` et `employé` sont à retirer avant la remise finale.

À savoir pendant les tests :
- après **3 mots de passe erronés**, un compte est verrouillé ; l'admin le débloque dans
  « Comptes en attente » (section « Comptes verrouillés ») ;
- un nouveau compte (bouton « Créer un compte ») doit être approuvé par l'admin avant de
  pouvoir se connecter ;
- à la création ou à la réinitialisation, le mot de passe doit contenir au moins
  8 caractères, une lettre et un chiffre.

## Requêtes utiles (MySQL Workbench)

### Voir les utilisateurs
```sql
SELECT u.id_utilisateur, u.prenom, u.nom, u.courriel, r.code_role, u.mot_de_passe_hash
FROM UTILISATEUR u
JOIN ROLE r ON r.id_role = u.id_role;
```

### Voir les projets
```sql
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
```

### Voir les tâches
```sql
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
```

### Voir les saisies de temps
```sql
SELECT CONCAT(u.prenom, ' ', u.nom) AS employe, t.titre AS tache, s.date_saisie,
       s.heure_debut, s.heure_fin, s.heures, s.approuve
FROM SAISIE_TEMPS s
JOIN UTILISATEUR u ON u.id_utilisateur = s.id_utilisateur
JOIN TACHE t ON t.id_tache = s.id_tache
ORDER BY s.date_saisie, s.heure_debut;
```
