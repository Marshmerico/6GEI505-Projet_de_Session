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
    QMessageBox,
)
import sys
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from database import chercher_projet, chercher_taches_projet, chercher_taches_employe, modifier_statut_tache, chercher_details_tache
from windowCreationTache import WindowCreationTache
from role import Role

STATUTS = {
    "EN_ATTENTE": "En attente",
    "ACTIVE": "Active",
    "REVISION": "Révision",
    "TERMINEE": "Terminée",
}

class ColonneKanban(QListWidget):
    tache_deplacee = pyqtSignal(int, str)   # (id_tache, nouveau statut)

    def __init__(self, statut):
        super().__init__()
        self.statut = statut

    def dropEvent(self, event):
        source = event.source()
        ids = []
        if isinstance(source, QListWidget) and source is not self:
            ids = [item.data(Qt.ItemDataRole.UserRole) for item in source.selectedItems()]
        super().dropEvent(event)
        for id_tache in ids:
            self.tache_deplacee.emit(id_tache, self.statut)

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


        self.label_infos_projet = QLabel("")
        self.label_infos_projet.setWordWrap(True)
        self.label_infos_projet.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.colonnes = {}
        kanban = QHBoxLayout()

        for code, nom in STATUTS.items():
            titre = QLabel(nom)
            titre.setAlignment(Qt.AlignmentFlag.AlignCenter)

            liste = ColonneKanban(code)
            liste.tache_deplacee.connect(self.changer_statut)
            liste.itemClicked.connect(self.afficher_tache)
            self.colonnes[code] = liste
            liste.setFixedHeight(250)
            colonne = QVBoxLayout()
            colonne.addWidget(titre)
            colonne.addWidget(liste)
            colonne.addStretch()
            kanban.addLayout(colonne)

        info = QFormLayout()
        info.setContentsMargins(75, 10, 75 , 10)
        info.setHorizontalSpacing(25)
        self.info_nom = QLabel("-")
        self.info_description = QLabel("-")
        self.info_description.setWordWrap(True)
        self.info_prevues = QLabel("-")
        self.info_reelles = QLabel("-")
        self.info_date_fin = QLabel("-")
        self.info_employes = QLabel("-")
        self.info_statut = QLabel("-")
        info.addRow("Nom :", self.info_nom)
        info.addRow("Description :", self.info_description)
        info.addRow("Heures prévues :", self.info_prevues)
        info.addRow("Heures réelles :", self.info_reelles)
        info.addRow("Date de fin :", self.info_date_fin)
        info.addRow("Employé(s) assigné(s) :", self.info_employes)
        info.addRow("Statut :", self.info_statut)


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
        layout.addWidget(self.label_infos_projet)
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
      morceaux = []
      if projet["date_debut"] and projet["date_fin"]:
          morceaux.append(f"Du {projet['date_debut']} au {projet['date_fin']}")
      if projet["budget_heures"] is not None:
          morceaux.append(f"Budget : {projet['budget_heures']} h")
      if projet["description"]:
          morceaux.append(projet["description"])
      self.label_infos_projet.setText("  ·  ".join(morceaux))
      peut_modifier = self.role == Role.Admin or (
            self.role == Role.Gestionnaire and self.id_utilisateur in projet["ids_gestionnaires"]
      )
      self.appliquer_droits(peut_modifier)
      self.charger_taches()

    def appliquer_droits(self, peut_modifier):
        self.bouton_nouvelle_tache.setVisible(peut_modifier)
        self.bouton_modifier.setVisible(peut_modifier)
        self.bouton_supprimer.setVisible(peut_modifier)

        if peut_modifier:
            mode = QAbstractItemView.DragDropMode.DragDrop
        else:
            mode = QAbstractItemView.DragDropMode.NoDragDrop
        for liste in self.colonnes.values():
            liste.setDragDropMode(mode)
            liste.setDefaultDropAction(Qt.DropAction.MoveAction)

        if not peut_modifier:
            self.label_titre_projet.setText(self.label_titre_projet.text() + " (lecture seule)")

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
        self.afficher_tache(None)

        
    def afficher_tache(self, item):
        if item is None:
            details = None
        else:
            details = chercher_details_tache(item.data(Qt.ItemDataRole.UserRole))

        if details is None:
            for label in (self.info_nom, self.info_description, self.info_prevues,
                          self.info_reelles, self.info_date_fin, self.info_employes, self.info_statut):
                label.setText("-")
            return

        self.info_nom.setText(details["titre"])
        self.info_description.setText(details["description"] or "-")
        self.info_prevues.setText(f"{details['heures_prevues'] or 0} h")
        self.info_reelles.setText(f"{details['heures_reelles'] or 0} h")
        self.info_date_fin.setText(str(details["date_fin"] or "-"))
        self.info_employes.setText(details["employes"] or "Aucun")
        self.info_statut.setText(STATUTS.get(details["statut"], details["statut"]))

    def changer_statut(self, id_tache, statut):
        try:
            modifier_statut_tache(id_tache, statut)
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Le statut n'a pas pu être enregistré :\n{e}")
            QTimer.singleShot(0, self.charger_taches)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = WindowProjet(Role.Admin, 1)
    window.show()
    sys.exit(app.exec())