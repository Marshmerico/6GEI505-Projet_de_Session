from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtWidgets import QDialog, QTreeWidget, QTreeWidgetItem, QVBoxLayout
from PyQt6.QtGui import QFont
from statuts import STATUTS
from alerte import Alerte


class DialogArborescence(QDialog):
    tache_choisi = pyqtSignal(object, list) # (id_tache_parente_a_ouvrir, pile)

    def __init__(self, lignes_taches,id_tache_courante=None, parent=None):
        super().__init__(parent)
        self.setWindowFlags(Qt.WindowType.Popup)
        self.resize(420,280)

        self.lignes = lignes_taches
        self.id_tache_courante = id_tache_courante
        self.ids_parents = {t[0]: t[1] for t in lignes_taches}
        self.titres = {t[0]: t[2] for t in lignes_taches}

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0,0,0,0)

        self.arbre = QTreeWidget()
        self.arbre.setHeaderLabels(["Tâche", "Statut"])
        self.arbre.setColumnWidth(0,275)
        self.arbre.itemDoubleClicked.connect(self.ouvrirTache)
        
        layout.addWidget(self.arbre)

        self.remplirArbre()

    def remplirArbre(self):
        noeuds = {}
        police_gras = QFont()
        police_gras.setBold(True)

        for id_tache, id_parent, titre, statut, h_prevues, h_reelles, d_debut, d_fin in self.lignes:
            item = QTreeWidgetItem([titre, STATUTS.get(statut, statut)])
            item.setData(0, Qt.ItemDataRole.UserRole, id_tache)

            _, _, niv = Alerte.evaluer_tache(statut, h_prevues, h_reelles, d_debut, d_fin)
            if niv in Alerte.COULEUR_ARBORESCENCE:
                item.setForeground(0, Alerte.COULEUR_ARBORESCENCE[niv])
            if self.id_tache_courante is not None and id_tache == self.id_tache_courante:
                item.setFont(0, police_gras)
                item.setFont(1, police_gras)
            noeuds[id_tache] = item

        for id_tache, item in noeuds.items():
            id_parent = self.ids_parents[id_tache]
            if id_parent is not None and id_parent in noeuds:
                noeuds[id_parent].addChild(item)
            else:
                self.arbre.addTopLevelItem(item)

        self.arbre.expandAll()

    def cheminKanbanContenant(self, id_tache):
        parents = []
        courant = self.ids_parents.get(id_tache)
        while courant is not None and courant in self.titres:
            parents.append((courant, self.titres[courant]))
            courant = self.ids_parents.get(courant)
        parents.reverse()
        idKanbanParent = parents[-1][0] if parents else None
        return idKanbanParent, parents

    def ouvrirTache(self, item):
        if item is None:
            return
        id_tache = item.data(0, Qt.ItemDataRole.UserRole)
        id_kanban_parent, pile = self.cheminKanbanContenant(id_tache)
        self.tache_choisi.emit(id_kanban_parent, pile)
        self.close()
