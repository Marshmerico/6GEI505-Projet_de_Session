from PyQt6.QtWidgets import QLabel, QListWidget, QPushButton, QVBoxLayout, QWidget, QLineEdit
from PyQt6.QtCore import Qt

class WindowAccueil(QWidget):
    def __init__(self):
        super().__init__()

        label_titre = QLabel("Accueil", self)
        label_titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label_titre.setStyleSheet("font-size: 30px; font-weight: bold; margin-bottom: 20px;")

        self.textbox_recherche = QLineEdit()
        self.textbox_recherche.setPlaceholderText("Rechercher un projet...")
        self.textbox_recherche.setFixedWidth(600)
        self.textbox_recherche.textChanged.connect(self.filter_projets)

        self.liste_projets = QListWidget()
        self.liste_projets.setFixedWidth(600)
        self.liste_projets.setFixedHeight(400)
        self.liste_projets.itemClicked.connect(self.open_window_projet)

        #Projet pour test d'affichage
        self.liste_initial_projet = ["Projet 1", "Projet 2", "Projet 3", "test 1", "test 2"]
        self.liste_projets.addItems(self.liste_initial_projet)

        self.btn_new_projet = QPushButton("Nouveau projet")

        layout_principal = QVBoxLayout()
        layout_principal.addWidget(label_titre)
        layout_principal.addWidget(self.textbox_recherche, alignment=Qt.AlignmentFlag.AlignCenter)
        layout_principal.addWidget(self.liste_projets, alignment=Qt.AlignmentFlag.AlignCenter)
        layout_principal.addWidget(self.btn_new_projet, alignment=Qt.AlignmentFlag.AlignCenter)

        self.setLayout(layout_principal)

    def filter_projets(self,text):
        self.liste_projets.clear()

        for projet in self.liste_initial_projet:
            if text.lower() in projet.lower():
                self.liste_projets.addItem(projet)

    def open_window_projet(self, projet):
        nom_projet = projet.text()