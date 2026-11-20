from PyQt6.QtWidgets import QLabel, QListWidget, QListWidgetItem, QPushButton, QVBoxLayout, QHBoxLayout, QWidget, QLineEdit
from PyQt6.QtCore import Qt, pyqtSignal

from role import Role
from windowCreationProjet import WindowCreationProjet
from database import chercher_list_projets, chercher_projets_employe

class WindowListProjets(QWidget):
    projet_selectionne = pyqtSignal(int)
    def __init__(self, role : Role, id_utilisateur):
        super().__init__()

        label_titre = QLabel("Projets", self)
        label_titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label_titre.setStyleSheet("font-size: 30px; font-weight: bold; margin-bottom: 20px;")

        self.textbox_recherche = QLineEdit()
        self.textbox_recherche.setPlaceholderText("Rechercher un projet...")
        self.textbox_recherche.setFixedWidth(600)
        self.textbox_recherche.textChanged.connect(self.filter_projets)

        label_recherche = QLabel("Recherche :")

        recherche = QHBoxLayout()
        recherche.addStretch()
        recherche.addWidget(label_recherche)
        recherche.addWidget(self.textbox_recherche)
        recherche.addStretch()

        self.liste_projets = QListWidget()
        self.liste_projets.setFixedWidth(600)
        self.liste_projets.setFixedHeight(500)
        self.liste_projets.itemDoubleClicked.connect(self.open_window_projet)

        self.liste_initial_projet = []
        self.role = role
        self.id_utilisateur = id_utilisateur
        self.charger_projets()

        self.btn_new_projet = QPushButton("Nouveau projet")
        self.btn_new_projet.clicked.connect(self.open_creation_projet)

        if role == Role.Employé:
            self.btn_new_projet.setVisible(False)

        layout_principal = QVBoxLayout()
        layout_principal.addWidget(label_titre)
        layout_principal.addLayout(recherche)
        layout_principal.addWidget(self.liste_projets, alignment=Qt.AlignmentFlag.AlignCenter)
        layout_principal.addWidget(self.btn_new_projet, alignment=Qt.AlignmentFlag.AlignCenter)

        self.setLayout(layout_principal)

    def filter_projets(self,text):
        texte = text.lower()
        filtres = [(id_projet, nom) for id_projet, nom in self.liste_initial_projet
                if texte in nom.lower()]
        self.afficher_projets(filtres)

    def open_window_projet(self, item):
        id_projet = item.data(Qt.ItemDataRole.UserRole)
        self.projet_selectionne.emit(id_projet)

    def open_creation_projet(self):
        self.fenetre_creation_projet = WindowCreationProjet()
        self.fenetre_creation_projet.projet_cree.connect(self.charger_projets)
        self.fenetre_creation_projet.show()

    def charger_projets(self):
        """Va chercher les projets dans la BD et met à jour l'affichage."""
        if self.role == Role.Employé:
            self.liste_initial_projet = chercher_projets_employe(self.id_utilisateur)
        else:
            self.liste_initial_projet = chercher_list_projets()  
        self.filter_projets(self.textbox_recherche.text())

    def afficher_projets(self, projets):
        self.liste_projets.clear()
        for id_projet, nom in projets:
            item = QListWidgetItem(nom)
            item.setData(Qt.ItemDataRole.UserRole, id_projet)   # on garde l'id dans l'item
            self.liste_projets.addItem(item)

    def showEvent(self, event):
        """Déclenché automatiquement chaque fois que la fenêtre redevient visible"""
        super().showEvent(event)
        self.liste_projets.clearSelection()
