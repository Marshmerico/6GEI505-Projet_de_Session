from PyQt6.QtWidgets import QLabel, QListWidget, QMessageBox, QPushButton, QVBoxLayout, QHBoxLayout, QWidget, QLineEdit
from PyQt6.QtCore import Qt, pyqtSignal

from role import Role

class WindowAccueil(QWidget):

    projetSelectionne = pyqtSignal(str)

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
        self.liste_projets.itemDoubleClicked.connect(self.transmettre_projet_selectionne)

        #Projet pour test d'affichage
        self.liste_initial_projet = ["Projet 1", "Projet 2", "Projet 3", "test 1", "test 2"]
        self.liste_projets.addItems(self.liste_initial_projet)

        self.btn_new_projet = QPushButton("Nouveau projet")
        self.btn_new_projet.clicked.connect(self.ouvrir_page_new_projet)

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

    def transmettre_projet_selectionne(self, item):
        self.projetSelectionne.emit(item.text()) 

    ################################################################################
    def ouvrir_page_new_projet(self):
        QMessageBox.information(
            self,                  
            "Ce qu'il va arriver",  
            "Ouverture de la page new projet"  
        )
    ################################################################################