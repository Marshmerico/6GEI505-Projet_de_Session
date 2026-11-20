from PyQt6.QtWidgets import QLabel, QPushButton, QVBoxLayout, QHBoxLayout, QStackedWidget, QWidget

from role import Role
from windowListProjets import WindowListProjets
from windowListEmployes import WindowListEmployes
from windowFeuilleDeTemps import WindowFeuilleDeTemps
from windowProjet import WindowProjet
from windowComptesEnAttente import WindowComptesEnAttente

class WindowPrincipal(QWidget):
    def __init__(self, role : Role, nom_utilisateur, id_utilisateur):
        super().__init__()
        self.id_utilisateur = id_utilisateur

        self.setWindowTitle("LAG Inc. – Gestion de projets")
        self.setFixedSize(900,700)
                
        self.btn_accueil = QPushButton("Projets")
        self.btn_employe = QPushButton("Employés")
        self.btn_feuille_de_temps = QPushButton("Ma feuille de temps")
        self.btn_feuille_de_temps.setVisible(role != Role.Admin)
        self.btn_deconnexion = QPushButton("Déconnexion")
        self.btn_deconnexion.clicked.connect(self.deconnexion)
        self.btn_comptes = QPushButton("Approbation et Déblocage")
        self.btn_comptes.setStyleSheet("max-width: 220px;")
        self.btn_comptes.setVisible(role == Role.Admin)

        if role == Role.Employé:
            self.btn_employe.setVisible(False)

        self.label_nom = QLabel(nom_utilisateur)
        self.label_role = QLabel(f"({role.value})")

        self.layout_entete = QHBoxLayout()
        self.layout_entete.addWidget(self.btn_accueil)
        self.layout_entete.addWidget(self.btn_employe)
        self.layout_entete.addWidget(self.btn_comptes)
        self.layout_entete.addWidget(self.btn_feuille_de_temps)
        self.layout_entete.addWidget(self.btn_deconnexion)
        self.layout_entete.addStretch()
        self.layout_entete.addWidget(self.label_nom)
        self.layout_entete.addWidget(self.label_role)
     

        self.pages = QStackedWidget()
        self.page_accueil = WindowListProjets(role, id_utilisateur)
        self.page_list_employe = WindowListEmployes(role, id_utilisateur)
        self.page_feuille_de_temps = WindowFeuilleDeTemps(id_utilisateur=id_utilisateur)
        self.page_employe = WindowFeuilleDeTemps(vueRole=True, role=role, id_approbateur=id_utilisateur)
        self.page_projet = WindowProjet(role, id_utilisateur)
        self.page_comptes = WindowComptesEnAttente()
   

        self.pages.addWidget(self.page_accueil)
        self.pages.addWidget(self.page_list_employe)
        self.pages.addWidget(self.page_feuille_de_temps)
        self.pages.addWidget(self.page_projet)
        self.pages.addWidget(self.page_employe)
        self.pages.addWidget(self.page_comptes)

        layout_principal = QVBoxLayout(self)
        layout_principal.addLayout(self.layout_entete)
        layout_principal.addWidget(self.pages)

        self.btn_accueil.clicked.connect(lambda : self.pages.setCurrentIndex(0))
        self.btn_employe.clicked.connect(lambda : self.pages.setCurrentIndex(1))
        self.btn_feuille_de_temps.clicked.connect(lambda : self.pages.setCurrentIndex(2))
        self.page_list_employe.employeSelectionne.connect(self.ouvrir_feuille_temps_employe)
        self.page_accueil.projet_selectionne.connect(self.ouvrir_projet)
        self.btn_comptes.clicked.connect(lambda : self.pages.setCurrentWidget(self.page_comptes))

        self.setLayout(layout_principal)

    def ouvrir_feuille_temps_employe(self, employe, id_employe):
        self.page_employe.afficher_employe(employe, id_employe)
        self.pages.setCurrentWidget(self.page_employe)

    def ouvrir_projet(self, id_projet):
        self.page_projet.afficher_projet(id_projet)
        self.pages.setCurrentIndex(3)

    def deconnexion(self):
        from windowConnexion import WindowConnexion
        self.fenetre_connexion = WindowConnexion()
        self.fenetre_connexion.show()
        self.close()
    