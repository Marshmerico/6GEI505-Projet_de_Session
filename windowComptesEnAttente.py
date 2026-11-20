import sys
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QComboBox, QMessageBox,
)
from PyQt6.QtCore import Qt

from database import chercher_comptes_en_attente, approuver_compte, chercher_comptes_verrouilles, debloquer_compte

class WindowComptesEnAttente(QWidget):
    def __init__(self):
        super().__init__()

        label_titre = QLabel("Comptes en attente", self)
        label_titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label_titre.setStyleSheet("font-size: 30px; font-weight: bold; margin-bottom: 20px;")

        self.tableau = QTableWidget()
        self.tableau.setFixedHeight(500)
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

        label_verrouilles = QLabel("Comptes verrouillés", self)
        label_verrouilles.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label_verrouilles.setStyleSheet("font-size: 20px; font-weight: bold; margin-top: 15px;")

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

        layout_principal = QVBoxLayout(self)
        layout_principal.addWidget(label_titre)
        layout_principal.addWidget(self.tableau, alignment=Qt.AlignmentFlag.AlignCenter)
        layout_principal.addLayout(ligne_actions)
        layout_principal.addWidget(label_verrouilles)
        layout_principal.addWidget(self.tableau_verrouilles, alignment=Qt.AlignmentFlag.AlignCenter)
        layout_principal.addLayout(ligne_debloquer)

        self.charger_donnees()

    def charger_donnees(self):
        comptes = chercher_comptes_en_attente()
        self.tableau.setRowCount(len(comptes))
        for ligne, (id_utilisateur,prenom, nom, courriel) in enumerate(comptes):
            item_prenom=QTableWidgetItem(prenom)
            item_prenom.setData(Qt.ItemDataRole.UserRole, id_utilisateur)
            self.tableau.setItem(ligne, 0, item_prenom)
            self.tableau.setItem(ligne, 1, QTableWidgetItem(nom))
            self.tableau.setItem(ligne, 2, QTableWidgetItem(courriel))

        comptes_verrouilles = chercher_comptes_verrouilles()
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

    def showEvent(self, event):
        """Déclenché automatiquement chaque fois que la fenêtre redevient visible"""
        super().showEvent(event)
        self.tableau.clearSelection()

