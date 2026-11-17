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
    QListWidgetItem,
)
import sys
from PyQt6.QtCore import Qt
from windowCreationTache import WindowCreationTache
from role import Role
from database import chercher_projet, chercher_taches_projet, chercher_taches_employe

STATUTS = {
    "EN_ATTENTE": "En attente",
    "ACTIVE": "Active",
    "REVISION": "Révision",
    "TERMINEE": "Terminée",
}


class WindowProjet(QWidget):
    def __init__(self, role: Role, id_utilisateur):
        super().__init__()

        self.role = role
        self.id_utilisateur = id_utilisateur
        self.id_projet = None   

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
        self.label_gestionnaire = QLabel("Gestionnaire : <Gestionnaire>")
        header.addWidget(self.label_gestionnaire)

        self.colonnes = {}
        kanban = QHBoxLayout()
        for code, nom in STATUTS.items():
            titre = QLabel(nom)
            titre.setAlignment(Qt.AlignmentFlag.AlignCenter)

            liste = QListWidget()
            self.colonnes[code] = liste
            if role != Role.Employé:
                liste.setDragDropMode(QAbstractItemView.DragDropMode.DragDrop)
                liste.setDefaultDropAction(Qt.DropAction.MoveAction)
            liste.setFixedHeight(250)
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
        info.addRow("Heures prévues :", QLabel("<temps estimé>"))
        info.addRow("Heures réelles :", QLabel("<temps réel>"))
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
      self.id_projet = id_projet
      projet = chercher_projet(id_projet)
      if projet is None:
          return
      self.label_titre_projet.setText(f"Projet : {projet['nom']}")
      self.label_gestionnaire.setText("Gestionnaire(s) : " + ", ".join(projet["gestionnaires"]))
      self.charger_taches()

    def ouvrir_creation_tache(self):
        self.window_creation_tache = WindowCreationTache(self.id_projet, self.id_utilisateur, self.role)
        self.window_creation_tache.tache_creee.connect(self.charger_taches)
        self.window_creation_tache.show()

    def charger_taches(self):
        for liste in self.colonnes.values():
            liste.clear()

        if self.role == Role.Employé:
            taches = chercher_taches_employe(self.id_utilisateur, self.id_projet)
        else:
            taches = chercher_taches_projet(self.id_projet)

        for id_tache, titre, statut in taches:
            item = QListWidgetItem(titre)
            item.setData(Qt.ItemDataRole.UserRole, id_tache)
            self.colonnes.get(statut, self.colonnes["EN_ATTENTE"]).addItem(item)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = WindowProjet(Role.Admin, 1)
    window.show()
    sys.exit(app.exec())