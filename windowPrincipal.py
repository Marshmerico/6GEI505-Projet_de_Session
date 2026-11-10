from PyQt6.QtWidgets import QLabel, QMessageBox, QPushButton, QVBoxLayout, QHBoxLayout, QStackedWidget, QWidget

from role import Role
from windowAccueil import WindowAccueil
from windowListEmployes import WindowListEmployes
from WindowFeuilleDeTemps import WindowFeuilledeTemps

class WindowPrincipal(QWidget):
    def __init__(self, role : Role):
        super().__init__()

        self.setWindowTitle("Gestionnaire de Projet")
        self.setFixedSize(900,600)
                
        self.btn_accueil = QPushButton("Accueil")
        self.btn_employe = QPushButton("Employé")
        self.btn_feuille_de_temps = QPushButton("Feuille de temps")
        self.btn_deconnexion = QPushButton("Deconnexion")
        self.btn_deconnexion.clicked.connect(self.deconnexion)

        if role == Role.Employé:
            self.btn_employe.setVisible(False)
        else:
            self.btn_feuille_de_temps.setVisible(False)

        self.label_nom = QLabel("<Nom utilisateur>")
        self.label_role = QLabel(f"({role.name})")

        self.layout_entete = QHBoxLayout()
        self.layout_entete.addWidget(self.btn_accueil)
        self.layout_entete.addWidget(self.btn_employe)
        self.layout_entete.addWidget(self.btn_feuille_de_temps)
        self.layout_entete.addWidget(self.btn_deconnexion)
        self.layout_entete.addStretch()
        self.layout_entete.addWidget(self.label_nom)
        self.layout_entete.addWidget(self.label_role)

        self.pages = QStackedWidget()
        self.page_accueil = WindowAccueil(role)
        self.page_list_employe = WindowListEmployes()
        self.page_feuille_de_temps = WindowFeuilledeTemps(vueRole=(role != Role.Employé))

        self.pages.addWidget(self.page_accueil)
        self.pages.addWidget(self.page_list_employe)
        self.pages.addWidget(self.page_feuille_de_temps)

        layout_principal = QVBoxLayout(self)
        layout_principal.addLayout(self.layout_entete)
        layout_principal.addWidget(self.pages)

        self.btn_accueil.clicked.connect(lambda : self.pages.setCurrentIndex(0))
        self.btn_employe.clicked.connect(lambda : self.pages.setCurrentIndex(1))
        self.btn_feuille_de_temps.clicked.connect(lambda : self.pages.setCurrentIndex(2))
        self.page_list_employe.employeSelectionne.connect(self.ouvrir_feuille_temps_employe)
        self.page_accueil.projetSelectionne.connect(self.ouvrir_projet)

        self.setLayout(layout_principal)

    def ouvrir_feuille_temps_employe(self, employe):
        self.page_feuille_de_temps.afficher_employe(employe)
        self.pages.setCurrentWidget(self.page_feuille_de_temps)

    ################################################################################
    def ouvrir_projet(self, projet):
        QMessageBox.information(
            self,                  
            "Ce qu'il va arriver",  
            f"Ouverture de la page du projet {projet}"  
    )
    ################################################################################

    def deconnexion(self):
        from windowConnexion import WindowConnexion
        self.fenetre_connexion = WindowConnexion()
        self.fenetre_connexion.show()
        self.close()
