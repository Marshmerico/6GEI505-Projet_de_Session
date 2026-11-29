from PyQt6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QWidget, QLineEdit, QGridLayout, QMessageBox
from PyQt6.QtCore import Qt
from database import verifier_connexion, CompteVerrouilleError

from windowCreationCompte import WindowCreationCompte
from windowPrincipal import WindowPrincipal
from role import Role
import mysql.connector

class WindowConnexion(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("LAG Inc. – Gestion de projets")
        self.setFixedSize(400,200)

        label_titre = QLabel("Connexion", self)
        label_titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label_titre.setStyleSheet("font-size: 30px; font-weight: bold; margin-bottom: 20px;")

        self.label_courriel = QLabel("Courriel : ", self)
        self.textbox_courriel = QLineEdit(self)
        self.label_mdp = QLabel("Mot de passe : ", self)
        self.textbox_mdp = QLineEdit(self)
        self.textbox_mdp.setEchoMode(QLineEdit.EchoMode.Password)

        self.btn_creer_compte = QPushButton("Créer un compte", self)
        self.btn_creer_compte.clicked.connect(self.ouvrir_creation_employe)

        self.btn_connexion = QPushButton("Connexion", self)
        self.btn_connexion.clicked.connect(self.connexion)

        self.layout_grid = QGridLayout()
        self.layout_grid.addWidget(self.label_courriel,0,0, alignment=Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight)
        self.layout_grid.addWidget(self.textbox_courriel,  0, 1, alignment=Qt.AlignmentFlag.AlignVCenter)
        self.layout_grid.addWidget(self.label_mdp, 1, 0, alignment=Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight)
        self.layout_grid.addWidget(self.textbox_mdp, 1, 1, alignment=Qt.AlignmentFlag.AlignVCenter)

        layout_principal = QVBoxLayout()
        layout_principal.addWidget(label_titre, 0)
        layout_principal.addLayout(self.layout_grid)
        layout_principal.addWidget(self.btn_connexion, alignment=Qt.AlignmentFlag.AlignCenter)
        layout_principal.addWidget(self.btn_creer_compte, alignment=Qt.AlignmentFlag.AlignCenter)

        self.setLayout(layout_principal)

    def ouvrir_creation_employe(self):
        self.fenetre_creation_employe = WindowCreationCompte()
        self.fenetre_creation_employe.show()

    def connexion(self):
     courriel = self.textbox_courriel.text()   # le texte du champ self.textbox_courriel
     mdp = self.textbox_mdp.text()        # le texte du champ self.textbox_mdp

     if not courriel or not mdp:
         QMessageBox.warning(self, "Erreur", "Veuillez entrer votre courriel et votre mot de passe.")
         return
     try:
         utilisateur = verifier_connexion(courriel, mdp)
     except CompteVerrouilleError:
         QMessageBox.warning(self, "Compte verrouillé",
             "Ce compte est verrouillé après 3 tentatives échouées.\n"
             "Contactez l'administrateur pour le débloquer.")
         return
     except mysql.connector.Error as erreur:
        print (erreur)
        QMessageBox.critical(self, "Erreur", "Impossible de joindre la base de données. Vérifiez que le serveur MySQL est démarré.")
                
        return

     if utilisateur is None:
         QMessageBox.critical(self, "Erreur", "Courriel ou mot de passe incorrect.")
         return

     if not utilisateur["est_actif"]:
         QMessageBox.warning(self, "Erreur", "Votre compte est en attente de validation par un administrateur.")
         return

     ROLES = {"ADMIN": Role.Admin, "GESTIONNAIRE": Role.Gestionnaire, "EMPLOYE": Role.Employé}
     role = ROLES[utilisateur["role"]]
     nom_complet = f'{utilisateur["prenom"]} {utilisateur["nom"]}'

     self.page_principal = WindowPrincipal(role, nom_complet, utilisateur["id_utilisateur"])
     self.page_principal.show()
     self.close()
        
    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.btn_connexion.click()
        else:
            super().keyPressEvent(event)
        


