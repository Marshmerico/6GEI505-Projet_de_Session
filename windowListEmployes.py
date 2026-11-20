from PyQt6.QtWidgets import QHeaderView, QLabel, QListWidget, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget, QLineEdit, QInputDialog, QMessageBox, QHBoxLayout
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QColor
from role import Role  
from database import chercher_list_employes, reinitialiser_mot_de_passe, chercher_statuts_approbation, supprimer_compte, chercher_employes_gestionnaire
from mysql.connector import IntegrityError

class WindowListEmployes(QWidget):

    employeSelectionne = pyqtSignal(str, int)

    def __init__(self, role, id_utilisateur): 
        super().__init__()
        self.role = role
        self.id_utilisateur = id_utilisateur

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
        self.liste_employes.setColumnCount(5)
        self.liste_employes.setHorizontalHeaderLabels(["", "Prénom", "Nom", "Rôle", "Statut"])
        header = self.liste_employes.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        self.liste_employes.setColumnWidth(0, 40)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self.liste_employes.setColumnHidden(4, role != Role.Admin )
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
        self.btn_supprimer = QPushButton("Supprimer le compte")
        self.btn_supprimer.setVisible(role == Role.Admin)
        self.btn_supprimer.clicked.connect(self.supprimer_compte_selectionne)

        ligne_boutons = QHBoxLayout()
        ligne_boutons.addStretch()
        ligne_boutons.addWidget(self.btn_reinitialiser)
        ligne_boutons.addWidget(self.btn_supprimer)
        ligne_boutons.addStretch()

        layout_principal = QVBoxLayout()
        layout_principal.addWidget(label_titre)
        layout_principal.addWidget(self.textbox_recherche, alignment=Qt.AlignmentFlag.AlignCenter)
        layout_principal.addWidget(self.liste_employes, alignment=Qt.AlignmentFlag.AlignCenter)
        layout_principal.addLayout(ligne_boutons)
        self.setLayout(layout_principal)


    def charger_donnees(self):
        if self.role == Role.Gestionnaire:
            self.tous_les_employes = chercher_employes_gestionnaire(self.id_utilisateur)
        elif self.role == Role.Admin:
            self.tous_les_employes = chercher_list_employes()
        else:
            self.tous_les_employes = []

        self.statuts = chercher_statuts_approbation()
        self.filter_employes(self.textbox_recherche.text())
        
    def afficher_tableau(self, employes):
        self.liste_employes.setRowCount(len(employes))
        for ligne_idx, (id_utilisateur, prenom, nom, role, est_verrouille) in enumerate(employes):
            item_prenom = QTableWidgetItem(prenom)
            item_prenom.setData(Qt.ItemDataRole.UserRole, id_utilisateur)
            self.liste_employes.setItem(ligne_idx, 1, item_prenom)
            self.liste_employes.setItem(ligne_idx, 2, QTableWidgetItem(nom))
            self.liste_employes.setItem(ligne_idx, 3, QTableWidgetItem(role))
            texte_statut = "Verrouillé" if est_verrouille else "Actif"
            item_statut = QTableWidgetItem(texte_statut)
            if est_verrouille :
                item_statut.setForeground(QColor("red"))
            self.liste_employes.setItem(ligne_idx, 4, item_statut)

            # Pastille (Simon, #39) : gris = aucune saisie, jaune = heures à approuver, vert = tout approuvé
            total, attente = self.statuts.get(id_utilisateur, (0, 0))
            if total == 0:
                couleur = "#9e9e9e"
            elif attente > 0:
                couleur = "#FFFF00"
            else:
                couleur = "#008000"

            point = QPushButton()
            point.setStyleSheet(
                f"min-width: 16px; max-width: 16px; min-height: 16px; max-height: 16px;"
                f"border-radius: 8px; border: none; background-color: {couleur};"
                )
            point.clicked.connect(lambda _, i=id_utilisateur, n=f"{prenom} {nom}": self.employeSelectionne.emit(n, i))
            boite_point = QWidget()
            layout_point = QHBoxLayout(boite_point)
            layout_point.setContentsMargins(0, 0, 0, 0)
            layout_point.setAlignment(Qt.AlignmentFlag.AlignCenter)
            layout_point.addWidget(point)
            self.liste_employes.setCellWidget(ligne_idx, 0, boite_point)

    def filter_employes(self, text):
        texte_cherche = text.lower()
        employes_filtres = []
        for employe in self.tous_les_employes:
            id_utilisateur, prenom, nom, role, est_verrouille = employe
            if (texte_cherche in prenom.lower()
                    or texte_cherche in nom.lower()
                    or texte_cherche in role.lower()):
                employes_filtres.append(employe)

        self.afficher_tableau(employes_filtres)

    def transmettre_employe_selectionne(self, item):
        ligne = item.row()
        item_prenom = self.liste_employes.item(ligne, 1)
        id_employe = item_prenom.data(Qt.ItemDataRole.UserRole)
        nom_complet = f"{item_prenom.text()} {self.liste_employes.item(ligne, 2).text()}"
        self.employeSelectionne.emit(nom_complet, id_employe)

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

        id_utilisateur = self.liste_employes.item(ligne, 1).data(Qt.ItemDataRole.UserRole)
        nom_complet = f"{self.liste_employes.item(ligne, 1).text()} {self.liste_employes.item(ligne, 2).text()}"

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

    def supprimer_compte_selectionne(self):
        if self.role != Role.Admin:
            return

        lignes = self.liste_employes.selectionModel().selectedRows()
        if not lignes:
            QMessageBox.warning(self, "Erreur", "Sélectionnez un compte.")
            return
        ligne = lignes[0].row()

        item = self.liste_employes.item(ligne, 1)
        id_utilisateur = item.data(Qt.ItemDataRole.UserRole)
        nom = f"{item.text()} {self.liste_employes.item(ligne, 2).text()}"

        confirmation = QMessageBox.question(self,"Supprimer le compte",f"Supprimer définitivement le compte de {nom} ?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,)

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        try:
            supprimer_compte(id_utilisateur)
        except IntegrityError:
            QMessageBox.warning(
                self, "Suppression impossible","Ce compte est lié à des tâches ou à des saisies de temps.")
            return
        except Exception as erreur:
            QMessageBox.critical(self, "Erreur", str(erreur))
            return

        self.charger_donnees()
        QMessageBox.information(self, "Succès", "Le compte a été supprimé.")
