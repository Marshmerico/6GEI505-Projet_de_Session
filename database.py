import mysql.connector
import hashlib
import re
from datetime import date, timedelta

# Compte MySQL commun de l'équipe, créé par db_schema_init.sql.
DB_CONFIG = {
    "host": "localhost",
    "user": "lag_app",
    "password": "LagApp2026!",
    "database": "uqac_gestion_projets_db",
    "connection_timeout": 5,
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
        SELECT u.id_utilisateur, u.prenom, u.nom, r.description AS role, u.est_verrouille
            FROM UTILISATEUR u
            JOIN ROLE r ON u.id_role = r.id_role
            WHERE u.est_actif = TRUE
            ORDER BY u.nom, u.prenom
        """)
        return curseur.fetchall()   # (id_utilisateur, prenom, nom, role, est_verouille)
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

class CompteVerrouilleError(Exception):
    pass

MAX_ECHECS = 3

FORMAT_CODE_PROJET = r"[A-Z0-9-]{2,20}"

def valider_code_et_budget(code, budget_heures):
    """Code : 2 à 20 caractères (lettres, chiffres, tirets), mis en majuscules. Budget : plus de 0 h."""
    code = (code or "").strip().upper()
    if not re.fullmatch(FORMAT_CODE_PROJET, code):
        raise ValueError("Le code du projet doit contenir 2 à 20 caractères : lettres, chiffres ou tirets (ex. LAG-001).")
    if budget_heures is None or budget_heures <= 0:
        raise ValueError("Le budget d'heures doit être plus grand que 0.")
    return code

STATUTS_PROJET_VALIDES = ("EN_ATTENTE", "ACTIF", "COMPLETE")

def valider_statut_projet(statut_projet):
    if statut_projet not in STATUTS_PROJET_VALIDES:
        raise ValueError(f"État de projet invalide : {statut_projet}")
    return statut_projet

def inserer_projer_avec_gestionnaires(nom, description_projet, id_modele, date_debut, date_fin, liste_gestionnaires, code=None, budget_heures=None, statut_projet="EN_ATTENTE"):
    code = valider_code_et_budget(code, budget_heures)
    valider_statut_projet(statut_projet)
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()

    try:

        requete_projet = """
            INSERT INTO PROJET (code, nom, description_projet, est_template, budget_heures, date_debut, date_fin, statut_projet)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
        """
        valeurs_projet = (code, nom, description_projet, 0, budget_heures, date_debut, date_fin, statut_projet)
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
        if id_modele is not None:
            copier_taches(curseur, id_modele, id_nouveau_projet)

        # Valider toutes les modifications dans MySQL
        connexion.commit()
        return True

    except mysql.connector.IntegrityError as e:
        connexion.rollback()
        if e.errno == 1062:          # doublon sur une colonne UNIQUE
            raise ProjetExistantError(nom)
        raise
    except Exception:
        connexion.rollback()
        raise

    finally:
        curseur.close()
        connexion.close()

def verifier_droit_projet(curseur, id_utilisateur, est_admin, id_projet):
    """Lève une ValueError si l'utilisateur ne gère pas ce projet (l'admin a tous les droits)."""
    if est_admin:
        return
    curseur.execute("""
        SELECT 1 FROM PROJET_GESTIONNAIRE
        WHERE id_projet = %s AND id_utilisateur = %s
    """, (id_projet, id_utilisateur))
    if curseur.fetchone() is None:
        raise ValueError("Seul un gestionnaire de ce projet peut faire cette action.")

def verifier_droit_tache(curseur, id_utilisateur, est_admin, id_tache):
    """Même vérification, à partir d'une tâche : on retrouve d'abord son projet."""
    curseur.execute("SELECT id_projet FROM TACHE WHERE id_tache = %s", (id_tache,))
    ligne = curseur.fetchone()
    if ligne is None:
        raise ValueError("Tâche introuvable.")
    verifier_droit_projet(curseur, id_utilisateur, est_admin, ligne[0])

def chercher_list_projets():
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
            SELECT id_projet, nom
            FROM PROJET
            WHERE COALESCE(est_template, FALSE) = FALSE
            ORDER BY nom
        """)
        return curseur.fetchall()   # [(id_projet, nom), ...]
    finally:
        curseur.close()
        connexion.close()

def chercher_list_modeles():
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
            SELECT id_projet, nom
            FROM PROJET
            WHERE est_template = TRUE
            ORDER BY nom
        """)
        return curseur.fetchall()   # [(id_projet, nom), ...]
    finally:
        curseur.close()
        connexion.close()


def chercher_statuts_projets():
    """{id_projet: statut_projet}, pour afficher l'état dans la liste des projets."""
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("SELECT id_projet, statut_projet FROM PROJET")
        return dict(curseur.fetchall())
    finally:
        curseur.close()
        connexion.close()

def chercher_projets_employe(id_employe):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
            SELECT DISTINCT p.id_projet, p.nom
            FROM PROJET p
            JOIN TACHE t       ON t.id_projet = p.id_projet
            JOIN AFFECTATION a ON a.id_tache  = t.id_tache
            WHERE a.id_utilisateur = %s
            ORDER BY p.nom
        """, (id_employe,))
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
            SELECT u.id_utilisateur, u.prenom, u.nom, r.code_role, u.est_actif,
                   u.mot_de_passe_hash, u.nb_echecs_connexion, u.est_verrouille
            FROM UTILISATEUR u
            JOIN ROLE r ON u.id_role = r.id_role
            WHERE u.courriel = %s
        """, (courriel,))
        resultat = curseur.fetchone()
        if resultat is None:
            return None   # courriel inconnu : même réponse qu'un mauvais mot de passe

        id_utilisateur, prenom, nom, code_role, est_actif, hash_bd, nb_echecs, est_verrouille = resultat

        if est_verrouille:
            raise CompteVerrouilleError()

        if hash_bd != mdp_hash:
            nb_echecs += 1
            verrouiller = nb_echecs >= MAX_ECHECS
            curseur.execute("""
                UPDATE UTILISATEUR SET nb_echecs_connexion = %s, est_verrouille = %s
                WHERE id_utilisateur = %s
            """, (nb_echecs, verrouiller, id_utilisateur))
            connexion.commit()
            if verrouiller:
                raise CompteVerrouilleError()
            return None

        # Bon mot de passe : on remet le compteur à zéro
        curseur.execute(
            "UPDATE UTILISATEUR SET nb_echecs_connexion = 0 WHERE id_utilisateur = %s",
            (id_utilisateur,),
        )
        connexion.commit()

        return {
            "id_utilisateur": id_utilisateur,
            "prenom": prenom,
            "nom": nom,
            "role": code_role,
            "est_actif": est_actif,
        }
    finally:
        curseur.close()
        connexion.close()

