from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import QDialog, QTreeWidget, QTreeWidgetItem, QVBoxLayout, QFormLayout, QLabel, QPushButton, QHBoxLayout, QHeaderView
from statuts import STATUTS
from alerte import Alerte
from database import chercher_projet, chercher_arborescence_taches

COULEUR_DEPASSEMENT = "#E53935"


def pourcentage(reelles, prevues):
    """Texte « 75 % » ; « - » si rien n'est prévu."""
    if not prevues:
        return "-"
    return f"{reelles / prevues * 100:.0f} %"


class DialogSuiviHeures(QDialog):
    """Tableau de bord du gestionnaire : heures estimées vs heures réellement consommées.

    Règles :
    - les heures prévues d'une tâche parente INCLUENT celles de ses sous-tâches :
      le total prévu du projet ne compte donc que les tâches de premier niveau ;
    - les heures réelles d'une tâche = ses heures + celles de toutes ses sous-tâches
      (seulement les saisies APPROUVÉES, TACHE.heures_totales) ;
    - si les sous-tâches directes prévoient plus d'heures que leur tâche parente, c'est signalé.
    """

    def __init__(self, id_projet, parent=None):
        super().__init__(parent)
        projet = chercher_projet(id_projet)
        lignes = chercher_arborescence_taches(id_projet)

        self.setWindowTitle(f"Suivi des heures — {projet['nom']}")
        self.resize(820, 620)
        layout = QVBoxLayout(self)

        # --- Préparer les tâches et leurs enfants ---
        taches = {}
        enfants = {}
        for id_tache, id_parent, titre, statut, prevues, reelles, d_debut, d_fin in lignes:
            taches[id_tache] = {
                "parent": id_parent, "titre": titre, "statut": statut,
                "prevues": float(prevues or 0), "reelles": float(reelles or 0),
            }
        for id_tache, t in taches.items():
            if t["parent"] in taches:
                enfants.setdefault(t["parent"], []).append(id_tache)
        racines = [i for i, t in taches.items() if t["parent"] not in taches]

        def reelles_cumulees(id_tache):
            """Heures approuvées de la tâche + celles de toutes ses sous-tâches."""
            return taches[id_tache]["reelles"] + sum(reelles_cumulees(e) for e in enfants.get(id_tache, []))

        # --- Synthèse du projet ---
        total_prevues = sum(taches[i]["prevues"] for i in racines)       # premier niveau seulement
        total_reelles = sum(t["reelles"] for t in taches.values())       # chaque heure comptée une fois
        budget = float(projet["budget_heures"] or 0)
        depassements = [i for i in enfants
                        if sum(taches[e]["prevues"] for e in enfants[i]) > taches[i]["prevues"]]

        synthese = QFormLayout()
        synthese.addRow("Budget du projet :", QLabel(f"{budget:g} h" if budget else "-"))
        label_prevu = QLabel(f"{total_prevues:g} h")
        if budget and total_prevues > budget:
            label_prevu.setText(f"{total_prevues:g} h  (plus que le budget !)")
            label_prevu.setStyleSheet(f"color: {COULEUR_DEPASSEMENT}; font-weight: bold;")
        synthese.addRow("Heures prévues (tâches de 1er niveau) :", label_prevu)
        synthese.addRow("Heures réelles :", QLabel(f"{total_reelles:g} h approuvées"))
        label_budget = QLabel(pourcentage(total_reelles, budget))
        niveau = Alerte.niveau_heures(budget, total_reelles)
        if niveau in Alerte.COULEUR_CERCLE:
            label_budget.setStyleSheet(f"color: {Alerte.COULEUR_CERCLE[niveau]}; font-weight: bold;")
        synthese.addRow("Budget consommé :", label_budget)
        if depassements:
            label_dep = QLabel(f"⚠ {len(depassements)} tâche(s) : les sous-tâches prévoient plus d'heures que la tâche parente.")
            label_dep.setStyleSheet(f"color: {COULEUR_DEPASSEMENT}; font-weight: bold;")
            synthese.addRow("", label_dep)
        layout.addLayout(synthese)

        note = QLabel("Heures réelles : saisies approuvées seulement, sous-tâches comprises. "
                      "Les heures prévues d'une tâche incluent celles de ses sous-tâches.")
        note.setWordWrap(True)
        note.setStyleSheet("font-style: italic;")
        layout.addWidget(note)

        # --- Détail par tâche (hiérarchie) ---
        arbre = QTreeWidget()
        arbre.setHeaderLabels(["Tâche", "Statut", "Prévues", "Sous-tâches", "Réelles", "Écart", "%"])
        # Colonne « Tâche » : prend toute la place restante ; colonnes de chiffres : juste la largeur utile.
        # Ainsi tout tient dans la fenêtre, sans barre de défilement horizontale.
        entete = arbre.header()
        entete.setStretchLastSection(False)
        entete.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for colonne in range(1, 7):
            entete.setSectionResizeMode(colonne, QHeaderView.ResizeMode.ResizeToContents)
        arbre.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        gras = QFont()
        gras.setBold(True)

        def creer_item(id_tache):
            t = taches[id_tache]
            prevues = t["prevues"]
            reelles = reelles_cumulees(id_tache)
            ids_enfants = enfants.get(id_tache, [])
            somme_enfants = sum(taches[e]["prevues"] for e in ids_enfants)

            item = QTreeWidgetItem([
                t["titre"],
                STATUTS.get(t["statut"], t["statut"]),
                f"{prevues:g} h",
                f"{somme_enfants:g} h" if ids_enfants else "",
                f"{reelles:g} h",
                f"{reelles - prevues:+g} h",
                pourcentage(reelles, prevues),
            ])
            for colonne in range(2, 7):
                item.setTextAlignment(colonne, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)

            # Heures réelles proches ou au-delà du prévu (mêmes seuils que les alertes)
            niv = Alerte.niveau_heures(prevues, reelles)
            if niv in Alerte.COULEUR_ARBORESCENCE:
                for colonne in (4, 5, 6):
                    item.setForeground(colonne, Alerte.COULEUR_ARBORESCENCE[niv])

            # Sous-tâches qui prévoient plus que leur tâche parente
            if ids_enfants and somme_enfants > prevues:
                for colonne in (2, 3):
                    item.setForeground(colonne, Alerte.COULEUR_ARBORESCENCE["rouge"])
                    item.setFont(colonne, gras)
                message = (f"Les sous-tâches prévoient {somme_enfants:g} h, "
                           f"soit {somme_enfants - prevues:g} h de plus que les {prevues:g} h prévues pour cette tâche.")
                item.setToolTip(2, message)
                item.setToolTip(3, message)
                item.setText(0, f"⚠ {t['titre']}")

            if ids_enfants:
                item.setToolTip(4, f"{t['reelles']:g} h sur la tâche elle-même + "
                                   f"{reelles - t['reelles']:g} h sur ses sous-tâches")

            for id_enfant in ids_enfants:
                item.addChild(creer_item(id_enfant))
            return item

        for id_racine in racines:
            arbre.addTopLevelItem(creer_item(id_racine))
        arbre.expandAll()
        layout.addWidget(arbre)

        bouton_fermer = QPushButton("Fermer")
        bouton_fermer.clicked.connect(self.close)
        bas = QHBoxLayout()
        bas.addStretch()
        bas.addWidget(bouton_fermer)
        layout.addLayout(bas)
