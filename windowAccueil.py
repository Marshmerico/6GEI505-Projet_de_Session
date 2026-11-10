from PyQt6.QtWidgets import QLabel, QListWidget, QPushButton, QVBoxLayout, QHBoxLayout, QWidget, QLineEdit
from PyQt6.QtCore import Qt, pyqtSignal

from role import Role
from windowCreationProjet import windowCreationProjet

class WindowAccueil(QWidget):
    projet_selectionne = pyqtSignal(str)
    def __init__(self, role : Role):
        super().__init__()

        label_titre = QLabel("Accueil", self)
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

        label_projets = QLabel("Liste des projets")
        label_projets.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.liste_projets = QListWidget()
        self.liste_projets.setFixedWidth(600)
        self.liste_projets.setFixedHeight(350)
        self.liste_projets.itemDoubleClicked.connect(self.open_window_projet)

        #Projet pour test d'affichage
        self.liste_initial_projet = ["Projet 1", "Projet 2", "Projet 3", "test 1", "test 2"]
        self.liste_projets.addItems(self.liste_initial_projet)

        self.btn_new_projet = QPushButton("Nouveau projet")
        self.btn_new_projet.clicked.connect(self.open_creation_projet)

        if role == Role.Employé:
            self.btn_new_projet.setVisible(False)

        layout_principal = QVBoxLayout()
        layout_principal.addWidget(label_titre)
        layout_principal.addLayout(recherche)
        layout_principal.addWidget(label_projets)
        layout_principal.addWidget(self.liste_projets, alignment=Qt.AlignmentFlag.AlignCenter)
        layout_principal.addWidget(self.btn_new_projet, alignment=Qt.AlignmentFlag.AlignCenter)

        self.setLayout(layout_principal)

    def filter_projets(self,text):
        self.liste_projets.clear()

        for projet in self.liste_initial_projet:
            if text.lower() in projet.lower():
                self.liste_projets.addItem(projet)

    def open_window_projet(self, projet):
        self.projet_selectionne.emit(projet.text())

    def open_creation_projet(self):
        self.fenetre_creation_projet = windowCreationProjet()
        self.fenetre_creation_projet.show()