def verifier_force_mdp(mdp):
    if len(mdp) < 8:
        raise ValueError("Votre mot de passe est trop court.")

    if not re.search("[A-Za-z]", mdp):
        raise ValueError("Votre mot de passe doit contenir au moins une lettre.")
    
    if not re.search("[0-9]", mdp):
        raise ValueError("Votre mot de passe n'a pas de chiffre.")

def reinitialiser_mot_de_passe(id_utilisateur, nouveau_mdp):
    verifier_force_mdp(nouveau_mdp)
    mdp_hash = hashlib.sha256(nouveau_mdp.encode()).hexdigest()

    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
            UPDATE UTILISATEUR
            SET mot_de_passe_hash = %s, nb_echecs_connexion = 0, est_verrouille = FALSE
            WHERE id_utilisateur = %s
        """, (mdp_hash, id_utilisateur))
        connexion.commit()
    except Exception:
        connexion.rollback()
        raise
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

def chercher_comptes_verrouilles():
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
            SELECT id_utilisateur, prenom, nom, courriel FROM UTILISATEUR WHERE est_verrouille = TRUE
        """)
        return curseur.fetchall()   # (id_utilisateur, prenom, nom, courriel)
    finally:
        curseur.close()
        connexion.close()

def debloquer_compte(id_utilisateur):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
            UPDATE UTILISATEUR SET est_verrouille = FALSE, nb_echecs_connexion = 0 WHERE id_utilisateur = %s
        """, (id_utilisateur,))
        connexion.commit()
        return True
    except Exception as e:
        connexion.rollback()
        print(f"Erreur lors du déblocage du compte : {e}")
        return False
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

def verifier_affectations_sous_tache(curseur, id_tache_parente, ids_employes):
    if id_tache_parente is None:
        return 

    curseur.execute("""
        SELECT id_utilisateur
        FROM AFFECTATION
        WHERE id_tache = %s
    """, (id_tache_parente,))

    ids_autorises = {ligne[0] for ligne in curseur.fetchall()}

    if not set(ids_employes).issubset(ids_autorises):
        raise ValueError(
            "Les employés choisis doivent être affectés à la tâche parente."
        )
    
def creer_tache_assignee(id_createur, est_admin, id_projet, titre, description, heures_prevues, date_debut, date_fin, ids_employes, id_tache_parente=None):
    titre = titre.strip()
    if not ids_employes:
        raise ValueError("Veuillez choisir au moins un employé.")
    if not titre or len(titre) > 150:
        raise ValueError("Le nom de la tâche doit contenir entre 1 et 150 caractères.")
    if heures_prevues is None or heures_prevues <= 0:
        raise ValueError("Les heures prévues doivent être supérieures à 0.")

    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        # Un gestionnaire ne peut créer des tâches que dans SES projets (l'admin, partout)
        if not est_admin:
            curseur.execute("""
                SELECT 1 FROM PROJET_GESTIONNAIRE
                WHERE id_projet = %s AND id_utilisateur = %s
            """, (id_projet, id_createur))
            if curseur.fetchone() is None:
                raise ValueError("Seul un gestionnaire de ce projet peut y créer des tâches.")

        # Vérifier si une tâche porte déjà ce nom dans le projet (au même niveau hiérarchique)
        if id_tache_parente is None:
            curseur.execute("""
                SELECT 1 FROM TACHE
                WHERE id_projet = %s
                  AND id_tache_parente IS NULL
                  AND LOWER(TRIM(titre)) = LOWER(%s)
                LIMIT 1
            """, (id_projet, titre))
        else:
            curseur.execute("""
                SELECT 1 FROM TACHE
                WHERE id_projet = %s
                  AND id_tache_parente = %s
                  AND LOWER(TRIM(titre)) = LOWER(%s)
                LIMIT 1
            """, (id_projet, id_tache_parente, titre))

        if curseur.fetchone() is not None:
            raise ValueError(f"Une tâche nommée « {titre} » existe déjà.")
        
        verifier_affectations_sous_tache(curseur, id_tache_parente, ids_employes)

        curseur.execute("""
            INSERT INTO TACHE (id_projet, id_tache_parente, titre, description, heures_prevues, date_debut, date_fin)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (id_projet, id_tache_parente, titre, description, heures_prevues, date_debut, date_fin))
        id_tache = curseur.lastrowid

        curseur.executemany("""
            INSERT INTO AFFECTATION (id_utilisateur, id_tache) VALUES (%s, %s)
        """, [(id_employe, id_tache) for id_employe in ids_employes])

        connexion.commit()
        return id_tache
    except Exception:
        connexion.rollback()
        raise
    finally:
        curseur.close()
        connexion.close()


def chercher_taches_employe(id_employe, id_projet, id_tache_parente=None):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()

    try:
        # L'employé voit ses tâches ET les tâches parentes qui y mènent :
        # sinon une sous-tâche assignée sous une tâche non assignée serait introuvable.
        requete = """
            WITH RECURSIVE visibles AS (
                -- 1) les taches assignees a cet employe dans ce projet
                SELECT t.id_tache, t.id_tache_parente
                FROM TACHE t
                JOIN AFFECTATION a ON a.id_tache = t.id_tache
                WHERE a.id_utilisateur = %s AND t.id_projet = %s
                UNION
                -- 2) puis, a chaque tour, la tache parente des taches deja trouvees
                SELECT p.id_tache, p.id_tache_parente
                FROM TACHE p
                JOIN visibles v ON v.id_tache_parente = p.id_tache
            )
            SELECT t.id_tache, t.titre, t.statut_tache,
                EXISTS (
                    SELECT 1 FROM visibles s WHERE s.id_tache_parente = t.id_tache
                ) AS a_sous_tache,
                t.heures_prevues, t.heures_totales, t.date_debut, t.date_fin
            FROM TACHE t
            WHERE t.id_tache IN (SELECT id_tache FROM visibles)
        """
        params = [id_employe, id_projet]
        if id_tache_parente is None:
            requete += " AND t.id_tache_parente is NULL"
        else:
            requete += " AND t.id_tache_parente = %s"
            params.append(id_tache_parente)
        requete += " ORDER BY t.id_tache DESC"
        curseur.execute(requete, params)
        return curseur.fetchall()

    finally:
        curseur.close()
        connexion.close()

