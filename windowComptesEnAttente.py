import sys
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QComboBox, QMessageBox, QTabWidget, QLineEdit,
)
from PyQt6.QtCore import Qt

from database import chercher_comptes_en_attente, approuver_compte, chercher_comptes_verrouilles, debloquer_compte

class WindowComptesEnAttente(QWidget):
    def __init__(self):
        super().__init__()

        label_titre = QLabel("Approbation et Déblocage", self)
        label_titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label_titre.setStyleSheet("font-size: 30px; font-weight: bold; margin-bottom: 20px;")

        self.tableau = QTableWidget()
        self.tableau.setFixedWidth(600)
        self.tableau.setColumnCount(3)
        self.tableau.setHorizontalHeaderLabels(["Prénom", "Nom", "Courriel"])
        self.tableau.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tableau.verticalHeader().setVisible(False)
        self.tableau.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tableau.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tableau.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        self.choix_role = QComboBox()
        self.choix_role.addItem("Employé",3)
        self.choix_role.addItem("Gestionnaire", 2)
        self.choix_role.addItem("Administrateur", 1)

        self.btn_approuver = QPushButton("Approuver")
        self.btn_approuver.clicked.connect(self.approuver)

        ligne_actions = QHBoxLayout()
        ligne_actions.addStretch()
        ligne_actions.addWidget(QLabel("Rôle :"))
        ligne_actions.addWidget(self.choix_role)
        ligne_actions.addWidget(self.btn_approuver)
        ligne_actions.addStretch()

        self.tableau_verrouilles = QTableWidget()
        self.tableau_verrouilles.setFixedWidth(600)
        self.tableau_verrouilles.setColumnCount(3)
        self.tableau_verrouilles.setHorizontalHeaderLabels(["Prénom", "Nom", "Courriel"])
        self.tableau_verrouilles.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tableau_verrouilles.verticalHeader().setVisible(False)
        self.tableau_verrouilles.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tableau_verrouilles.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tableau_verrouilles.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)

        self.btn_debloquer = QPushButton("Débloquer")
        self.btn_debloquer.clicked.connect(self.debloquer)

        ligne_debloquer = QHBoxLayout()
        ligne_debloquer.addStretch()
        ligne_debloquer.addWidget(self.btn_debloquer)
        ligne_debloquer.addStretch()

        # Onglet « Approbation » : comptes créés en attente d'un rôle
        page_approbation = QWidget()
        layout_approbation = QVBoxLayout(page_approbation)
        layout_approbation.addWidget(self.tableau, alignment=Qt.AlignmentFlag.AlignHCenter)
        layout_approbation.addLayout(ligne_actions)

        # Onglet « Déblocage » : comptes verrouillés après 3 échecs de connexion
        page_deblocage = QWidget()
        layout_deblocage = QVBoxLayout(page_deblocage)
        layout_deblocage.addWidget(self.tableau_verrouilles, alignment=Qt.AlignmentFlag.AlignHCenter)
        layout_deblocage.addLayout(ligne_debloquer)

        self.onglets = QTabWidget()
        self.onglets.addTab(page_approbation, "Approbation")
        self.onglets.addTab(page_deblocage, "Déblocage")

        # Barre de recherche : filtre les deux onglets par prénom, nom ou courriel
        self.textbox_recherche = QLineEdit()
        self.textbox_recherche.setPlaceholderText("Rechercher un compte...")
        self.textbox_recherche.setFixedWidth(600)
        self.textbox_recherche.textChanged.connect(self.filtrer_comptes)

        recherche = QHBoxLayout()
        recherche.addStretch()
        recherche.addWidget(QLabel("Recherche :"))
        recherche.addWidget(self.textbox_recherche)
        recherche.addStretch()

        self.comptes_en_attente = []
        self.comptes_verrouilles = []

        layout_principal = QVBoxLayout(self)
        layout_principal.addWidget(label_titre)
        layout_principal.addLayout(recherche)
        layout_principal.addWidget(self.onglets)

        self.charger_donnees()

    def charger_donnees(self):
        #Va chercher les données à la base de données
        self.comptes_en_attente = chercher_comptes_en_attente()
        self.comptes_verrouilles = chercher_comptes_verrouilles()
        self.filtrer_comptes(self.textbox_recherche.text())

    def filtrer_comptes(self, text):
        texte_cherche = text.lower()

        def correspond(compte):
            id_utilisateur, prenom, nom, courriel = compte
            return (texte_cherche in prenom.lower()
                    or texte_cherche in nom.lower()
                    or texte_cherche in courriel.lower())

        self.afficher_tableaux(
            [c for c in self.comptes_en_attente if correspond(c)],
            [c for c in self.comptes_verrouilles if correspond(c)],
        )

    def afficher_tableaux(self, comptes, comptes_verrouilles):
        self.tableau.setRowCount(len(comptes))
        for ligne, (id_utilisateur,prenom, nom, courriel) in enumerate(comptes):
            item_prenom=QTableWidgetItem(prenom)
            item_prenom.setData(Qt.ItemDataRole.UserRole, id_utilisateur)
            self.tableau.setItem(ligne, 0, item_prenom)
            self.tableau.setItem(ligne, 1, QTableWidgetItem(nom))
            self.tableau.setItem(ligne, 2, QTableWidgetItem(courriel))

        self.tableau_verrouilles.setRowCount(len(comptes_verrouilles))
        for ligne, (id_utilisateur, prenom, nom, courriel) in enumerate(comptes_verrouilles):
            item_prenom = QTableWidgetItem(prenom)
            item_prenom.setData(Qt.ItemDataRole.UserRole, id_utilisateur)
            self.tableau_verrouilles.setItem(ligne, 0, item_prenom)
            self.tableau_verrouilles.setItem(ligne, 1, QTableWidgetItem(nom))
            self.tableau_verrouilles.setItem(ligne, 2, QTableWidgetItem(courriel))

    def approuver(self):
        ligne = self.tableau.currentRow()
        if ligne == -1:
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner un compte à approuver.")
            return

        id_utilisateur = self.tableau.item(ligne, 0).data(Qt.ItemDataRole.UserRole)
        id_role = self.choix_role.currentData()



        if approuver_compte(id_utilisateur, id_role):
            nom_complet = f"{self.tableau.item(ligne, 0).text()} {self.tableau.item(ligne, 1).text()}"
            QMessageBox.information(self, "Succès", f"Le compte de {nom_complet} a été approuvé avec le rôle {self.choix_role.currentText()}.")
            self.charger_donnees()
        else:
         QMessageBox.critical(self, "Erreur", "Impossible d'approuver le compte. Vérifiez la base de données et réessayez.")

    def debloquer(self):
        ligne = self.tableau_verrouilles.currentRow()
        if ligne == -1:
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner un compte à débloquer.")
            return

        id_utilisateur = self.tableau_verrouilles.item(ligne, 0).data(Qt.ItemDataRole.UserRole)

        if debloquer_compte(id_utilisateur):
            nom_complet = f"{self.tableau_verrouilles.item(ligne, 0).text()} {self.tableau_verrouilles.item(ligne, 1).text()}"
            QMessageBox.information(self, "Succès", f"Le compte de {nom_complet} a été débloqué.")
            self.charger_donnees()
        else:
            QMessageBox.critical(self, "Erreur", "Impossible de débloquer le compte. Vérifiez la base de données et réessayez.")

    def showEvent(self, event):
        """Recharge la liste chaque fois que l'admin ouvre la page"""
        super().showEvent(event)
        self.charger_donnees()
        self.tableau.clearSelection()

