from PyQt6.QtWidgets import (
    QApplication,
    QLineEdit,
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFormLayout,
    QHBoxLayout,
    QListWidget
)
import sys
from PyQt6.QtCore import Qt
from windowCreationTache import windowCreationTache
from role import Role


class windowProjet(QWidget):
    def __init__(self, role: Role):
        super().__init__()

        self.bouton_nouvelle_tache = QPushButton("Nouvelle tâche")
        self.bouton_nouvelle_tache.clicked.connect(self.ouvrir_creation_tache)

        if role == Role.Employé:
            self.bouton_nouvelle_tache.setVisible(False)

        self.label_titre_projet = QLabel("Projet: <Titre du projet>")

        header = QHBoxLayout()
        header.addWidget(self.bouton_nouvelle_tache)
        header.addStretch()
        header.addWidget(self.label_titre_projet)
        header.addStretch()
        header.addWidget(QLabel("Gestionnaire: <Gestionnaire>"))

        kanban = QHBoxLayout()
        for nom in ["En attente", "Active", "Révision", "Terminée"]:
            titre = QLabel(nom)
            titre.setAlignment(Qt.AlignmentFlag.AlignCenter)

            liste = QListWidget()
            liste.setFixedHeight(250)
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
        info.addRow("Nom:", QLabel("<nom de la tâche>"))
        info.addRow("Description:", QLabel("<description>"))
        info.addRow("Temps estimé:", QLabel("<temps estimé>"))
        info.addRow("Temps réel:", QLabel("<temps réel>"))
        info.addRow("Date limite:", QLabel("<date>"))
        info.addRow("Personne assignée:", QLabel("<nom de la personne>"))
        info.addRow("Status:", QLabel("<status>"))


        boutons = QHBoxLayout()
        boutons.addStretch()
        boutons.addWidget(QPushButton("Supprimer"))
        boutons.addWidget(QPushButton("Modifier"))
        boutons.addWidget(QPushButton("Ouvrir"))


        layout = QVBoxLayout(self)
        layout.addLayout(header)
        layout.addLayout(kanban)
        layout.addLayout(info)
        layout.addLayout(boutons)
    
    def afficher_projet(self, nom):
        self.label_titre_projet.setText(f"Projet: {nom}")

    def ouvrir_creation_tache(self):
       self.window_creation_tache = windowCreationTache()
       self.window_creation_tache.show()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = windowProjet(Role.Admin)
    window.show()
    sys.exit(app.exec())