def chercher_taches_saisissables(id_employe, id_projet):
    """Tâches assignées à l'employé dans un projet, à tous les niveaux, sauf les tâches terminées.
    Pour la feuille de temps : (id_tache, titre, date_debut, date_fin) ; une sous-tâche est préfixée par sa tâche parente."""
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
            SELECT t.id_tache,
                   IF(parent.titre IS NULL, t.titre, CONCAT(parent.titre, ' > ', t.titre)),
                   t.date_debut, t.date_fin
            FROM AFFECTATION a
            JOIN TACHE t ON t.id_tache = a.id_tache
            LEFT JOIN TACHE parent ON parent.id_tache = t.id_tache_parente
            WHERE a.id_utilisateur = %s AND t.id_projet = %s AND t.statut_tache <> 'TERMINEE'
            ORDER BY t.id_tache
        """, (id_employe, id_projet))
        return curseur.fetchall()   # (id_tache, titre, date_debut, date_fin)
    finally:
        curseur.close()
        connexion.close()

def chercher_projet(id_projet):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
            SELECT nom, description_projet, budget_heures, date_debut, date_fin, code, statut_projet, wip_max_active, wip_max_revision
            FROM PROJET WHERE id_projet = %s
        """, (id_projet,))
        projet = curseur.fetchone()
        if projet is None:
            return None

        curseur.execute("""
            SELECT u.id_utilisateur, u.prenom, u.nom
            FROM PROJET_GESTIONNAIRE pg
            JOIN UTILISATEUR u ON u.id_utilisateur = pg.id_utilisateur
            WHERE pg.id_projet = %s
        """, (id_projet,))
        lignes = curseur.fetchall()
        gestionnaires = [f"{prenom} {nom}" for _, prenom, nom in lignes]
        ids_gestionnaires = [id_u for id_u, _, _ in lignes]

        return {
            "nom": projet[0],
            "description": projet[1],
            "budget_heures": projet[2],
            "date_debut": projet[3],
            "date_fin": projet[4],
            "code": projet[5],
            "statut": projet[6],
            "wip_max_active" :projet[7],
            "wip_max_revision": projet[8],
            "gestionnaires": gestionnaires,
            "ids_gestionnaires": ids_gestionnaires,
        }
    finally:
        curseur.close()
        connexion.close()

def modifier_wip_projet(id_projet, wip_max_active, wip_max_revision, id_utilisateur, est_admin):
    if wip_max_active < 1 or wip_max_revision < 1:
        raise ValueError("La limite WIP doit être d'au moins 1.")
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        verifier_droit_projet(curseur, id_utilisateur, est_admin, id_projet)
        curseur.execute("""
            UPDATE PROJET
            SET wip_max_active = %s, wip_max_revision = %s
            WHERE id_projet = %s
        """, (wip_max_active, wip_max_revision, id_projet))
        connexion.commit()
    except Exception:
        connexion.rollback()
        raise
    finally:
        curseur.close()
        connexion.close()

def chercher_employes_actifs():
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
            SELECT u.id_utilisateur, u.prenom, u.nom
            FROM UTILISATEUR u
            JOIN ROLE r ON r.id_role = u.id_role
            WHERE u.est_actif = TRUE AND r.code_role = 'EMPLOYE'
            ORDER BY u.nom, u.prenom
        """)
        return curseur.fetchall()   # (id_utilisateur, prenom, nom)
    finally:
        curseur.close()
        connexion.close()

def chercher_taches_projet(id_projet, id_tache_parente=None):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        if id_tache_parente is None:
            curseur.execute("""
                SELECT id_tache, titre, statut_tache,
                    EXISTS (
                        SELECT 1 FROM TACHE s WHERE s.id_tache_parente = TACHE.id_tache
                    ) AS a_sous_tache,
                    heures_prevues, heures_totales, date_debut, date_fin
                FROM TACHE
                WHERE id_projet = %s AND id_tache_parente IS NULL
                ORDER BY id_tache
            """, (id_projet,))
        else:
            curseur.execute("""
                SELECT id_tache, titre, statut_tache,
                    EXISTS (
                        SELECT 1 FROM TACHE s WHERE s.id_tache_parente = TACHE.id_tache
                    ) AS a_sous_tache,
                    heures_prevues, heures_totales, date_debut, date_fin
                FROM TACHE
                WHERE id_projet = %s AND id_tache_parente = %s
                ORDER BY id_tache
            """, (id_projet, id_tache_parente))
        return curseur.fetchall()   # (id_tache, titre, statut_tache)
    finally:
        curseur.close()
        connexion.close()

def modifier_statut_tache(id_tache, statut, id_utilisateur, est_admin):
    if statut not in ("EN_ATTENTE", "ACTIVE", "REVISION", "TERMINEE"):
        raise ValueError(f"Statut invalide : {statut}")
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        verifier_droit_tache(curseur, id_utilisateur, est_admin, id_tache)
        curseur.execute(
            "UPDATE TACHE SET statut_tache = %s WHERE id_tache = %s",
            (statut, id_tache),
        )

        if statut == "TERMINEE":
            a_explorer = [id_tache]
            while a_explorer:
                courant = a_explorer.pop(0)
                curseur.execute(
                    "SELECT id_tache FROM TACHE WHERE id_tache_parente = %s",
                    (courant,),
                )
                enfants = [ligne[0] for ligne in curseur.fetchall()]
                for id_enfant in enfants:
                    curseur.execute(
                        "UPDATE TACHE SET statut_tache = 'TERMINEE' WHERE id_tache = %s",
                        (id_enfant,),
                    )
                    a_explorer.append(id_enfant)

        connexion.commit()
    except Exception:
        connexion.rollback()
        raise
    finally:
        curseur.close()
        connexion.close()

def chercher_details_tache(id_tache):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
            SELECT t.titre, t.description, t.heures_prevues, t.heures_totales,
                   t.date_debut, t.date_fin, t.statut_tache, t.commentaires,
                   GROUP_CONCAT(CONCAT(u.prenom, ' ', u.nom) SEPARATOR ', ')
            FROM TACHE t
            LEFT JOIN AFFECTATION a ON a.id_tache = t.id_tache
            LEFT JOIN UTILISATEUR u ON u.id_utilisateur = a.id_utilisateur
            WHERE t.id_tache = %s
            GROUP BY t.id_tache
        """, (id_tache,))
        ligne = curseur.fetchone()
        if ligne is None:
            return None
        titre, description, prevues, reelles, date_debut, date_fin, statut, commentaires, employes = ligne
        
        curseur.execute("""
            SELECT id_utilisateur
            FROM AFFECTATION
            WHERE id_tache = %s
            ORDER BY id_utilisateur
        """, (id_tache,))
        ids_employes = [r[0] for r in curseur.fetchall()]
        
        if commentaires:
            a_commentaire = True
        else:
            a_commentaire = False
        return {
            "titre": titre,
            "description": description,
            "heures_prevues": prevues,
            "heures_reelles": reelles,
            "date_debut": date_debut,
            "date_fin": date_fin,
            "statut": statut,
            "a_commentaire": a_commentaire,
            "employes": employes,
            "ids_employes": ids_employes,
        }
    finally:
        curseur.close()
        connexion.close()


