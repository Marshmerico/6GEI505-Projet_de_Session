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

from PyQt6.QtCore import Qt,QDate
import sys

class WindowCreationTache(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Création d'une tache")
        self.setFixedSize(400, 420)

        disposition = QVBoxLayout(self)

        titre = QLabel("Création d'une tache")
        titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        titre.setFixedHeight(50)
        disposition.addWidget(titre)

        formulaire = QFormLayout()
        self.NomEdit = QLineEdit()
        self.DescriptionEdit = QTextEdit()
        self.TempsPrevuEdit = QDoubleSpinBox()
        self.TempsPrevuEdit.setSuffix(" h")
        self.TempsPrevuEdit.setMaximum(1000)
        self.DateMaximaleEdit = QDateEdit()
        self.DateMaximaleEdit.setCalendarPopup(True)       
        self.DateMaximaleEdit.setDate(QDate.currentDate())
        self.PersonneAssocieeEdit = QComboBox()
        self.PersonneAssocieeEdit.addItems(["Employé1", "Employé2", "Employé3"])
        self.boutonAjouterPersonneAssociee = QPushButton("+")
        self.boutonAjouterPersonneAssociee.setFixedWidth(30)

        lignePersonne = QHBoxLayout()
        lignePersonne.addWidget(self.PersonneAssocieeEdit)
        lignePersonne.addWidget(self.boutonAjouterPersonneAssociee)

        
        formulaire.addRow("Nom:", self.NomEdit)
        formulaire.addRow("Description:", self.DescriptionEdit)
        formulaire.addRow("Temps prévu:", self.TempsPrevuEdit)
        formulaire.addRow("Date maximale:", self.DateMaximaleEdit)
        formulaire.addRow("Personne associée:", lignePersonne)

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
        nom = self.NomEdit.text()
        description = self.DescriptionEdit.toPlainText()
        temps_prevu = self.TempsPrevuEdit.value()
        date_maximale = self.DateMaximaleEdit.date()
        personne_associee = self.PersonneAssocieeEdit.currentText()

        if not nom or not description:
            QMessageBox.warning(self, "Erreur", "Veuillez remplir tous les champs.")
            return


        QMessageBox.information(self, "Succès", f"La tache '{nom}' a été créée avec succès.")
        self.close()
        

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = WindowCreationTache()
    window.show()
    sys.exit(app.exec())