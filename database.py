import mysql.connector
import hashlib
from datetime import datetime

# Compte MySQL commun de l'équipe, créé par db_schema_init.sql.
DB_CONFIG = {
    "host": "localhost",
    "user": "lag_app",
    "password": "LagApp2026!",
    "database": "uqac_gestion_projets_db",
}


def ouvrir_connexion():
    return mysql.connector.connect(**DB_CONFIG)


if __name__ == "__main__":
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    curseur.execute("SELECT * FROM ROLE")
    print(curseur.fetchall())
    connexion.close()

def chercher_list_employes():
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
            SELECT u.id_utilisateur, u.prenom, u.nom, r.description AS role
            FROM UTILISATEUR u
            JOIN ROLE r ON u.id_role = r.id_role
            WHERE u.est_actif = TRUE
            ORDER BY u.nom, u.prenom
        """)
        return curseur.fetchall()   # (id_utilisateur, prenom, nom, role)
    finally:
        curseur.close()
        connexion.close()

def chercher_list_gestionnaires():
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
            SELECT u.id_utilisateur, u.prenom, u.nom, r.description AS role
            FROM UTILISATEUR u
            JOIN ROLE r ON u.id_role = r.id_role
            WHERE u.est_actif = TRUE
              AND r.code_role = 'GESTIONNAIRE'
            ORDER BY u.nom, u.prenom
        """)
        return curseur.fetchall()   # (id_utilisateur, prenom, nom, role)
    finally:
        curseur.close()
        connexion.close()

class ProjetExistantError(Exception):
    pass

def inserer_projer_avec_gestionnaires(nom, description_projet, modele, date_debut, date_fin, liste_gestionnaires):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()

    try:
        est_template = 0 if modele == "Aucun" else 1

        requete_projet = """
            INSERT INTO PROJET (nom, description_projet, est_template, date_debut, date_fin)
            VALUES (%s, %s, %s, %s, %s)
        """
        valeurs_projet = (nom, description_projet, est_template, date_debut, date_fin)
        curseur.execute(requete_projet, valeurs_projet)

        # Récupérer l'ID du projet qui vient d'être créé
        id_nouveau_projet = curseur.lastrowid

        # 2. Insertion des gestionnaires dans la table de liaison (PROJET_GESTIONNAIRE)
        if liste_gestionnaires:
            requete_gestionnaire = """
                INSERT INTO PROJET_GESTIONNAIRE (id_projet, id_utilisateur)
                VALUES (%s, %s)
            """
            
            valeurs_liaison = []
            for employe in liste_gestionnaires:
                # On suppose que l'ID de l'utilisateur est à la première position (index 0) du tuple de l'employé
                id_utilisateur = employe[0] 
                valeurs_liaison.append((id_nouveau_projet, id_utilisateur))

            curseur.executemany(requete_gestionnaire, valeurs_liaison)

        # Valider toutes les modifications dans MySQL
        connexion.commit()
        return True

    except Exception as e:
        connexion.rollback() # Annule tout en cas d'erreur
        print(f"Erreur lors de l'insertion du projet : {e}")
        return False

    finally:
        curseur.close()
        connexion.close()

def chercher_list_projets():
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
            SELECT id_projet, nom
            FROM PROJET
            ORDER BY nom
        """)
        return curseur.fetchall()   # [(id_projet, nom), ...]
    finally:
        curseur.close()
        connexion.close()

def verifier_connexion(courriel, mot_de_passe):
    mdp_hash = hashlib.sha256(mot_de_passe.encode()).hexdigest()
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
            SELECT u.id_utilisateur, u.prenom, u.nom, r.code_role,u.est_actif
            FROM UTILISATEUR u
            JOIN ROLE r ON u.id_role = r.id_role
            WHERE u.courriel = %s AND u.mot_de_passe_hash = %s 
        """, (courriel, mdp_hash))

        resultat = curseur.fetchone()
        if resultat:
            id_utilisateur, prenom, nom, code_role, est_actif = resultat
            return {
                "id_utilisateur": id_utilisateur,
                "prenom": prenom,
                "nom": nom,
                "role": code_role,
                "est_actif": est_actif
            }
        else:
            return None  # Connexion échouée
    finally:
        curseur.close()
        connexion.close()

def chercher_comptes_en_attente():
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
            SELECT id_utilisateur, prenom, nom, courriel FROM UTILISATEUR WHERE est_actif = FALSE
        """)
        return curseur.fetchall()   # (id_utilisateur, prenom, nom, courriel)
    finally:
        curseur.close()
        connexion.close()

def approuver_compte(id_utilisateur, id_role):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
            UPDATE UTILISATEUR SET id_role = %s, est_actif = TRUE WHERE id_utilisateur = %s
        """, (id_role, id_utilisateur))
        connexion.commit()
        return True
    except Exception as e:
        connexion.rollback()
        print(f"Erreur lors de l'approbation du compte : {e}")
        return False
    finally:
            curseur.close()
            connexion.close()