def ajouter_heures_tache(id_tache, heures):
    """Ajoute des heures travaillées au total réel de la tâche (Simon, #17)."""
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute(
            "UPDATE TACHE SET heures_totales = heures_totales + %s WHERE id_tache = %s",
            (heures, id_tache),
        )
        connexion.commit()
    except Exception:
        connexion.rollback()
        raise
    finally:
        curseur.close()
        connexion.close()

def chercher_arborescence_taches(id_projet, id_employe=None):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        if id_employe is not None:
            curseur.execute("""
            WITH RECURSIVE visibles AS (
                -- 1) les taches assignees a cet employe dans ce projet
                SELECT t.id_tache, t.id_tache_parente
                FROM TACHE t
                JOIN AFFECTATION a ON a.id_tache = t.id_tache
                WHERE a.id_utilisateur = %s AND t.id_projet = %s
                UNION
                -- 2) puis, a chaque tour, la tache parente des taches deja trouvees
                SELECT p.id_tache, p.id_tache_parente
                FROM TACHE p
                JOIN visibles v ON v.id_tache_parente = p.id_tache
            )
                SELECT t.id_tache, t.id_tache_parente, t.titre, t.statut_tache, t.heures_prevues, t.heures_totales, t.date_debut, t.date_fin
                FROM TACHE t
                WHERE t.id_tache IN (SELECT id_tache FROM visibles)
                ORDER BY t.id_tache
            """, (id_employe, id_projet))
        else:
            curseur.execute("""
                SELECT id_tache, id_tache_parente, titre, statut_tache, heures_prevues, heures_totales, date_debut, date_fin
                FROM TACHE
                WHERE id_projet = %s
                ORDER BY id_tache
            """, (id_projet,))
        return curseur.fetchall()
    finally:
        curseur.close()
        connexion.close()

def formater_hhmm(valeur):
    """MySQL renvoie les colonnes TIME en timedelta : on les affiche en HH:MM."""
    if isinstance(valeur, timedelta):
        minutes = int(valeur.total_seconds()) // 60
        return f"{minutes // 60:02d}:{minutes % 60:02d}"
    return valeur.strftime("%H:%M")

def verifier_chevauchement(curseur, id_utilisateur, jour, heure_debut, heure_fin, id_saisie_exclue=None):
    """Lève une ValueError si la plage recouvre une autre saisie du même employé, le même jour.
    Deux plages qui se touchent (9 h - 11 h, puis 11 h - 12 h) sont acceptées."""
    requete = """
        SELECT heure_debut, heure_fin FROM SAISIE_TEMPS
        WHERE id_utilisateur = %s AND date_saisie = %s
          AND heure_debut < %s AND heure_fin > %s
    """
    params = [id_utilisateur, jour, heure_fin, heure_debut]
    if id_saisie_exclue is not None:          # en modification, on ne se compare pas à soi-même
        requete += " AND id_saisie <> %s"
        params.append(id_saisie_exclue)
    curseur.execute(requete, params)
    autre = curseur.fetchone()
    if autre is not None:
        raise ValueError(f"Cette plage chevauche une saisie existante ({formater_hhmm(autre[0])} - {formater_hhmm(autre[1])}).")

