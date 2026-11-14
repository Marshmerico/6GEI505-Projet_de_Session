from PyQt6.QtWidgets import QHeaderView, QLabel, QListWidget, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget, QLineEdit
from PyQt6.QtCore import Qt, pyqtSignal
from WindowCreationEmploye import WindowCreationEmploye
from role import Role  
from database import chercher_list_employes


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

        self.liste_employes = QTableWidget()
        self.liste_employes.setFixedWidth(600)
        self.liste_employes.setFixedHeight(400)
        self.liste_employes.setColumnCount(3)
        self.liste_employes.setHorizontalHeaderLabels(["Prénom", "Nom", "Role"])
        header = self.liste_employes.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.liste_employes.verticalHeader().setVisible(False)
        self.liste_employes.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.liste_employes.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.liste_employes.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.liste_employes.setMouseTracking(False)

        self.liste_employes.setStyleSheet("""
            /* Style de base des cellules */
            QTableWidget::item {
                color: black;
                background-color: white;
            }

            /* Couleur de fond lorsqu'une ligne est sélectionnée (cliquée) - Gris clair subtil */
            QTableWidget::item:selected {
                background-color: #EAEAEA;
                color: black;
            }

            /* Style des en-têtes du haut (font-weight mis à 'normal' au lieu de 'bold') */
            QHeaderView::section {
                background-color: #F1F3F5;
                color: black;
                font-weight: normal; 
                border: 1px solid #DCDCDC;
                padding: 4px;
            }

            QHeaderView::section:hover {
                background-color: #E2E6EA;
            }

            QHeaderView::section:pressed, QHeaderView::section:selected {
                background-color: #F1F3F5;
                color: black;
            }
        """)

        self.tous_les_employes = []
        self.charger_donnees()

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

    def charger_donnees(self):
        #Va chercher les données à la base de données
        self.tous_les_employes = chercher_list_employes()
        self.afficher_tableau(self.tous_les_employes)
        
    def afficher_tableau(self, employes):
        self.liste_employes.setRowCount(len(employes))
        for ligne_idx, (prenom, nom, id_utilisateur, role) in enumerate(employes):
            self.liste_employes.setItem(ligne_idx, 0, QTableWidgetItem(prenom))
            self.liste_employes.setItem(ligne_idx, 1, QTableWidgetItem(nom))
            self.liste_employes.setItem(ligne_idx, 2, QTableWidgetItem(role))
    
    def ouvrir_creation_employe(self):
        self.fenetre_creation_employe = WindowCreationEmploye()
        self.fenetre_creation_employe.show()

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
        self.employeSelectionne.emit(item.text())

    def showEvent(self, event):
        """Déclenché automatiquement chaque fois que la fenêtre redevient visible"""
        super().showEvent(event)
        self.liste_employes.clearSelection()