def creer_tache_assignee(id_gestionnaire, id_projet, titre, id_employe, heures_estimees):
    titre = titre.strip()
    if not titre or len(titre) > 150:
        raise ValueError("Le titre doit contenir moin de 150 caracteres.")

    connexion = ouvrir_connexion()
    curseur = connexion.cursor()

    try:
        connexion.start_transaction()

        curseur.execute("""
            INSERT INTO TACHE (id_projet, titre, heures_estimees)
            SELECT pg.id_projet, %s, %s
            FROM PROJET_GESTIONNAIRE pg
            JOIN UTILISATEUR u ON u.id_utilisateur = pg.id_utilisateur
            JOIN ROLE r ON r.id_role = u.id_role
            WHERE pg.id_projet = %s AND pg.id_utilisateur = %s
              AND u.est_actif = TRUE AND r.code_role = 'GESTIONNAIRE'
        """, (titre, heures_estimees, id_projet, id_gestionnaire))

        if curseur.rowcount !=1:
            raise ValueError("Seul le gestionnaire assigner peut creer une tache")

        id_tache = curseur.lastrowid

        curseur.execute("""
            INSERT INTO AFFECTATION (id_utilisateur, id_tache)
            SELECT u.id_utilisateur, %s
            FROM UTILISATEUR u
            JOIN ROLE r ON r.id_role = u.id_role
            WHERE u.id_utilisateur = %s
              AND u.est_actif = TRUE AND r.code_role = 'EMPLOYE'
        """, (id_tache, id_employe))

        if curseur.rowcount != 1:
            raise ValueError("Choisis un employé actif.")

        connexion.commit()
        return id_tache

    except Exception:
        connexion.rollback()
        raise

    finally:
        curseur.close()
        connexion.close()


def chercher_taches_employe(id_employe, id_projet):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()

    try:
        curseur.execute("""
            SELECT t.id_tache, t.titre, p.nom, t.statut_tache
            FROM AFFECTATION a
            JOIN TACHE t ON t.id_tache = a.id_tache
            JOIN PROJET p ON p.id_projet = t.id_projet
            WHERE a.id_utilisateur = %s AND t.id_projet = %s
            ORDER BY t.id_tache DESC
        """, (id_employe,id_projet))
        return curseur.fetchall()

    finally:
        curseur.close()
        connexion.close()



def ajouter_heures_tache(id_tache, heures, id_utilisateur, date_saisie, heure_debut, heure_fin):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
        INSERT INTO SAISIE_TEMPS (id_utilisateur, id_tache, date_saisie, heure_debut, heure_fin, heures)
        VALUES (%s, %s, %s, %s, %s, %s)""", (id_utilisateur, id_tache, date_saisie, heure_debut, heure_fin, heures))
        connexion.commit()
    except Exception:
        connexion.rollback()
        raise
    finally:
        curseur.close()
        connexion.close()


def chercher_saisies_employe_semaine(id_employe, date_debut, date_fin):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
        SELECT s.id_saisie, s.date_saisie, s.heure_debut, s.heure_fin, p.nom, s.approuve
        FROM SAISIE_TEMPS s
        JOIN TACHE t ON t.id_tache = s.id_tache
        JOIN PROJET p ON p.id_projet = t. id_projet
        WHERE s.id_utilisateur = %s AND s.date_saisie BETWEEN %s and %s
        ORDER BY s.date_saisie, s.heure_debut
        """, (id_employe, date_debut, date_fin))

        return [(id_saisie,jour, (datetime.min + debut).time(), (datetime.min +fin).time(), projet, bool(approuve)) for id_saisie,jour, debut, fin, projet, approuve in curseur.fetchall()]

    finally:
        curseur.close()
        connexion.close()


def chercher_saisies_semaine(id_utilisateur, date_debut, date_fin):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
        SELECT s.date_saisie, s.heure_debut, s.heure_fin, p.nom, s.approuve
        FROM SAISIE_TEMPS s
        JOIN TACHE t ON t.id_tache = s.id_tache
        JOIN PROJET p ON p.id_projet = t. id_projet
        WHERE s.id_utilisateur = %s AND s.date_saisie BETWEEN %s AND %s
        ORDER BY s.date_saisie, s.heure_debut
        """, (id_utilisateur, date_debut, date_fin))
        
        return [(jour,(datetime.min + debut).time(),(datetime.min + fin).time(),projet, bool(approuve)) for jour, debut, fin, projet, approuve in curseur.fetchall()]

    finally:
        curseur.close()
        connexion.close()


def chercher_temps_tache(id_tache):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("SELECT heures_estimees, heures_totales FROM TACHE WHERE id_tache = %s", (id_tache,))
        return curseur.fetchone()
    finally:
        curseur.close()
        connexion.close()

def chercher_projets_employe(id_employe):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
        SELECT DISTINCT p.nom
        FROM AFFECTATION a
        JOIN TACHE t ON t.id_tache = a.id_tache
        JOIN PROJET p ON p.id_projet = t.id_projet
        WHERE a.id_utilisateur = %s
        ORDER BY p.nom
        """, (id_employe,))

        return [ligne[0] for ligne in curseur.fetchall()]

    finally:
        curseur.close()
        connexion.close()

def approuver_saisie(id_saisie):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("UPDATE SAISIE_TEMPS SET approuve = TRUE WHERE id_saisie = %s AND approuve = FALSE", (id_saisie,))
        modifie = curseur.rowcount == 1
        if modifie:
            curseur.execute("""
            UPDATE TACHE t
            JOIN SAISIE_TEMPS s ON s.id_tache = t.id_tache
            SET t.heures_totales = t.heures_totales + s.heures
            WHERE s.id_saisie = %s
            """, (id_saisie,))
        connexion.commit()
        return modifie
    except Exception:
        connexion.rollback()
        raise
    finally:
        curseur.close()
        connexion.close()

def chercher_statuts_approbation():
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
        SELECT id_utilisateur, COUNT(*), SUM(approuve = FALSE)
        FROM SAISIE_TEMPS
        GROUP BY id_utilisateur
        """)
        return {id_u: (int(total), int(attente)) for id_u, total, attente in curseur.fetchall()}
    finally:
        curseur.close()
        connexion.close()