def ajouter_saisie_temps(id_utilisateur, id_tache, jour, heure_debut, heure_fin, heures, commentaire = None):
    """Enregistre une saisie d'heures. Les heures réelles de la tâche sont ajoutées à l'approbation.
    Retourne True si la saisie est après la date de fin prévue de la tâche (tâche en retard)."""
    if heures <= 0:
        raise ValueError("L'heure de fin doit être après l'heure de début.")

    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        # La tâche doit être assignée à l'utilisateur et ne pas être terminée
        curseur.execute("""
            SELECT t.statut_tache, t.date_debut, t.date_fin, p.statut_projet FROM TACHE t
            JOIN AFFECTATION a ON a.id_tache = t.id_tache
            JOIN PROJET p ON p.id_projet = t.id_projet
            WHERE t.id_tache = %s AND a.id_utilisateur = %s
        """, (id_tache, id_utilisateur))
        ligne = curseur.fetchone()
        if ligne is None:
            raise ValueError("Cette tâche ne vous est pas assignée.")
        statut, date_debut, date_fin, statut_projet = ligne
        if statut == "TERMINEE":
            raise ValueError("Impossible de saisir des heures sur une tâche terminée.")
        if statut_projet == "COMPLETE":
            raise ValueError("Ce projet est complété : il n'accepte plus de saisies d'heures.")

        # Dates : pas dans le futur, pas avant le début de la tâche.
        # Après la date de fin prévue, c'est accepté (la tâche est en retard) : l'interface avertit.
        if jour > date.today():
            raise ValueError("Impossible de saisir des heures à une date future.")
        if date_debut and jour < date_debut:
            raise ValueError(f"Cette tâche ne commence que le {date_debut} : impossible de saisir des heures avant.")
        en_retard = bool(date_fin and jour > date_fin)

        verifier_chevauchement(curseur, id_utilisateur, jour, heure_debut, heure_fin)

        curseur.execute("""
            INSERT INTO SAISIE_TEMPS (id_utilisateur, id_tache, date_saisie, heure_debut, heure_fin, heures, commentaire)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (id_utilisateur, id_tache, jour, heure_debut, heure_fin, heures, commentaire))
        connexion.commit()
        return en_retard
    except Exception:
        connexion.rollback()
        raise
    finally:
        curseur.close()
        connexion.close()


def chercher_saisies_semaine(id_utilisateur, lundi, dimanche, id_gestionnaire=None):
    """Saisies de la semaine : (id_saisie, date_saisie, heure_debut, heure_fin, heures, titre_tache, nom_projet, approuve, commentaire, refuse).
    Avec id_gestionnaire : seulement les saisies sur les projets de ce gestionnaire."""
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        requete = """
            SELECT s.id_saisie, s.date_saisie, s.heure_debut, s.heure_fin, s.heures, t.titre, p.nom, s.approuve, s.commentaire, s.refuse
            FROM SAISIE_TEMPS s
            JOIN TACHE  t ON t.id_tache  = s.id_tache
            JOIN PROJET p ON p.id_projet = t.id_projet
            WHERE s.id_utilisateur = %s AND s.date_saisie BETWEEN %s AND %s
        """
        params = [id_utilisateur, lundi, dimanche]
        if id_gestionnaire is not None:
            requete += " AND p.id_projet IN (SELECT id_projet FROM PROJET_GESTIONNAIRE WHERE id_utilisateur = %s)"
            params.append(id_gestionnaire)
        requete += " ORDER BY s.date_saisie, s.heure_debut"
        curseur.execute(requete, params)
        return curseur.fetchall()
    finally:
        curseur.close()
        connexion.close()

def chercher_commentaires_tache(id_tache):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute(
            "SELECT commentaires FROM TACHE WHERE id_tache = %s",
            (id_tache,),
        )
        ligne = curseur.fetchone()
        return ligne[0] if ligne and ligne[0] else ""
    finally:
        curseur.close()
        connexion.close()

def peut_commenter_tache(id_tache, id_utilisateur, est_admin):
    """Admin, gestionnaire du projet de la tâche ou employé assigné à la tâche (US-14)."""
    if est_admin:
        return True
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
            SELECT 1 FROM TACHE t
            WHERE t.id_tache = %s AND (
                EXISTS (SELECT 1 FROM PROJET_GESTIONNAIRE pg
                        WHERE pg.id_projet = t.id_projet AND pg.id_utilisateur = %s)
                OR EXISTS (SELECT 1 FROM AFFECTATION a
                           WHERE a.id_tache = t.id_tache AND a.id_utilisateur = %s)
            )
        """, (id_tache, id_utilisateur, id_utilisateur))
        return curseur.fetchone() is not None
    finally:
        curseur.close()
        connexion.close()

def enregistrer_commentaires_tache(id_tache, texte, id_utilisateur, est_admin):
    if not peut_commenter_tache(id_tache, id_utilisateur, est_admin):
        raise ValueError("Vous ne pouvez pas commenter cette tâche.")
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute(
            "UPDATE TACHE SET commentaires = %s WHERE id_tache = %s",
            (texte, id_tache),
        )
        connexion.commit()
    except Exception:
        connexion.rollback()
        raise
    finally:
        curseur.close()
        connexion.close()

def modifier_saisie(id_saisie, id_utilisateur, jour, heure_debut, heure_fin, heures, commentaire = None):
        """Modifie une saisie de temps. Refusé si déja approuvé"""
        if heures <=0:
            raise ValueError("L'heure de fin doit être après l'heure de début")

        connexion = ouvrir_connexion()
        curseur = connexion.cursor()

        try:
            curseur.execute("""
            SELECT s.id_utilisateur, s.approuve, t.date_debut, t.statut_tache, p.statut_projet
            FROM SAISIE_TEMPS s
            JOIN TACHE t ON t.id_tache = s.id_tache
            JOIN PROJET p ON p.id_projet = t.id_projet
            WHERE s.id_saisie = %s
            """, (id_saisie,))
            ligne = curseur.fetchone()

            if ligne is None:
                raise ValueError("Saisie introuvable")
            id_proprietaire, approuve, date_debut, statut_tache, statut_projet = ligne
            if id_proprietaire != id_utilisateur:
                raise ValueError("Vous ne pouvez pas modifier les saisies des autres")
            if statut_tache == "TERMINEE":
                raise ValueError("Impossible de modifier une saisie sur une tâche terminée.")
            if statut_projet == "COMPLETE":
                raise ValueError("Ce projet est complété : ses saisies ne peuvent plus être modifiées.")
            if date.today() < jour:
                raise ValueError("Vous ne pouvez pas saisir des heures à une date future")
            if approuve:
                raise ValueError("La saisie que vous essayez de modifier à déja été approuvé")
            if date_debut and jour < date_debut:
                raise ValueError(f"Vous devez attendre que la tâche commence avant d'y ajouter des heures ({date_debut})")

            verifier_chevauchement(curseur, id_utilisateur, jour, heure_debut, heure_fin, id_saisie_exclue=id_saisie)

            curseur.execute("""
            UPDATE SAISIE_TEMPS
            SET date_saisie = %s, heure_debut = %s, heure_fin = %s, heures = %s, commentaire = %s
            WHERE id_saisie = %s AND approuve = FALSE
            """, (jour,heure_debut,heure_fin,heures,commentaire,id_saisie))
            connexion.commit()
        except Exception:
            connexion.rollback()
            raise
        finally:
            curseur.close()
            connexion.close()

