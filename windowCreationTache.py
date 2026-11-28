from PyQt6.QtWidgets import (
    QDateEdit,
    QLineEdit,
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFormLayout,
    QComboBox,
    QHBoxLayout,
    QMessageBox,
    QTextEdit,
    QDoubleSpinBox,
    QDateEdit,
)
from PyQt6.QtCore import Qt, QDate, pyqtSignal
from database import chercher_employes_actifs, creer_tache_assignee, chercher_details_tache, modifier_tache_assignee, chercher_projet
from role import Role

class WindowCreationTache(QWidget):
    tache_creee = pyqtSignal()
    def __init__(self, id_projet, id_utilisateur, role, id_tache_parente = None, id_tache=None):

        super().__init__()

        self.id_projet = id_projet
        self.id_utilisateur = id_utilisateur
        self.role = role
        self.id_tache_parente = id_tache_parente
        self.id_tache = id_tache
        self.mode_modification = id_tache is not None

        tache_info = None
        if self.mode_modification:
            tache_info = chercher_details_tache(self.id_tache)
            texte = "Modification d'une tâche"
        else:
            texte = "Création d'une sous-tâche" if id_tache_parente else "Création d'une tâche"
        
        self.setWindowTitle(texte)
        self.setFixedSize(400, 520)

        disposition = QVBoxLayout(self)

        titre = QLabel(texte)
        titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        titre.setFixedHeight(50)
        disposition.addWidget(titre)

        formulaire = QFormLayout()
        self.NomEdit = QLineEdit()
        self.DescriptionEdit = QTextEdit()
        self.HeuresPrevuEdit = QDoubleSpinBox()
        self.HeuresPrevuEdit.setSuffix(" h")
        self.HeuresPrevuEdit.setMaximum(1000)
        self.DateDeDebutEdit = QDateEdit()
        self.DateDeDebutEdit.setCalendarPopup(True)       
        self.DateDeDebutEdit.setDate(QDate.currentDate())
        self.DateDeFinEdit = QDateEdit()
        self.DateDeFinEdit.setCalendarPopup(True)      
        self.DateDeFinEdit.setDate(QDate.currentDate())

        if not self.mode_modification:
            min_date_debut = QDate.currentDate()
            max_date_fin = None

            if id_tache_parente is not None:
                parent_info = chercher_details_tache(id_tache_parente)
                if parent_info:
                    if parent_info["date_debut"]:
                        date_parent_debut = parent_info["date_debut"]
                        q_parent_debut = QDate(date_parent_debut.year, date_parent_debut.month, date_parent_debut.day)
                        if q_parent_debut > min_date_debut:
                            min_date_debut = q_parent_debut
                    if parent_info["date_fin"]:
                        date_parent_fin = parent_info["date_fin"]
                        max_date_fin = QDate(date_parent_fin.year, date_parent_fin.month, date_parent_fin.day)
            else:
                projet_info = chercher_projet(id_projet)
                if projet_info and projet_info["date_fin"]:
                    date_proj_fin = projet_info["date_fin"]
                    max_date_fin = QDate(date_proj_fin.year, date_proj_fin.month, date_proj_fin.day)

            self.DateDeDebutEdit.setMinimumDate(min_date_debut)
            self.DateDeFinEdit.setMinimumDate(min_date_debut)

            if max_date_fin is not None and max_date_fin >= min_date_debut:
                self.DateDeDebutEdit.setMaximumDate(max_date_fin)
                self.DateDeFinEdit.setMaximumDate(max_date_fin)

            self.DateDeDebutEdit.setDate(min_date_debut)
            date_fin_defaut = max_date_fin if (max_date_fin is not None and max_date_fin >= min_date_debut) else min_date_debut
            self.DateDeFinEdit.setDate(date_fin_defaut)

        self.tous_les_employes = chercher_employes_actifs()

        if self.id_tache_parente is not None: 
            parent = chercher_details_tache(self.id_tache_parente)
            ids_autorises = set(parent["ids_employes"]) if parent else set()
            self.tous_les_employes = [
                employe for employe in self.tous_les_employes
                if employe[0] in ids_autorises
            ]
        self.list_combobox_employe = []
        self.layoutEmployes = QVBoxLayout()
        self.ajouter_champ_employe()            # le premier menu

        self.boutonAjouterEmploye = QPushButton("+ Ajouter un employé")
        self.boutonAjouterEmploye.clicked.connect(self.ajouter_champ_employe)

        formulaire.addRow("Nom :", self.NomEdit)
        formulaire.addRow("Description :", self.DescriptionEdit)
        formulaire.addRow("Heures prévues :", self.HeuresPrevuEdit)
        formulaire.addRow("Date de début :", self.DateDeDebutEdit)
        formulaire.addRow("Date de fin :", self.DateDeFinEdit)
        formulaire.addRow("Employés assignés :", self.layoutEmployes)
        ligneBoutonAjout = QHBoxLayout()
        ligneBoutonAjout.addStretch()
        ligneBoutonAjout.addWidget(self.boutonAjouterEmploye)
        formulaire.addRow("", ligneBoutonAjout)

        disposition.addLayout(formulaire)
        

        boutonAnnuler = QPushButton("Annuler")
        boutonAnnuler.clicked.connect(self.close)
        texte_bouton_valider = "Enregistrer" if self.mode_modification else "Créer"
        self.boutonCreer = QPushButton(texte_bouton_valider)
        self.boutonCreer.clicked.connect(self.creer)


        boutons = QHBoxLayout()
        boutons.addWidget(boutonAnnuler)
        boutons.addWidget(self.boutonCreer)
        disposition.addLayout(boutons)

        if self.mode_modification and tache_info is not None:
            self.remplir_avec_tache(tache_info)

    def creer(self):
        nom = self.NomEdit.text().strip()
        description = self.DescriptionEdit.toPlainText().strip()
        heures = self.HeuresPrevuEdit.value()
        date_debut = self.DateDeDebutEdit.date()
        date_fin = self.DateDeFinEdit.date()
        ids_employes = [c.currentData() for c in self.list_combobox_employe
            if c.currentData() is not None]

        if not nom:
            QMessageBox.warning(self, "Erreur", "Veuillez entrer le nom de la tâche.")
            return
        if heures <= 0:
            QMessageBox.warning(self, "Erreur", "Les heures prévues doivent être supérieures à 0.")
            return
        if not ids_employes:
            QMessageBox.warning(self, "Erreur", "Veuillez choisir au moins un employé.")
            return
        if date_fin < date_debut  :
            QMessageBox.warning(self, "Erreur", "La date de fin doit être après la date de début.")
            return

        try:
            resultat = None
            if self.mode_modification:
                resultat = modifier_tache_assignee(
                    self.id_utilisateur,
                    self.role == Role.Admin,
                    self.id_tache,
                    nom,
                    description,
                    heures,
                    date_debut.toPyDate(),
                    date_fin.toPyDate(),
                    ids_employes,
                )
            else:
                creer_tache_assignee(
                    self.id_utilisateur, self.role == Role.Admin, self.id_projet,
                    nom, description, heures,
                    date_debut.toPyDate(), date_fin.toPyDate(), ids_employes,
                    id_tache_parente=self.id_tache_parente
                )
        except ValueError as e:
            QMessageBox.warning(self, "Erreur", str(e))
            return
        except Exception as e:
            QMessageBox.critical(self, "Erreur", str(e))          # À COMPLÉTER : un QMessageBox.critical qui affiche str(e)
            return

        if self.mode_modification:
            QMessageBox.information(self, "Succès", f"La tâche '{nom}' a été modifiée.")
            if resultat and resultat["sous_taches"]:
                nb_taches = len(resultat["sous_taches"])
                selon_tache = "de la sous-tâche" if nb_taches == 1 else "des sous-tâches"
                liste_str = ", ".join(resultat["sous_taches"])

                if resultat["debut"] and resultat["fin"]:
                    type_date = "de début et de fin"
                    art_date = "les dates"
                    verbe_auto = "Les dates vont"
                elif resultat["debut"]:
                    type_date = "de début"
                    art_date = "la date"
                    verbe_auto = "La date va"
                else:
                    type_date = "de fin"
                    art_date = "la date"
                    verbe_auto = "La date va"

                msg = (
                    f"En modifiant la date {type_date} de '{nom}' {art_date} {selon_tache} "
                    f"suivantes : {liste_str} ne concorde plus, {verbe_auto} se changer automatiquement."
                )
                QMessageBox.information(self, "Mise à jour des sous-tâches", msg)
        else:
            texte_creation_reussi = "La sous-tâche" if self.id_tache_parente else "La tâche"
            QMessageBox.information(self, "Succès", f"{texte_creation_reussi} '{nom}' a été créée.")

        self.tache_creee.emit()
        self.close()

    def remplir_combobox(self, combo_box, exclusions=None):
        if exclusions is None:
            exclusions = []
        combo_box.clear()
        combo_box.addItem("Aucun", None)
        for id_employe, prenom, nom in self.tous_les_employes:
            nom_complet = f"{prenom} {nom}"
            if nom_complet not in exclusions:
                combo_box.addItem(nom_complet, id_employe)

    def ajouter_champ_employe(self):
        nouveau_combo = QComboBox()
        deja_selectionnes = [c.currentText() for c in self.list_combobox_employe
                             if c.currentText() != "Aucun"]
        self.remplir_combobox(nouveau_combo, exclusions=deja_selectionnes)
        nouveau_combo.currentIndexChanged.connect(self.mettre_a_jour_tous_les_combobox)
        self.list_combobox_employe.append(nouveau_combo)
        self.layoutEmployes.addWidget(nouveau_combo)
        if len(self.list_combobox_employe) > 1:          # pas pour le premier menu
            self.setFixedSize(self.width(), self.height() + 40)

    def mettre_a_jour_tous_les_combobox(self):
        selectionnes = [c.currentText() for c in self.list_combobox_employe
                        if c.currentText() != "Aucun"]
        for combo in self.list_combobox_employe:
            texte_actuel = combo.currentText()
            autres = [s for s in selectionnes if s != texte_actuel]
            combo.blockSignals(True)
            self.remplir_combobox(combo, exclusions=autres)
            index = combo.findText(texte_actuel)
            combo.setCurrentIndex(index if index != -1 else 0)
            combo.blockSignals(False)
            
    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.boutonCreer.click()
        else:
            super().keyPressEvent(event)

    def remplir_avec_tache(self, tache_info):
        self.NomEdit.setText(tache_info["titre"] or "")
        self.DescriptionEdit.setPlainText(tache_info["description"] or "")
        self.HeuresPrevuEdit.setValue(float(tache_info["heures_prevues"] or 0))

        if tache_info["date_debut"]:
            d_debut = tache_info["date_debut"]
            self.DateDeDebutEdit.setDate(QDate(d_debut.year, d_debut.month, d_debut.day))
        if tache_info["date_fin"]:
            d_fin = tache_info["date_fin"]
            self.DateDeFinEdit.setDate(QDate(d_fin.year, d_fin.month, d_fin.day))

        ids_employes = tache_info.get("ids_employes") or []
        if ids_employes:
            while len(self.list_combobox_employe) < len(ids_employes):
                self.ajouter_champ_employe()
            for combo, id_emp in zip(self.list_combobox_employe, ids_employes):
                idx = combo.findData(id_emp)
                if idx != -1:
                    combo.setCurrentIndex(idx)
            self.mettre_a_jour_tous_les_combobox()