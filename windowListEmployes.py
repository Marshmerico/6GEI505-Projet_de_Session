from PyQt6.QtWidgets import QHeaderView, QLabel, QListWidget, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget, QLineEdit, QInputDialog, QMessageBox, QHBoxLayout
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor
from role import Role  
from database import chercher_list_employes, reinitialiser_mot_de_passe


class WindowListEmployes(QWidget):

    employeSelectionne = pyqtSignal(str)

    def __init__(self, role): 
        super().__init__()
        self.role = role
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
        self.liste_employes.setColumnCount(4)
        self.liste_employes.setHorizontalHeaderLabels(["Prénom", "Nom", "Rôle", "Statut"])
        header = self.liste_employes.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.liste_employes.setColumnHidden(3, role != Role.Admin )
        self.liste_employes.verticalHeader().setVisible(False)
        self.liste_employes.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.liste_employes.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.liste_employes.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.liste_employes.setMouseTracking(False)

        self.tous_les_employes = []
        self.charger_donnees()

        self.liste_employes.itemDoubleClicked.connect(self.transmettre_employe_selectionne)

        self.btn_reinitialiser = QPushButton("Réinitialiser le mot de passe")
        self.btn_reinitialiser.setStyleSheet("max-width: 260px;")
        self.btn_reinitialiser.clicked.connect(self.reinitialiser_mdp)
        self.btn_reinitialiser.setVisible(role == Role.Admin)

        ligne_boutons = QHBoxLayout()
        ligne_boutons.addStretch()
        ligne_boutons.addWidget(self.btn_reinitialiser)
        ligne_boutons.addStretch()

        layout_principal = QVBoxLayout()
        layout_principal.addWidget(label_titre)
        layout_principal.addWidget(self.textbox_recherche, alignment=Qt.AlignmentFlag.AlignCenter)
        layout_principal.addWidget(self.liste_employes, alignment=Qt.AlignmentFlag.AlignCenter)
        layout_principal.addLayout(ligne_boutons)
        self.setLayout(layout_principal)


    def charger_donnees(self):
        #Va chercher les données à la base de données
        self.tous_les_employes = chercher_list_employes()
        self.afficher_tableau(self.tous_les_employes)
        
    def afficher_tableau(self, employes):
        self.liste_employes.setRowCount(len(employes))
        for ligne_idx, (id_utilisateur, prenom, nom, role, est_verrouille) in enumerate(employes):
            item_prenom = QTableWidgetItem(prenom)
            item_prenom.setData(Qt.ItemDataRole.UserRole, id_utilisateur)
            self.liste_employes.setItem(ligne_idx, 0, item_prenom)
            self.liste_employes.setItem(ligne_idx, 1, QTableWidgetItem(nom))
            self.liste_employes.setItem(ligne_idx, 2, QTableWidgetItem(role))
            texte_statut = "Verrouillé" if est_verrouille else "Actif"
            item_statut = QTableWidgetItem(texte_statut)
            if est_verrouille :
                item_statut.setForeground(QColor("red"))
            self.liste_employes.setItem(ligne_idx, 3, item_statut)

    def filter_employes(self, text):
        texte_cherche = text.lower()
        employes_filtres = []
        #TODO : Ne pas afficher l'employé connecté
        for employe in self.tous_les_employes:
            id_utilisateur, prenom, nom, role, est_verrouille = employe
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
        self.charger_donnees()
        self.liste_employes.clearSelection()

    def reinitialiser_mdp(self):
        lignes = self.liste_employes.selectionModel().selectedRows()
        if not lignes:
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner un utilisateur.")
            return
        
        ligne = lignes[0].row()

        id_utilisateur = self.liste_employes.item(ligne, 0).data(Qt.ItemDataRole.UserRole)
        nom_complet = f"{self.liste_employes.item(ligne, 0).text()} {self.liste_employes.item(ligne, 1).text()}"

        mdp, ok = QInputDialog.getText(self, "Réinitialiser le mot de passe",
            f"Nouveau mot de passe pour {nom_complet} :", QLineEdit.EchoMode.Password)
        if not ok:
            return
        confirmation, ok = QInputDialog.getText(self, "Réinitialiser le mot de passe",
            "Confirmez le mot de passe :", QLineEdit.EchoMode.Password)
        if not ok:
            return
        if mdp != confirmation:
            QMessageBox.warning(self, "Erreur", "Les mots de passe ne correspondent pas.")
            return

        try:
            reinitialiser_mot_de_passe(id_utilisateur, mdp)
        except ValueError as e:
            QMessageBox.warning(self, "Erreur", str(e))
            return
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"La réinitialisation a échoué :\n{e}")
            return

        QMessageBox.information(self, "Succès",
            f"Le mot de passe de {nom_complet} a été réinitialisé et son compte est déverrouillé.")
        
        self.charger_donnees()