def supprimer_saisie(id_saisie, id_utilisateur):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("SELECT id_utilisateur, approuve FROM SAISIE_TEMPS WHERE id_saisie = %s", (id_saisie,))
        ligne = curseur.fetchone()
        if ligne is None:
            raise ValueError("Saisie introuvable")
        id_proprietaire, approuve = ligne
        if id_proprietaire != id_utilisateur:
            raise ValueError("Vous ne pouvez pas supprimer les saisies des autres utilisateurs")
        if approuve:
            raise ValueError("Vous ne pouvez pas supprimer une saisie qui à déja été approuvé")

        curseur.execute("DELETE FROM SAISIE_TEMPS WHERE id_saisie = %s AND approuve = FALSE", (id_saisie,))
        connexion.commit()
    except Exception:
        connexion.rollback()
        raise
    finally:
        curseur.close()
        connexion.close()

def supprimer_tache_et_sous_tache(id_tache, id_utilisateur, est_admin):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        verifier_droit_tache(curseur, id_utilisateur, est_admin, id_tache)
        ids_a_supprimer = []
        a_explorer = [id_tache]

        while a_explorer:
            courant = a_explorer.pop(0)
            ids_a_supprimer.append(courant)
            curseur.execute(
                "SELECT id_tache FROM TACHE WHERE id_tache_parente = %s",
                (courant,),
            )
            enfants = [ligne[0] for ligne in curseur.fetchall()]
            a_explorer.extend(enfants)

        # Supprimer des sous-tâches les plus profondes vers la tâche principale
        for id_courant in reversed(ids_a_supprimer):
            curseur.execute(
                "DELETE FROM TACHE WHERE id_tache = %s",
                (id_courant,),
            )

        connexion.commit()
    except Exception:
        connexion.rollback()
        raise
    finally:
        curseur.close()
        connexion.close()

def tache_a_sous_taches(id_tache):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute(
            "SELECT 1 FROM TACHE WHERE id_tache_parente = %s LIMIT 1",
            (id_tache,),
        )
        return curseur.fetchone() is not None
    finally:
        curseur.close()
        connexion.close()

def modifier_tache_assignee(id_createur, est_admin, id_tache, titre, description, heures_prevues, date_debut, date_fin, ids_employes):
    titre = titre.strip()
    if not ids_employes:
        raise ValueError("Veuillez choisir au moins un employé.")
    if not titre or len(titre) > 150:
        raise ValueError("Le nom de la tâche doit contenir entre 1 et 150 caractères.")

    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute(
            "SELECT id_projet, statut_tache, id_tache_parente FROM TACHE WHERE id_tache = %s",
            (id_tache,),
        )
        ligne = curseur.fetchone()
        if ligne is None:
            raise ValueError("Tâche introuvable.")
        id_projet, statut_tache, id_tache_parente = ligne

        if statut_tache == "TERMINEE":
            raise ValueError("Impossible de modifier une tâche terminée.")

        if not est_admin:
            curseur.execute("""
                SELECT 1 FROM PROJET_GESTIONNAIRE
                WHERE id_projet = %s AND id_utilisateur = %s
            """, (id_projet, id_createur))
            if curseur.fetchone() is None:
                raise ValueError("Seul un gestionnaire de ce projet peut y modifier des tâches.")
            
        verifier_affectations_sous_tache(curseur, id_tache_parente, ids_employes)
        
        curseur.execute("""
            UPDATE TACHE
            SET titre = %s,
                description = %s,
                heures_prevues = %s,
                date_debut = %s,
                date_fin = %s
            WHERE id_tache = %s
        """, (titre, description, heures_prevues, date_debut, date_fin, id_tache))

        curseur.execute("DELETE FROM AFFECTATION WHERE id_tache = %s", (id_tache,))
        curseur.executemany(
            "INSERT INTO AFFECTATION (id_utilisateur, id_tache) VALUES (%s, %s)",
            [(id_employe, id_tache) for id_employe in ids_employes],
        )
        sous_taches_modifiees = []
        a_modifie_debut = False
        a_modifie_fin = False

        def propager_dates(id_parent, borne_debut, borne_fin):
            nonlocal a_modifie_debut, a_modifie_fin
            curseur.execute(
                "SELECT id_tache, titre, date_debut, date_fin FROM TACHE WHERE id_tache_parente = %s ORDER BY id_tache",
                (id_parent,),
            )
            for id_enf, titre_enf, enf_debut, enf_fin in curseur.fetchall():
                maj_debut = enf_debut
                maj_fin = enf_fin
                enfant_touche = False

                if borne_debut and maj_debut and maj_debut < borne_debut:
                    maj_debut = borne_debut
                    a_modifie_debut = True
                    enfant_touche = True

                if borne_fin and maj_fin and maj_fin > borne_fin:
                    maj_fin = borne_fin
                    a_modifie_fin = True
                    enfant_touche = True

                if maj_debut and maj_fin and maj_fin < maj_debut:
                    maj_fin = maj_debut

                if enfant_touche:
                    curseur.execute(
                        "UPDATE TACHE SET date_debut = %s, date_fin = %s WHERE id_tache = %s",
                        (maj_debut, maj_fin, id_enf),
                    )
                    if titre_enf not in sous_taches_modifiees:
                        sous_taches_modifiees.append(titre_enf)

                propager_dates(id_enf, maj_debut, maj_fin)

        propager_dates(id_tache, date_debut, date_fin)

        connexion.commit()
        return {
            "sous_taches": sous_taches_modifiees,
            "debut": a_modifie_debut,
            "fin": a_modifie_fin,
        }
    except Exception:
        connexion.rollback()
        raise
    finally:
        curseur.close()
        connexion.close()


