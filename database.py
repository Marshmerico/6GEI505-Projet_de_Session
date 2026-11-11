import os
import mysql.connector

def ouvrir_connexion():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST", "localhost"),
        user=os.environ.get("LAG_DB_USER", "root"),
        password=os.environ.get("LAG_DB_PASSWORD"),
        database=os.environ.get("DB_NAME", "uqac_gestion_projets_db")
         )

if __name__ == "__main__":
    connexion = ouvrir_connexion()
    curseur = connexion.cursor()
    curseur.execute("SELECT * FROM ROLE")  
    print(curseur.fetchall())
    connexion.close()