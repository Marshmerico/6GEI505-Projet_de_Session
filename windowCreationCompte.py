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
import re
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
import sys
import hashlib

from database import ouvrir_connexion, verifier_force_mdp
import mysql.connector

FORMAT_COURRIEL = r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$"

class WindowCreationCompte(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Créer un compte")
        self.setFixedSize(400, 330)

        disposition = QVBoxLayout(self)

        titre = QLabel("Créer un compte")
        titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        titre.setFixedHeight(50)
        disposition.addWidget(titre)

        formulaire = QFormLayout()
        self.nomEdit = QLineEdit()
        self.prenomEdit = QLineEdit()
        self.courrielEdit = QLineEdit()

        self.motDePasseEdit = QLineEdit()
        self.motDePasseEdit2 = QLineEdit()
        self.motDePasseEdit.setEchoMode(QLineEdit.EchoMode.Password)
        self.motDePasseEdit2.setEchoMode(QLineEdit.EchoMode.Password)
 

        formulaire.addRow("Nom :", self.nomEdit)
        formulaire.addRow("Prénom :", self.prenomEdit)
        formulaire.addRow("Courriel :", self.courrielEdit)
        formulaire.addRow("Mot de passe :", self.motDePasseEdit)
        formulaire.addRow("Confirmation :", self.motDePasseEdit2) 

        disposition.addLayout(formulaire)

        boutonAnnuler = QPushButton("Annuler")
        boutonAnnuler.clicked.connect(self.close)
        self.boutonCreer = QPushButton("Créer le compte")
        self.boutonCreer.clicked.connect(self.creer)


        boutons = QHBoxLayout()
        boutons.addWidget(boutonAnnuler)
        boutons.addWidget(self.boutonCreer)
        disposition.addLayout(boutons)

    def creer(self):
        nom = self.nomEdit.text()
        prenom = self.prenomEdit.text() 
        courriel = self.courrielEdit.text().strip()
        mot_de_passe = self.motDePasseEdit.text()
        conf_mot_de_passe = self.motDePasseEdit2.text()

        if not nom or not prenom or not courriel or not mot_de_passe:
            QMessageBox.warning(self, "Erreur", "Veuillez remplir tous les champs.")
            return

        if not re.fullmatch(FORMAT_COURRIEL,courriel):
            QMessageBox.warning(self, "Erreur", "Le courriel doit avoir le format nom@domaine.com")
            return            

        if mot_de_passe != conf_mot_de_passe:
            QMessageBox.warning(self, "Erreur", "Les mots de passe ne correspondent pas.")
            return

        try:
            verifier_force_mdp(mot_de_passe)
        except ValueError as e:
            QMessageBox.warning(self, "Erreur", str(e))
            return

        mdp_hash = hashlib.sha256(mot_de_passe.encode()).hexdigest()
        
        try:
            connexion = ouvrir_connexion() 
            curseur=connexion.cursor()
            curseur.execute("INSERT INTO UTILISATEUR (nom, prenom, courriel, id_role, mot_de_passe_hash, est_actif) VALUES (%s, %s, %s, %s, %s, %s)", (nom, prenom, courriel, 3, mdp_hash, False))
            connexion.commit()
        except mysql.connector.IntegrityError:
            QMessageBox.warning(self, "Erreur", "Courriel déjà utilisé. Veuillez en choisir un autre.")
            return
        except mysql.connector.Error as erreur:
            print (erreur)
            QMessageBox.critical(self, "Erreur", "Impossible de créer le compte. Vérifiez la base de données et réessayez.")
           
            return
        connexion.close()

        QMessageBox.information(self, "Succès", "Votre compte a été créé. Il sera activé après validation par un administrateur.")
        self.close()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.boutonCreer.click()
        else:
            super().keyPressEvent(event)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = WindowCreationCompte()
    window.show()
    sys.exit(app.exec())