def approuver_saisie(id_saisie, id_approbateur, est_admin):
    """Approuve une saisie et ajoute ses heures aux heures réelles de la tâche (Simon, #39)."""
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        # Seul le gestionnaire du projet de la tâche (ou l'admin) peut approuver
        curseur.execute("SELECT id_tache FROM SAISIE_TEMPS WHERE id_saisie = %s", (id_saisie,))
        ligne = curseur.fetchone()
        if ligne is None:
            raise ValueError("Saisie introuvable.")
        verifier_droit_tache(curseur, id_approbateur, est_admin, ligne[0])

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


def refuser_saisie(id_saisie, id_approbateur, est_admin):
    """Refuse une saisie en attente: les saisies en attentes ne sont plus affichés dans l'approbation des heures"""
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        # Seul le gestionnaire du projet de la tâche (ou l'admin) peut refuser
        curseur.execute("SELECT id_tache FROM SAISIE_TEMPS WHERE id_saisie = %s", (id_saisie,))
        ligne = curseur.fetchone()
        if ligne is None:
            raise ValueError("Saisie introuvable.")
        verifier_droit_tache(curseur, id_approbateur, est_admin, ligne[0])

        curseur.execute("UPDATE SAISIE_TEMPS SET refuse = TRUE WHERE id_saisie = %s AND approuve = FALSE AND refuse = FALSE", (id_saisie,))
        modifie = curseur.rowcount == 1
        connexion.commit()
        return modifie
    except Exception:
        connexion.rollback()
        raise
    finally:
        curseur.close()
        connexion.close()


def chercher_saisies_en_attente(id_utilisateur, id_gestionnaire = None):
    """Liste des saisies en attente d'approbation:
    (id_saisie, date_saisie, heure_debut, heure_fin, heures, titre_tache, nom_projet, approuve, commentaire)
    Avec id_gestionnaire : peut seulement approuver les projet de ce gestionnaire."""
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        requete = """
        SELECT s.id_saisie, s.date_saisie, s.heure_debut, s.heure_fin, s.heures, t.titre, p.nom, s.approuve, s.commentaire
        FROM SAISIE_TEMPS s
        JOIN TACHE  t ON t.id_tache  = s.id_tache
        JOIN PROJET p ON p.id_projet = t.id_projet
        WHERE s.id_utilisateur = %s AND s.approuve = FALSE AND s.refuse = FALSE
        """
        identifiant = [id_utilisateur]
        if id_gestionnaire is not None:
            requete += " AND p.id_projet IN (SELECT id_projet FROM PROJET_GESTIONNAIRE WHERE id_utilisateur = %s)"
            identifiant.append(id_gestionnaire)
        requete += " ORDER BY s.date_saisie, s.heure_debut"
        curseur.execute(requete, identifiant)
        return curseur.fetchall()
    finally:
        curseur.close()
        connexion.close()


def chercher_statuts_approbation(id_gestionnaire=None):
    """{id_utilisateur: (nombre de saisies, nombre en attente d'approbation)} (Simon, #39).
    Avec id_gestionnaire : seulement les saisies sur les projets de ce gestionnaire."""
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        requete = """
        SELECT s.id_utilisateur, COUNT(*), SUM(s.approuve = FALSE AND s.refuse = FALSE)
        FROM SAISIE_TEMPS s
        JOIN TACHE t ON t.id_tache = s.id_tache
        """
        params = []
        if id_gestionnaire is not None:
            requete += " WHERE t.id_projet IN (SELECT id_projet FROM PROJET_GESTIONNAIRE WHERE id_utilisateur = %s)"
            params.append(id_gestionnaire)
        requete += " GROUP BY s.id_utilisateur"
        curseur.execute(requete, params)
        return {id_u: (int(total), int(attente)) for id_u, total, attente in curseur.fetchall()}
    finally:
        curseur.close()
        connexion.close()

def supprimer_compte(id_utilisateur):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()

    try:
        curseur.execute(
            "DELETE FROM UTILISATEUR WHERE id_utilisateur = %s",
            (id_utilisateur,)
        )
        connexion.commit()
    except Exception:
        connexion.rollback()
        raise
    finally:
        curseur.close()
        connexion.close()

def chercher_employes_gestionnaire(id_gestionnaire):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()

    try:
        curseur.execute("""
            SELECT DISTINCT
                u.id_utilisateur, u.prenom, u.nom,
                r.description AS role, u.est_verrouille
            FROM UTILISATEUR u
            JOIN ROLE r ON r.id_role = u.id_role
            JOIN AFFECTATION a ON a.id_utilisateur = u.id_utilisateur
            JOIN TACHE t ON t.id_tache = a.id_tache
            JOIN PROJET_GESTIONNAIRE pg ON pg.id_projet = t.id_projet
            WHERE pg.id_utilisateur = %s
              AND u.est_actif = TRUE
              AND r.code_role = 'EMPLOYE'
            ORDER BY u.nom, u.prenom
        """, (id_gestionnaire,))
        return curseur.fetchall()
    finally:
        curseur.close()
        connexion.close()

def modifier_projet(id_projet, nom, description, date_debut,date_fin, liste_gestionnaires, id_utilisateur, est_admin, code=None, budget_heures=None, statut_projet="EN_ATTENTE"):
    nom = nom.strip()
    code = valider_code_et_budget(code, budget_heures)
    valider_statut_projet(statut_projet)

    if not nom or not description.strip():
        raise ValueError("Le nom et la description sont obligatoires.")
    if date_fin < date_debut:
        raise ValueError("La date de fin doit être après la date de début.")
    if not liste_gestionnaires:
        raise ValueError("Choisissez au moins un gestionnaire.")

    connexion = ouvrir_connexion()
    curseur = connexion.cursor()

    try:
        curseur.execute(
            "SELECT id_projet FROM PROJET WHERE id_projet = %s",
            (id_projet,)
        )
        if curseur.fetchone() is None:
            raise ValueError("Projet introuvable.")
        verifier_droit_projet(curseur, id_utilisateur, est_admin, id_projet)

        curseur.execute("""
            UPDATE PROJET
            SET code = %s, nom = %s, description_projet = %s, statut_projet = %s,
                budget_heures = %s, date_debut = %s, date_fin = %s
            WHERE id_projet = %s
        """, (code, nom, description, statut_projet, budget_heures, date_debut, date_fin, id_projet))

        curseur.execute(
            "DELETE FROM PROJET_GESTIONNAIRE WHERE id_projet = %s",
            (id_projet,)
        )

        ids_gestionnaires = set(g[0] for g in liste_gestionnaires)
        curseur.executemany("""
            INSERT INTO PROJET_GESTIONNAIRE (id_projet, id_utilisateur)
            VALUES (%s, %s)
        """, [(id_projet, id_g) for id_g in ids_gestionnaires])

        connexion.commit()

    except mysql.connector.IntegrityError as erreur:
        connexion.rollback()
        if erreur.errno == 1062:
            raise ProjetExistantError(nom)
        raise
    except Exception:
        connexion.rollback()
        raise
    finally:
        curseur.close()
        connexion.close()

