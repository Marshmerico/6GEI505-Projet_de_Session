from PyQt6.QtWidgets import QHeaderView, QLabel, QListWidget, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget, QLineEdit
from PyQt6.QtCore import Qt, pyqtSignal
from role import Role  
from database import chercher_list_employes


class WindowListEmployes(QWidget):

    employeSelectionne = pyqtSignal(str, int)

    def __init__(self, role): 
        super().__init__()

        label_titre = QLabel("Employés", self)
        label_titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label_titre.setStyleSheet("font-size: 30px; font-weight: bold; margin-bottom: 20px;")

        self.textbox_recherche = QLineEdit()
        self.textbox_recherche.setPlaceholderText("Rechercher un employé...")
        self.textbox_recherche.setFixedWidth(600)
        self.textbox_recherche.textChanged.connect(self.filter_employes)

        self.liste_employes = QTableWidget()
        self.liste_employes.setFixedWidth(600)
        self.liste_employes.setFixedHeight(400)
        self.liste_employes.setColumnCount(3)
        self.liste_employes.setHorizontalHeaderLabels(["Prénom", "Nom", "Rôle"])
        header = self.liste_employes.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.liste_employes.verticalHeader().setVisible(False)
        self.liste_employes.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.liste_employes.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.liste_employes.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.liste_employes.setMouseTracking(False)

        self.tous_les_employes = []
        self.charger_donnees()

        self.liste_employes.itemDoubleClicked.connect(self.transmettre_employe_selectionne)

        layout_principal = QVBoxLayout()
        layout_principal.addWidget(label_titre)
        layout_principal.addWidget(self.textbox_recherche, alignment=Qt.AlignmentFlag.AlignCenter)
        layout_principal.addWidget(self.liste_employes, alignment=Qt.AlignmentFlag.AlignCenter)
        self.setLayout(layout_principal)
       

    def charger_donnees(self):
        #Va chercher les données à la base de données
        self.tous_les_employes = chercher_list_employes()
        self.afficher_tableau(self.tous_les_employes)
        
    def afficher_tableau(self, employes):
        self.liste_employes.setRowCount(len(employes))
        for ligne_idx, (id_utilisateur, prenom, nom, role) in enumerate(employes):
            item_prenom = QTableWidgetItem(prenom)
            item_prenom.setData(Qt.ItemDataRole.UserRole, id_utilisateur)
            self.liste_employes.setItem(ligne_idx, 0, item_prenom)
            self.liste_employes.setItem(ligne_idx, 1, QTableWidgetItem(nom))
            self.liste_employes.setItem(ligne_idx, 2, QTableWidgetItem(role))

    def filter_employes(self, text):
        texte_cherche = text.lower()
        employes_filtres = []
        #TODO : Ne pas afficher l'employé connecté
        for employe in self.tous_les_employes:
            id_utilisateur, prenom, nom, role = employe
            if (texte_cherche in prenom.lower()
                    or texte_cherche in nom.lower()
                    or texte_cherche in role.lower()):
                employes_filtres.append(employe)

        self.afficher_tableau(employes_filtres)

    def transmettre_employe_selectionne(self, item):
        ligne = item.row()
        item_prenom = self.liste_employes.item(ligne, 0)
        id_employe = item_prenom.data(Qt.ItemDataRole.UserRole)
        nom_complet = f"{item_prenom.text()} {self.liste_employes.item(ligne, 1).text()}"
        self.employeSelectionne.emit(nom_complet, id_employe)

    def showEvent(self, event):
        """Déclenché automatiquement chaque fois que la fenêtre redevient visible"""
        super().showEvent(event)
        self.liste_employes.clearSelection()