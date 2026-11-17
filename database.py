import mysql.connector
import hashlib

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
