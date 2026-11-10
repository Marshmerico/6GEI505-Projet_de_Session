from PyQt6.QtWidgets import QLabel, QListWidget, QPushButton, QVBoxLayout, QWidget, QLineEdit
from PyQt6.QtCore import Qt, pyqtSignal
from WindowCreationEmploye import WindowCreationEmploye
from role import Role  # ← ajout


class WindowListEmployes(QWidget):

    employeSelectionne = pyqtSignal(str)

    def __init__(self, role): 
        super().__init__()

        label_titre = QLabel("Liste Employés", self)
        label_titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label_titre.setStyleSheet("font-size: 30px; font-weight: bold; margin-bottom: 20px;")

        self.textbox_recherche = QLineEdit()
        self.textbox_recherche.setPlaceholderText("Rechercher un employé...")
        self.textbox_recherche.setFixedWidth(600)
        self.textbox_recherche.textChanged.connect(self.filter_employes)

        self.liste_employes = QListWidget()
        self.liste_employes.setFixedWidth(600)
        self.liste_employes.setFixedHeight(400)

        #Projet pour test d'affichage
        self.liste_initial_projet = ["Camille Barrette", "Emeric Renaud", "Simon-Olivier Larouche", "Simon Hamel", "Camille Simard"]
        self.liste_employes.addItems(self.liste_initial_projet)
        self.liste_employes.itemDoubleClicked.connect(self.transmettre_employe_selectionne)

        self.btn_new_employe = QPushButton("Nouveau employé")   
        self.btn_new_employe.clicked.connect(self.ouvrir_creation_employe)
        self.btn_new_employe.setVisible(role == Role.Admin)  # ← ajout

        layout_principal = QVBoxLayout()
        layout_principal.addWidget(label_titre)
        layout_principal.addWidget(self.textbox_recherche, alignment=Qt.AlignmentFlag.AlignCenter)
        layout_principal.addWidget(self.liste_employes, alignment=Qt.AlignmentFlag.AlignCenter)
        layout_principal.addWidget(self.btn_new_employe, alignment=Qt.AlignmentFlag.AlignCenter)

        self.setLayout(layout_principal)

    def ouvrir_creation_employe(self):
        self.fenetre_creation_employe = WindowCreationEmploye()
        self.fenetre_creation_employe.show()


    def filter_employes(self,text):
        self.liste_employes.clear()

        for employe in self.liste_initial_projet:
            if text.lower() in employe.lower():
                self.liste_employes.addItem(employe)

    def transmettre_employe_selectionne(self, item):
        self.employeSelectionne.emit(item.text())