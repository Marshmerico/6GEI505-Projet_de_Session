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
        self.PersonneAssocieeEdit = QComboBox()
        self.PersonneAssocieeEdit.addItems(["Employé1", "Employé2", "Employé3"])
        self.boutonAjouterPersonneAssociee = QPushButton("+")
        self.boutonAjouterPersonneAssociee.setFixedWidth(30)
        

        lignePersonne = QHBoxLayout()
        lignePersonne.addWidget(self.PersonneAssocieeEdit)
        lignePersonne.addWidget(self.boutonAjouterPersonneAssociee)

        
        formulaire.addRow("Nom :", self.NomEdit)
        formulaire.addRow("Description :", self.DescriptionEdit)
        formulaire.addRow("Heures prévues :", self.HeuresPrevuEdit)
        formulaire.addRow("Date de début :", self.DateDeDebutEdit)
        formulaire.addRow("Date de fin :", self.DateDeFinEdit)
        formulaire.addRow("Employé assigné :", lignePersonne)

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
        temps_prevu = self.HeuresPrevuEdit.value()
        date_maximale = self.DateDeFinEdit.date()
        personne_associee = self.PersonneAssocieeEdit.currentText()

        if not nom or not description:
            QMessageBox.warning(self, "Erreur", "Veuillez remplir tous les champs.")
            return


        QMessageBox.information(self, "Succès", f"La tâche '{nom}' a été créée avec succès.")
        self.close()
        

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = WindowCreationTache()
    window.show()
    sys.exit(app.exec())