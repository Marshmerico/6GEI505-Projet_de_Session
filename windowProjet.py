from PyQt6.QtWidgets import (
    QApplication,
    QLineEdit,
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFormLayout,
    QHBoxLayout,
    QListWidget,
    QAbstractItemView,
)
import sys
from PyQt6.QtCore import Qt
from windowCreationTache import WindowCreationTache
from role import Role
from database import chercher_temps_tache


class WindowProjet(QWidget):
    def __init__(self, role: Role):
        super().__init__()

        self.bouton_nouvelle_tache = QPushButton("Nouvelle tâche")
        self.bouton_nouvelle_tache.clicked.connect(self.ouvrir_creation_tache)

        if role == Role.Employé:
            self.bouton_nouvelle_tache.setVisible(False)

        self.label_titre_projet = QLabel("Projet : <Titre du projet>")

        header = QHBoxLayout()
        header.addWidget(self.bouton_nouvelle_tache)
        header.addStretch()
        header.addWidget(self.label_titre_projet)
        header.addStretch()
        header.addWidget(QLabel("Gestionnaire : <Gestionnaire>"))

        kanban = QHBoxLayout()
        for nom in ["En attente", "Active", "Révision", "Terminée"]:
            titre = QLabel(nom)
            titre.setAlignment(Qt.AlignmentFlag.AlignCenter)

            liste = QListWidget()
            if role != Role.Employé:
                liste.setDragDropMode(QAbstractItemView.DragDropMode.DragDrop)
                liste.setDefaultDropAction(Qt.DropAction.MoveAction)
            liste.setFixedHeight(250)
            liste.itemClicked.connect(lambda item: self.afficher_temps_tache(item.data(Qt.ItemDataRole.UserRole)))
            if nom == "En attente":                    # EXEMPLE
                liste.addItem("<Tâche>\n<sous-tache>") # (À remplacer)
            colonne = QVBoxLayout()
            colonne.addWidget(titre)
            colonne.addWidget(liste)
            colonne.addStretch()
            kanban.addLayout(colonne)

        info = QFormLayout()
        info.setContentsMargins(75, 10, 75 , 10)
        info.setHorizontalSpacing(25)
        info.addRow("Nom :", QLabel("<nom de la tâche>"))
        info.addRow("Description :", QLabel("<description>"))
        self.label_heures_prevues = QLabel("-")
        self.label_heures_reelles = QLabel("-")
        info.addRow("Heures prévues :", self.label_heures_prevues)
        info.addRow("Heures réelles :", self.label_heures_reelles)
        info.addRow("Date de fin :", QLabel("<date>"))
        info.addRow("Employé assigné :", QLabel("<nom de la personne>"))
        info.addRow("Statut :", QLabel("<status>"))


        boutons = QHBoxLayout()
        boutons.addStretch()

    
        self.bouton_supprimer = QPushButton("Supprimer")
        boutons.addWidget(self.bouton_supprimer)
        self.bouton_supprimer.setVisible(role != Role.Employé)
        self.bouton_modifier = QPushButton("Modifier")
        self.bouton_modifier.setVisible(role != Role.Employé)
        boutons.addWidget(self.bouton_modifier)
        self.bouton_ouvrir = QPushButton("Ouvrir")
        boutons.addWidget(self.bouton_ouvrir)

        layout = QVBoxLayout(self)
        layout.addLayout(header)
        layout.addLayout(kanban)
        layout.addLayout(info)
        layout.addLayout(boutons)
    
    def afficher_projet(self, id_projet):
        pass

    def afficher_temps_tache(self, id_tache):
        donnees = chercher_temps_tache(id_tache)
        if donnees is None:
            return
        prevues, reelles = float(donnees[0]), float(donnees[1])
        self.label_heures_prevues.setText(f"{prevues:.2f} h")
        self.label_heures_reelles.setText(f"{reelles:.2f} h")

    def ouvrir_creation_tache(self):
       self.window_creation_tache = WindowCreationTache()
       self.window_creation_tache.show()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = WindowProjet(Role.Admin)
    window.show()
    sys.exit(app.exec())