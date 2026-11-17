from PyQt6.QtWidgets import (
    QApplication,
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
from database import chercher_employes_actifs, creer_tache_assignee
from role import Role
import sys

class WindowCreationTache(QWidget):
    tache_creee = pyqtSignal()
    def __init__(self, id_projet, id_utilisateur, role):

        super().__init__()

        self.id_projet = id_projet
        self.id_utilisateur = id_utilisateur
        self.role = role

        self.setWindowTitle("Création d'une tâche")
        self.setFixedSize(400, 420)

        disposition = QVBoxLayout(self)

        titre = QLabel("Création d'une tâche")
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
        self.DateDeDebutEdit.setMinimumDate(QDate.currentDate())     
        self.DateDeDebutEdit.setDate(QDate.currentDate())
        self.DateDeFinEdit = QDateEdit()
        self.DateDeFinEdit.setCalendarPopup(True) 
        self.DateDeFinEdit.setMinimumDate(QDate.currentDate())      
        self.DateDeFinEdit.setDate(QDate.currentDate())
        self.tous_les_employes = chercher_employes_actifs()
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
        self.boutonCreer = QPushButton("Créer")
        self.boutonCreer.clicked.connect(self.creer)


        boutons = QHBoxLayout()
        boutons.addWidget(boutonAnnuler)
        boutons.addWidget(self.boutonCreer)
        disposition.addLayout(boutons)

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
        if not ids_employes:
            QMessageBox.warning(self, "Erreur", "Veuillez choisir au moins un employé.")
            return
        if date_fin < date_debut  :
            QMessageBox.warning(self, "Erreur", "La date de fin doit être après la date de début.")
            return

        try:
            creer_tache_assignee(
                self.id_utilisateur, self.role == Role.Admin, self.id_projet,
                nom, description, heures,
                date_debut.toPyDate(), date_fin.toPyDate(), ids_employes
            )
        except ValueError as e:
            QMessageBox.warning(self, "Erreur", str(e))
            return
        except Exception as e:
            QMessageBox.critical(self, "Erreur", str(e))          # À COMPLÉTER : un QMessageBox.critical qui affiche str(e)
            return

        QMessageBox.information(self, "Succès", f"La tâche '{nom}' a été créée.")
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

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = WindowCreationTache(1,1, Role.Admin)
    window.show()
    sys.exit(app.exec())