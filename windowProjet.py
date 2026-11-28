from PyQt6.QtWidgets import (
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
    QGroupBox,
    QDialog,
    QSpinBox
)
from PyQt6.QtCore import Qt, pyqtSignal, QTimer
from database import chercher_projet, chercher_taches_projet, chercher_taches_employe, modifier_statut_tache, chercher_details_tache, chercher_arborescence_taches, supprimer_tache_et_sous_tache, tache_a_sous_taches, modifier_wip_projet, compter_wip_colonne
from windowCreationTache import WindowCreationTache
from role import Role
from dialogArborescence import DialogArborescence
from statuts import STATUTS, STATUTS_PROJET
from dialogCommentaires import DialogCommentaire
from dialogSuiviHeures import DialogSuiviHeures
from alerte import Alerte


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
        self.id_tache_parente = None
        self.pile = []
        self.id_tache_selectionnee = None 

        self.bouton_nouvelle_tache = QPushButton("Nouvelle tâche")
        self.bouton_nouvelle_tache.clicked.connect(self.ouvrir_creation_tache)

        if role == Role.Employé:
            self.bouton_nouvelle_tache.setVisible(False)

        self.label_titre_projet = QLabel("Projet : <Titre du projet>")

        self.bouton_arborescence = QPushButton("☰")
        self.bouton_arborescence.setObjectName("boutonArborescence")
        self.bouton_arborescence.setFixedSize(32,28)
        self.bouton_arborescence.clicked.connect(self.ouvrir_arborescence)
        
        self.bouton_retour = QPushButton("Retour")
        self.bouton_retour.setVisible(False)
        self.bouton_retour.clicked.connect(self.retour)

        header = QHBoxLayout()
        header.addWidget(self.bouton_arborescence)
        header.addWidget(self.bouton_retour)
        header.addWidget(self.bouton_nouvelle_tache)
        header.addStretch()
        header.addWidget(self.label_titre_projet)
        header.addStretch()
        # Espace de la largeur du bouton à droite pour garder le titre centré
        politique = self.bouton_nouvelle_tache.sizePolicy()
        politique.setRetainSizeWhenHidden(True)
        self.bouton_nouvelle_tache.setSizePolicy(politique)
        header.addSpacing(self.bouton_nouvelle_tache.sizeHint().width())

        self.colonnes = {}
        self.wip_max = {"ACTIVE" : 3, "REVISION" : 3}
        self.labels_wip = {}
        self.boutons_wip = {}
        kanban = QHBoxLayout()

        for code, nom in STATUTS.items():
            entete_colonne = QHBoxLayout()
            entete_colonne.setContentsMargins(0, 0, 0, 0)
            entete_colonne.setSpacing(6)
            entete_colonne.addStretch()
            
            titre = QLabel(nom)
            titre.setFixedHeight(22)
            entete_colonne.addWidget(titre)

            if code in self.wip_max:
                label_wip = QLabel(f"0/{self.wip_max[code]}")
                label_wip.setFixedHeight(22)
                self.labels_wip[code] = label_wip
                entete_colonne.addWidget(label_wip)

                btn_wip = QPushButton("⚙")
                btn_wip.setObjectName("boutonWip")
                btn_wip.setFixedSize(22, 22)
                btn_wip.setToolTip(f"Modifier la limite WIP ({nom})")
                btn_wip.clicked.connect(lambda _, c=code, n=nom: self.modifier_wip(c, n))
                self.boutons_wip[code] = btn_wip
                entete_colonne.addWidget(btn_wip)

            entete_colonne.addStretch()

            liste = ColonneKanban(code)
            liste.tache_deplacee.connect(self.changer_statut)
            liste.itemClicked.connect(self.afficher_tache)
            liste.itemDoubleClicked.connect(self.ouvrir_tache_double_clic)
            self.colonnes[code] = liste
            liste.setFixedHeight(250)
            colonne = QVBoxLayout()
            colonne.addLayout(entete_colonne)
            colonne.addWidget(liste)
            colonne.addStretch()
            kanban.addLayout(colonne)

        info = QFormLayout()
        info.setContentsMargins(10, 10, 10, 10)
        info.setHorizontalSpacing(25)
        self.info_nom = QLabel("-")
        self.info_description = QLabel("-")
        self.info_description.setWordWrap(True)
        self.info_prevues = QLabel("-")
        self.info_reelles = QLabel("-")
        self.info_date_debut = QLabel("-")
        self.info_date_fin = QLabel("-")
        self.info_employes = QLabel("-")
        self.info_statut = QLabel("-")

        self.cercle_reelles = QLabel("")
        self.cercle_reelles.setFixedWidth(16)
        ligne_reelles = QHBoxLayout()
        ligne_reelles.setContentsMargins(0,0,0,0)
        ligne_reelles.setSpacing(6)
        ligne_reelles.addWidget(self.info_reelles)
        ligne_reelles.addWidget(self.cercle_reelles)
        ligne_reelles.addStretch()

        self.cercle_date_fin = QLabel("")
        self.cercle_date_fin.setFixedWidth(16)
        ligne_date_fin = QHBoxLayout()
        ligne_date_fin.setContentsMargins(0,0,0,0)
        ligne_date_fin.setSpacing(6)
        ligne_date_fin.addWidget(self.info_date_fin)
        ligne_date_fin.addWidget(self.cercle_date_fin)
        ligne_date_fin.addStretch()

        info.addRow("Nom :", self.info_nom)
        info.addRow("Description :", self.info_description)
        info.addRow("Heures prévues :", self.info_prevues)
        info.addRow("Heures réelles :", ligne_reelles)
        info.addRow("Date de début :", self.info_date_debut)
        info.addRow("Date de fin :", ligne_date_fin)
        info.addRow("Employé(s) assigné(s) :", self.info_employes)
        info.addRow("Statut :", self.info_statut)

        self.bouton_commentaires = QPushButton("Commentaires")
        self.bouton_commentaires.setEnabled(False)
        self.bouton_commentaires.clicked.connect(self.ouvrir_commentaires)

        bas_tache = QHBoxLayout()
        bas_tache.addStretch()
        bas_tache.addWidget(self.bouton_commentaires)

        layout_tache = QVBoxLayout()
        layout_tache.setContentsMargins(10,10,10,10)
        layout_tache.addLayout(info)
        layout_tache.addStretch()
        layout_tache.addLayout(bas_tache)

        self.projet_gestionnaires = QLabel("-")
        self.projet_gestionnaires.setWordWrap(True)
        self.projet_dates = QLabel("-")
        self.projet_code = QLabel("-")
        self.projet_etat = QLabel("-")
        self.projet_budget = QLabel("-")
        self.projet_description = QLabel("-")
        self.projet_description.setWordWrap(True)

        info_projet = QFormLayout()
        info_projet.setContentsMargins(10, 10, 10, 10)
        info_projet.setHorizontalSpacing(25)
        info_projet.addRow("Code :", self.projet_code)
        info_projet.addRow("État :", self.projet_etat)
        info_projet.addRow("Gestionnaire(s) :", self.projet_gestionnaires)
        info_projet.addRow("Dates :", self.projet_dates)
        info_projet.addRow("Budget :", self.projet_budget)
        info_projet.addRow("Description :", self.projet_description)

        groupe_tache = QGroupBox("Tâche sélectionnée")
        groupe_tache.setLayout(layout_tache)
        groupe_projet = QGroupBox("Projet")
        groupe_projet.setLayout(info_projet)

        bas = QHBoxLayout()
        bas.addWidget(groupe_tache, 1)
        bas.addWidget(groupe_projet, 1)


        boutons = QHBoxLayout()
        # Tableau de bord estimé vs réel (gestionnaire et admin)
        self.bouton_suivi = QPushButton("Suivi des heures")
        self.bouton_suivi.clicked.connect(self.ouvrir_suivi_heures)
        self.bouton_suivi.setVisible(role != Role.Employé)
        boutons.addWidget(self.bouton_suivi)
        boutons.addStretch()

    
        self.bouton_supprimer = QPushButton("Supprimer tâche")
        self.bouton_supprimer.clicked.connect(self.supprimer_tache)
        boutons.addWidget(self.bouton_supprimer)
        self.bouton_supprimer.setVisible(role != Role.Employé)
        self.bouton_modifier = QPushButton("Modifier tâche")
        self.bouton_modifier.setVisible(role != Role.Employé)
        self.bouton_modifier.clicked.connect(self.modifier_tache)
        boutons.addWidget(self.bouton_modifier)
        self.bouton_ouvrir = QPushButton("Ouvrir tâche")
        self.bouton_ouvrir.clicked.connect(self.ouvrir_tache)
        boutons.addWidget(self.bouton_ouvrir)

        layout = QVBoxLayout(self)
        layout.addLayout(header)
        layout.addLayout(kanban)
        layout.addLayout(bas)
        layout.addLayout(boutons)
    
    def afficher_projet(self, id_projet):
      self.id_projet = id_projet
      self.pile = []
      self.id_tache_parente = None
      projet = chercher_projet(id_projet)
      self.wip_max = {
          "ACTIVE": projet.get("wip_max_active") or 3,
          "REVISION" : projet.get("wip_max_revision") or 3,
      }
      if projet is None:
          return
      self.label_titre_projet.setText(f"Projet : {projet['nom']}")
      self.projet_gestionnaires.setText(", ".join(projet["gestionnaires"]) or "Aucun")
      if projet["date_debut"] and projet["date_fin"]:
          self.projet_dates.setText(f"Du {projet['date_debut']} au {projet['date_fin']}")
      else:
          self.projet_dates.setText("-")
      if projet["budget_heures"] is not None:
          self.projet_budget.setText(f"{projet['budget_heures']} h")
      else:
          self.projet_budget.setText("-")
      self.projet_description.setText(projet["description"] or "-")
      self.projet_code.setText(projet["code"] or "-")
      self.projet_etat.setText(STATUTS_PROJET.get(projet["statut"], projet["statut"] or "-"))
      peut_modifier = self.role == Role.Admin or (
            self.role == Role.Gestionnaire and self.id_utilisateur in projet["ids_gestionnaires"]
      )
      self.appliquer_droits(peut_modifier)
      self.charger_taches()

    def appliquer_droits(self, peut_modifier):
        self.bouton_nouvelle_tache.setVisible(peut_modifier)
        self.bouton_modifier.setVisible(peut_modifier)
        self.bouton_supprimer.setVisible(peut_modifier)
        
        for btn in self.boutons_wip.values():
            btn.setVisible(peut_modifier)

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
        self.window_creation_tache = WindowCreationTache(self.id_projet, self.id_utilisateur, self.role, self.id_tache_parente)
        self.window_creation_tache.tache_creee.connect(self.charger_taches)
        self.window_creation_tache.show()

    def charger_taches(self):
        for liste in self.colonnes.values():
            liste.clear()

        if self.role == Role.Employé:
            taches = chercher_taches_employe(self.id_utilisateur, self.id_projet, self.id_tache_parente)
        else:
            taches = chercher_taches_projet(self.id_projet, self.id_tache_parente)

        for id_tache, titre, statut, a_sous_tache, h_prevues, h_reelles, d_debut, d_fin in taches:
            texte = f"{titre} >" if a_sous_tache else titre
            item = QListWidgetItem(texte)
            item.setData(Qt.ItemDataRole.UserRole, id_tache)
            if statut != "TERMINEE":
                _, _, niv = Alerte.evaluer_tache(statut, h_prevues, h_reelles, d_debut, d_fin)
                if niv in Alerte.COULEURS_TACHE:
                    couleur_fond, couleur_texte = Alerte.COULEURS_TACHE[niv]
                    item.setBackground(couleur_fond)
                    item.setForeground(couleur_texte)

            self.colonnes.get(statut, self.colonnes["EN_ATTENTE"]).addItem(item)
        self.afficher_tache(None)
        self.mettre_a_jour_titre()
        self.mettre_a_jour_wip()

    def mettre_a_jour_wip(self):
        for code, max_val in self.wip_max.items():
            if self.id_projet is not None:
                nb_actuel = compter_wip_colonne(self.id_projet, code, self.id_tache_parente)
            else:
                nb_actuel = self.colonnes[code].count()

            label = self.labels_wip[code]
            label.setText(f"{nb_actuel}/{max_val}")
            if nb_actuel > max_val:
                label.setStyleSheet("color: #c0392b; font-weight: bold;")
            elif nb_actuel == max_val:
                label.setStyleSheet("color: #d35400; font-weight: bold;")
            else:
                label.setStyleSheet("")

    def modifier_wip(self, code_statut, nom_colonne):
        dialogue = QDialog(self)
        dialogue.setWindowTitle("Limite WIP")
        dialogue.setMinimumWidth(340)

        layout = QVBoxLayout(dialogue)
        layout.setSpacing(12)

        label = QLabel(f"Nombre maximum de tâches pour « {nom_colonne} » :")
        layout.addWidget(label)

        spin = QSpinBox()
        spin.setRange(1, 99)
        spin.setValue(self.wip_max[code_statut])
        spin.selectAll()
        layout.addWidget(spin)

        boutons = QHBoxLayout()
        btn_annuler = QPushButton("Annuler")
        btn_enregistrer = QPushButton("Enregistrer")
        btn_enregistrer.setDefault(True)

        btn_annuler.clicked.connect(dialogue.reject)
        btn_enregistrer.clicked.connect(dialogue.accept)

        boutons.addWidget(btn_annuler, 1)
        boutons.addWidget(btn_enregistrer, 1)
        layout.addLayout(boutons)

        if dialogue.exec() != QDialog.DialogCode.Accepted:
            return

        valeur = spin.value()
        nouveau_wip = dict(self.wip_max)
        nouveau_wip[code_statut] = valeur

        if self.id_projet is not None:
            try:
                modifier_wip_projet(
                    self.id_projet,
                    nouveau_wip["ACTIVE"],
                    nouveau_wip["REVISION"],
                    self.id_utilisateur,
                    self.role == Role.Admin,
                )
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"La limite WIP n'a pas pu être enregistrée :\n{e}")
                return

        self.wip_max = nouveau_wip
        self.mettre_a_jour_wip()

    def afficher_tache(self, item):
        colonne_source = self.sender()
        if isinstance(colonne_source, QListWidget):
            self.effacer_autres_selections(colonne_source)

        self.id_tache_selectionnee = None if item is None else item.data(Qt.ItemDataRole.UserRole)
        if item is None:
            details = None
        else:
            details = chercher_details_tache(item.data(Qt.ItemDataRole.UserRole))

        if details is None:
            self.cercle_reelles.setText("")
            self.cercle_date_fin.setText("")
            self.bouton_commentaires.setEnabled(False)
            self.bouton_modifier.setEnabled(False)
            self.bouton_supprimer.setEnabled(False)
            self.bouton_ouvrir.setEnabled(False)
            for label in (self.info_nom, self.info_description, self.info_prevues,
                          self.info_reelles, self.info_date_debut, self.info_date_fin, self.info_employes, self.info_statut):
                label.setText("-")
            return

        self.info_nom.setText(details["titre"])
        self.info_description.setText(details["description"] or "-")
        self.info_prevues.setText(f"{details['heures_prevues'] or 0} h")
        self.info_reelles.setText(f"{details['heures_reelles'] or 0} h")
        self.info_date_debut.setText(str(details["date_debut"] or "-"))
        self.info_date_fin.setText(str(details["date_fin"] or "-"))
        self.info_employes.setText(details["employes"] or "Aucun")
        self.info_statut.setText(STATUTS.get(details["statut"], details["statut"]))

        if details["statut"] == "TERMINEE":
            niv_h = None
            niv_t = None
        else:
            niv_h, niv_t, _ = Alerte.evaluer_tache(details["statut"], details["heures_prevues"],details["heures_reelles"],details["date_debut"],details["date_fin"])
        self.appliquer_cercle(self.cercle_reelles, niv_h)
        self.appliquer_cercle(self.cercle_date_fin, niv_t)

        if details["a_commentaire"]:
            self.bouton_commentaires.setText("Commentaires >")
        else:
            self.bouton_commentaires.setText("Commentaires")
        
        self.bouton_commentaires.setEnabled(True)
        self.bouton_modifier.setEnabled(details["statut"] != "TERMINEE")
        self.bouton_supprimer.setEnabled(True)
        self.bouton_ouvrir.setEnabled(True)

    def appliquer_cercle(self, label_cercle, niveau):
        couleur = Alerte.COULEUR_CERCLE.get(niveau)
        if couleur:
            label_cercle.setText("●")
            label_cercle.setStyleSheet(f"color: {couleur}; font-size: 14px;")
        else:
            label_cercle.setText("")
            label_cercle.setStyleSheet("")

    def changer_statut(self, id_tache, statut):
        if statut in self.wip_max:
            limite = self.wip_max[statut]
            if self.colonnes[statut].count() > limite:
                QMessageBox.warning(
                    self,
                    "Limite WIP atteinte",
                    f"La colonne « {STATUTS[statut]} » a déjà atteint sa limite de {limite} tâche(s).",
                )
                self.charger_taches()
                return
        try:
            modifier_statut_tache(id_tache, statut, self.id_utilisateur, self.role == Role.Admin)
            self.charger_taches()
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Le statut n'a pas pu être enregistré :\n{e}")
            QTimer.singleShot(0, self.charger_taches)

    def ouvrir_tache(self):
        if self.id_tache_selectionnee is None:
            QMessageBox.information(self, "Ouvrir", "Veuillez d'abord sélectionner une tâche.")
            return
        titre = self.info_nom.text()
        self.pile.append((self.id_tache_selectionnee, titre))
        self.id_tache_parente = self.id_tache_selectionnee
        self.charger_taches()

    def ouvrir_tache_double_clic(self, item):
        """Double-clic sur une tâche du Kanban : même effet que le bouton « Ouvrir tâche »."""
        self.afficher_tache(item)
        self.ouvrir_tache()

    def retour(self):
        if not self.pile:
            return
        self.pile.pop()
        self.id_tache_parente = self.pile[-1][0] if self.pile else None
        self.charger_taches()

    def mettre_a_jour_titre(self):
        chemin = " > ".join(titre for _, titre in self.pile)
        base = self.label_titre_projet.text().split(" > ")[0]
        self.label_titre_projet.setText(f"{base} > {chemin}" if chemin else base)
        self.bouton_retour.setVisible(bool(self.pile))

    def ouvrir_arborescence(self):
        if self.id_projet is None:
            return
        id_emp = self.id_utilisateur if self.role == Role.Employé else None
        lignes = chercher_arborescence_taches(self.id_projet, id_emp)

        dialogue = DialogArborescence(lignes, id_tache_courante=self.id_tache_parente, parent=self)
        dialogue.tache_choisi.connect(self.aller_vers_kanban_tache)

        pos_sous_bouton = self.bouton_arborescence.mapToGlobal(self.bouton_arborescence.rect().bottomLeft())
        dialogue.move(pos_sous_bouton)
        dialogue.show()

    def aller_vers_kanban_tache(self, id_tache_parente, pile):
        self.id_tache_parente = id_tache_parente
        self.pile = pile
        self.charger_taches()

    def effacer_autres_selections(self, colonne_active):
        for col in self.colonnes.values():
            if col is not colonne_active:
                col.clearSelection()
                col.setCurrentItem(None)

    def ouvrir_suivi_heures(self):
        if self.id_projet is None:
            return
        dialogue = DialogSuiviHeures(self.id_projet, parent=self)
        dialogue.exec()

    def ouvrir_commentaires(self):
        if self.id_tache_selectionnee is None:
            return
        dialog = DialogCommentaire(self.id_tache_selectionnee, self.info_nom.text(),
                                   self.id_utilisateur, self.role == Role.Admin, parent=self)
        dialog.exec()

    def supprimer_tache(self):
        if self.id_tache_selectionnee is None:
            QMessageBox.information(self, "Supprimer", "Veuillez d'abord sélectionner une tâche pour la supprimer.")
            return

        nom_tache = self.info_nom.text()
        a_sous_taches = tache_a_sous_taches(self.id_tache_selectionnee)

        message = f"Êtes-vous certains de vouloir suprimmer la tâche '{nom_tache}'?"
        if a_sous_taches:
            message = f"Êtes-vous certains de vouloir suprimmer la tâche '{nom_tache}' et ses sous-tâches?"

        reponse = QMessageBox.question(
            self,
            "Confirmer la suppression",
            message,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reponse != QMessageBox.StandardButton.Yes:
            return

        try:
            supprimer_tache_et_sous_tache(self.id_tache_selectionnee, self.id_utilisateur, self.role == Role.Admin)
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Impossible de supprimer la tâche :\n{e}")
            return

        self.charger_taches()

    def modifier_tache(self):
        if self.id_tache_selectionnee is None:
            QMessageBox.information(self, "Modifier", "Veuillez d'abord sélectionner une tâche.")
            return

        details = chercher_details_tache(self.id_tache_selectionnee)
        if details is not None and details["statut"] == "TERMINEE":
            QMessageBox.warning(self, "Modifier", "Une tâche terminée ne peut pas être modifiée.")
            return

        self.window_modifier_tache = WindowCreationTache(
            self.id_projet,
            self.id_utilisateur,
            self.role,
            self.id_tache_parente,
            id_tache=self.id_tache_selectionnee,
        )
        self.window_modifier_tache.tache_creee.connect(self.charger_taches)
        self.window_modifier_tache.show()
