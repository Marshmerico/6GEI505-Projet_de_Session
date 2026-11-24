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
)
from PyQt6.QtCore import QDate, Qt, pyqtSignal

from role import Role
from statuts import STATUTS_PROJET
from database import chercher_list_gestionnaires, inserer_projer_avec_gestionnaires, ProjetExistantError, chercher_projet, modifier_projet, chercher_list_modeles



class WindowCreationProjet(QWidget):
    projet_cree = pyqtSignal()
    def __init__(self, id_projet = None, id_utilisateur = None, role = None):
        super().__init__()

        self.id_projet = id_projet
        self.id_utilisateur = id_utilisateur
        self.role = role
        self.setWindowTitle("Création d'un projet")
        self.setFixedSize(400, 605)

        disposition = QVBoxLayout(self)

        titre = QLabel("Création d'un projet")
        titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        titre.setFixedHeight(50)
        disposition.addWidget(titre)

        self.formulaire = QFormLayout()
        self.CodeEdit = QLineEdit()
        self.CodeEdit.setPlaceholderText("ex. LAG-001")
        self.CodeEdit.setMaxLength(20)
        self.NomEdit = QLineEdit()
        self.DescriptionEdit = QTextEdit()
        self.BudgetEdit = QDoubleSpinBox()
        self.BudgetEdit.setSuffix(" h")
        self.BudgetEdit.setMaximum(100000)
        self.BudgetEdit.setDecimals(2)
        self.ModeleEdit = QComboBox()
        self.ModeleEdit.addItem("Aucun", None)
        for id_modele, nom_modele in chercher_list_modeles():
            self.ModeleEdit.addItem(nom_modele,id_modele)   

        self.tous_les_gestionnaires = chercher_list_gestionnaires()

        self.list_combobox_gestionnaire = []

        self.ChoixGestionnaire = QComboBox()
        self.remplir_combobox(self.ChoixGestionnaire)
        self.ChoixGestionnaire.currentIndexChanged.connect(self.mettre_a_jour_tous_les_combobox)
        self.list_combobox_gestionnaire.append(self.ChoixGestionnaire)

        self.boutonAjouterGestionnaire = QPushButton("+ Ajouter un gestionnaire")
        self.boutonAjouterGestionnaire.clicked.connect(self.ajouter_champ_gestionnaire)

        self.dateDeDebut = QDateEdit()
        self.dateDeDebut.setCalendarPopup(True)
        self.dateDeDebut.setMinimumDate(QDate.currentDate())
        self.dateDeDebut.setDate(QDate.currentDate())
        self.dateDeFin = QDateEdit()
        self.dateDeFin.setCalendarPopup(True)
        self.dateDeFin.setMinimumDate(QDate.currentDate())
        self.dateDeFin.setDate(QDate.currentDate())

        self.layoutGestionnaires = QVBoxLayout()
        self.layoutGestionnaires.addWidget(self.ChoixGestionnaire)
        
        self.formulaire.addRow("Code :", self.CodeEdit)
        self.formulaire.addRow("Nom :", self.NomEdit)
        self.formulaire.addRow("Description :", self.DescriptionEdit)
        self.formulaire.addRow("Budget d'heures :", self.BudgetEdit)
        self.StatutEdit = QComboBox()
        for code_statut, libelle in STATUTS_PROJET.items():
            self.StatutEdit.addItem(libelle, code_statut)
        self.formulaire.addRow("État :", self.StatutEdit)
        self.formulaire.addRow("Modèle :", self.ModeleEdit)           
        self.formulaire.addRow("Date de début : ", self.dateDeDebut)
        self.formulaire.addRow("Date de fin : ", self.dateDeFin)
        self.formulaire.addRow("Gestionnaire :", self.layoutGestionnaires)
        ligneBoutonAjout = QHBoxLayout()
        ligneBoutonAjout.addStretch()
        ligneBoutonAjout.addWidget(self.boutonAjouterGestionnaire)
        self.formulaire.addRow("", ligneBoutonAjout)
        
        disposition.addLayout(self.formulaire)
        
        boutonAnnuler = QPushButton("Annuler")
        boutonAnnuler.clicked.connect(self.close)
        self.boutonCreer = QPushButton("Créer")
        self.boutonCreer.clicked.connect(self.creer)


        boutons = QHBoxLayout()
        boutons.addWidget(boutonAnnuler)
        boutons.addWidget(self.boutonCreer)
        disposition.addLayout(boutons)

        if self.id_projet is not None:
            self.setWindowTitle("Modification d'un projet")
            titre.setText("Modification d'un projet")
            self.boutonCreer.setText("Enregistrer")
            self.ModeleEdit.setEnabled(False)

            projet = chercher_projet(self.id_projet)
            if projet is None:
                QMessageBox.warning(self, "Erreur", "Projet introuvable.")
                self.boutonCreer.setEnabled(False)
                return

            self.CodeEdit.setText(projet["code"] or "")
            self.NomEdit.setText(projet["nom"])
            self.DescriptionEdit.setPlainText(projet["description"] or "")
            self.BudgetEdit.setValue(float(projet["budget_heures"] or 0))
            index_statut = self.StatutEdit.findData(projet["statut"])
            if index_statut != -1:
                self.StatutEdit.setCurrentIndex(index_statut)

            self.dateDeDebut.setMinimumDate(QDate(1752, 9, 14))
            self.dateDeFin.setMinimumDate(QDate(1752, 9, 14))

            if projet["date_debut"]:
                self.dateDeDebut.setDate(projet["date_debut"])
            if projet["date_fin"]:
                self.dateDeFin.setDate(projet["date_fin"])

            for position, id_g in enumerate(projet["ids_gestionnaires"]):
                if position > 0:
                    self.ajouter_champ_gestionnaire()

                combo = self.list_combobox_gestionnaire[position]
                for index in range(combo.count()):
                    gestionnaire = combo.itemData(index)
                    if gestionnaire and gestionnaire[0] == id_g:
                        combo.setCurrentIndex(index)
                        break

    def remplir_combobox(self, combo_box:QComboBox, exclusions=None):
        if exclusions is None:
            exclusions = []

        combo_box.clear()
        combo_box.addItem("Aucun", None)

        for employe in self.tous_les_gestionnaires:
            prenom, nom = employe[1], employe[2]
            nom_complet = f"{prenom} {nom}"

            if nom_complet not in exclusions:
                combo_box.addItem(nom_complet, employe)

    def ajouter_champ_gestionnaire(self):
        nouveau_combo = QComboBox()

        deja_selectionnes = [
            combo.currentText() for combo in self.list_combobox_gestionnaire
            if combo.currentText() != "Aucun"
        ]

        self.remplir_combobox(nouveau_combo, exclusions=deja_selectionnes)
        nouveau_combo.currentIndexChanged.connect(self.mettre_a_jour_tous_les_combobox)

        self.list_combobox_gestionnaire.append(nouveau_combo)

        self.layoutGestionnaires.addWidget(nouveau_combo)
        self.setFixedSize(self.width(), self.height() + 40)

    def mettre_a_jour_tous_les_combobox(self):
        selectionnes_actuels = [
            combo.currentText() for combo in self.list_combobox_gestionnaire 
            if combo.currentText() != "Aucun"
        ]

        for combo in self.list_combobox_gestionnaire:
            texte_actuel = combo.currentText()
            
            autres_selectionnes = [s for s in selectionnes_actuels if s != texte_actuel]
            
            combo.blockSignals(True)
            self.remplir_combobox(combo, exclusions=autres_selectionnes)
            
            index = combo.findText(texte_actuel)
            if index != -1:
                combo.setCurrentIndex(index)
            else:
                combo.setCurrentIndex(0) 
            combo.blockSignals(False)

    def creer(self):
        code = self.CodeEdit.text().strip()
        nom = self.NomEdit.text().strip()
        description = self.DescriptionEdit.toPlainText().strip()
        budget = self.BudgetEdit.value()
        statut_projet = self.StatutEdit.currentData()
        id_modele = self.ModeleEdit.currentData()

        if not nom or not description:
            QMessageBox.warning(self, "Erreur", "Veuillez remplir tous les champs obligatoires.")
            return

        date_debut = self.dateDeDebut.date()
        date_fin = self.dateDeFin.date()
        if date_fin < date_debut:
            QMessageBox.warning(self, "Erreur", "La date de fin doit être après la date de début.")
            return

        gestionnaires_choisis = []
        for combo in self.list_combobox_gestionnaire:
            employe = combo.currentData()
            if employe is not None and employe not in gestionnaires_choisis:
                gestionnaires_choisis.append(employe)

        if not gestionnaires_choisis:
            QMessageBox.warning(self, "Erreur", "Veuillez choisir au moins un gestionnaire.")
            return

        try:
            if self.id_projet is None:
                inserer_projer_avec_gestionnaires(
                    nom, description, id_modele,
                    date_debut.toPyDate(), date_fin.toPyDate(),
                    gestionnaires_choisis,
                    code=code, budget_heures=budget, statut_projet=statut_projet
                )
            else:
                modifier_projet(
                    self.id_projet, nom, description,
                    date_debut.toPyDate(), date_fin.toPyDate(),
                    gestionnaires_choisis,
                    self.id_utilisateur, self.role == Role.Admin,
                    code=code, budget_heures=budget, statut_projet=statut_projet
                )
        except ProjetExistantError:
            QMessageBox.warning(self, "Erreur", f"Un projet utilise déjà ce nom ('{nom}') ou ce code ('{code.upper()}').")
            return
        except ValueError as e:
            QMessageBox.warning(self, "Erreur", str(e))
            return
        except Exception as e:
            QMessageBox.critical(self, "Erreur base de données", str(e))
            return

        action = "créé" if self.id_projet is None else "modifié"
        QMessageBox.information(self, "Succès",
            f"Le projet '{nom}' a été {action} avec {len(gestionnaires_choisis)} gestionnaire(s).")
        self.projet_cree.emit()
        self.close()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            self.boutonCreer.click()
        else:
            super().keyPressEvent(event)
