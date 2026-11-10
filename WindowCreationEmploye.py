from PyQt6.QtWidgets import (
    QApplication,
    QLineEdit,
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFormLayout,
    QComboBox,
    QHBoxLayout,
    QMessageBox,
)

from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
import sys
import hashlib
from Database import ouvrir_connexion
import mysql.connector

class WindowCreationEmploye(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Création d'un employé")
        self.setFixedSize(400, 300)

        disposition = QVBoxLayout(self)

        titre = QLabel("Création d'un employé")
        titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        titre.setFixedHeight(50)
        disposition.addWidget(titre)

        formulaire = QFormLayout()
        self.nomEdit = QLineEdit()
        self.prenomEdit = QLineEdit()
        self.courrielEdit = QLineEdit()

        self.role = QComboBox()
        self.role.addItem("Employé", 3)
        self.role.addItem("Gestionnaire", 2)
        self.role.addItem("Administrateur", 1)



        self.motDePasseEdit = QLineEdit()
        self.motDePasseEdit.setEchoMode(QLineEdit.EchoMode.Password)

        formulaire.addRow("Nom:", self.nomEdit)
        formulaire.addRow("Prénom:", self.prenomEdit)
        formulaire.addRow("Courriel:", self.courrielEdit)
        formulaire.addRow("Rôle:", self.role)
        formulaire.addRow("Mot de passe:", self.motDePasseEdit)


        disposition.addLayout(formulaire)

        boutonAnnuler = QPushButton("Annuler")
        boutonAnnuler.clicked.connect(self.close)
        self.boutonCreer = QPushButton("Créer")
        self.boutonCreer.clicked.connect(self.creer)


        boutons = QHBoxLayout()
        boutons.addWidget(boutonAnnuler)
        boutons.addWidget(self.boutonCreer)
        disposition.addLayout(boutons)

    def creer(self):
        nom = self.nomEdit.text()
        prenom = self.prenomEdit.text()
        courriel = self.courrielEdit.text()
        role_id = self.role.currentData()
        mot_de_passe = self.motDePasseEdit.text()

        if not nom or not prenom or not courriel or not mot_de_passe:
            QMessageBox.warning(self, "Erreur", "Veuillez remplir tous les champs.")
            return
        
        mdp_hash = hashlib.sha256(mot_de_passe.encode()).hexdigest()
        
        try:
            connexion = ouvrir_connexion() 
            curseur=connexion.cursor()
            curseur.execute("INSERT INTO UTILISATEUR (nom, prenom, courriel, id_role, mot_de_passe_hash) VALUES (%s, %s, %s, %s, %s)", (nom, prenom, courriel, role_id, mdp_hash))
            connexion.commit()
        except mysql.connector.IntegrityError:
            QMessageBox.warning(self, "Erreur", "Courriel déjà utilisé. Veuillez en choisir un autre.")
            return
        except mysql.connector.Error as erreur:
            print (erreur)
            QMessageBox.critical(self, "Erreur", " Impossible de créer l'employé. Vérifiez la base de données et réessayez.")
           
            return
        connexion.close()

        QMessageBox.information(self, "Succès", "L'employé a été créé avec succès.")
        self.close()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = WindowCreationEmploye()
    window.show()
    sys.exit(app.exec())