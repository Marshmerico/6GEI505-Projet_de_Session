import mysql.connector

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