def supprimer_projet(id_projet, id_utilisateur, est_admin):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()

    try:
        verifier_droit_projet(curseur, id_utilisateur, est_admin, id_projet)

        # Protection (énoncé 2.1) : un projet actif ne peut pas être supprimé.
        curseur.execute("SELECT statut_projet FROM PROJET WHERE id_projet = %s", (id_projet,))
        ligne = curseur.fetchone()
        if ligne is not None and ligne[0] == "ACTIF":
            raise ValueError("Ce projet est à l'état « Actif » : il ne peut pas être supprimé.\n"
                             "Passez-le à « Complété » ou « En attente » d'abord.")
        # Il ne doit pas non plus rester de tâche non terminée.
        curseur.execute("""
            SELECT COUNT(*) FROM TACHE
            WHERE id_projet = %s AND statut_tache <> 'TERMINEE'
        """, (id_projet,))
        nb_non_terminees = curseur.fetchone()[0]
        if nb_non_terminees > 0:
            raise ValueError(
                f"Ce projet est actif : {nb_non_terminees} tâche(s) ne sont pas terminées.\n"
                "Terminez ou supprimez ces tâches avant de supprimer le projet.")

        #enelver les liens
        curseur.execute("""
            UPDATE TACHE
            SET id_tache_parente = NULL
            WHERE id_projet = %s
        """, (id_projet,))

        #on supprime les afectations
        curseur.execute(
            "DELETE FROM TACHE WHERE id_projet = %s",
            (id_projet,)
        )

        curseur.execute(
            "DELETE FROM PROJET WHERE id_projet = %s",
            (id_projet,)
        )

        if curseur.rowcount != 1:
            raise ValueError("Projet introuvable.")

        connexion.commit()
    except Exception:
        connexion.rollback()
        raise
    finally:
        curseur.close()
        connexion.close()

def copier_taches(curseur, id_projet_source, id_projet_cible):
    curseur.execute("""
        SELECT id_tache, id_tache_parente, titre, description, heures_prevues 
        FROM TACHE
        where id_projet =%s
        ORDER BY id_tache
        """, (id_projet_source,))
    taches = curseur.fetchall()

    nouveaux_ids = {}    
    for id_tache, id_parent, titre, description, heures_prevues in taches:
        nouveau_parent = nouveaux_ids[id_parent] if id_parent is not None else None
        curseur.execute("""
            INSERT INTO TACHE (id_projet, id_tache_parente, titre, description, heures_prevues)
            VALUES (%s, %s, %s, %s, %s)
        """, (id_projet_cible, nouveau_parent, titre, description, heures_prevues))
        nouveaux_ids[id_tache] = curseur.lastrowid

def creer_modele_depuis_projet(id_projet, nom_modele):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("""
            SELECT description_projet, budget_heures
            FROM PROJET
            WHERE id_projet = %s
        """, (id_projet,))
        projet = curseur.fetchone()
        if projet is None:
            raise ValueError("Projet introuvable.")
        description, budget = projet

        curseur.execute("""
            INSERT INTO PROJET (nom, description_projet, est_template, budget_heures)
            VALUES (%s, %s, TRUE, %s)
        """, (nom_modele, description, budget))

        id_modele = curseur.lastrowid

        copier_taches(curseur,id_projet , id_modele)

        connexion.commit()
        return id_modele

    except mysql.connector.IntegrityError as e:
        connexion.rollback()
        if e.errno == 1062:          # nom déjà utilisé
            raise ProjetExistantError(nom_modele)
        raise
    except Exception:
        connexion.rollback()
        raise
    finally:
        curseur.close()
        connexion.close()

def supprimer_modele(id_modele):
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        curseur.execute("SELECT est_template FROM PROJET WHERE id_projet = %s", (id_modele,))
        ligne = curseur.fetchone()
        if ligne is None:
            raise ValueError("Modèle introuvable.")
        if not ligne[0]:
            raise ValueError("Ce projet n'est pas un modèle : il ne peut pas être supprimé ici.")

        curseur.execute("UPDATE TACHE SET id_tache_parente = NULL WHERE id_projet = %s", (id_modele,))
        curseur.execute("DELETE FROM TACHE WHERE id_projet = %s", (id_modele,))

        curseur.execute("DELETE FROM PROJET WHERE id_projet = %s", (id_modele,))

        connexion.commit()
    except Exception:
        connexion.rollback()
        raise
    finally:
        curseur.close()
        connexion.close()

def compter_wip_colonne(id_projet, statut, id_tache_parente=None):
    """Compte toutes les tâches d'un statut donné dans un projet (au même niveau hiérarchique),
    indépendamment de l'assignation à un employé."""
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    try:
        if id_tache_parente is None:
            curseur.execute("""
                SELECT COUNT(*)
                FROM TACHE
                WHERE id_projet = %s
                  AND id_tache_parente IS NULL
                  AND statut_tache = %s
            """, (id_projet, statut))
        else:
            curseur.execute("""
                SELECT COUNT(*)
                FROM TACHE
                WHERE id_projet = %s
                  AND id_tache_parente = %s
                  AND statut_tache = %s
            """, (id_projet, id_tache_parente, statut))
        ligne = curseur.fetchone()
        return ligne[0] if ligne else 0
    finally:
        curseur.close()
        connexion.close()