import sys
from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QComboBox, QMessageBox,
)
from PyQt6.QtCore import Qt

from database import chercher_comptes_en_attente, approuver_compte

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

        layout_principal = QVBoxLayout(self)
        layout_principal.addWidget(label_titre)
        layout_principal.addWidget(self.tableau, alignment=Qt.AlignmentFlag.AlignCenter)
        layout_principal.addLayout(ligne_actions)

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

    def showEvent(self, event):
        """Recharge la liste chaque fois que l'admin ouvre la page"""
        super().showEvent(event)
        self.charger_donnees()

    def showEvent(self, event):
        """Déclenché automatiquement chaque fois que la fenêtre redevient visible"""
        super().showEvent(event)
        self.tableau.clearSelection()

