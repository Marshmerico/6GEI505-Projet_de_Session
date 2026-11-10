from PyQt6.QtWidgets import (
    QApplication,
    QLineEdit,
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFormLayout,
    QComboBox,
    QHBoxLayout,
    QMessageBox,
    QTextEdit
)

from PyQt6.QtCore import Qt
import sys

class WindowCreationProjet(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Création d'un projet")
        self.setFixedSize(400, 380)

        disposition = QVBoxLayout(self)

        titre = QLabel("Création d'un projet")
        titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        titre.setFixedHeight(50)
        disposition.addWidget(titre)

        formulaire = QFormLayout()
        self.NomEdit = QLineEdit()
        self.DescriptionEdit = QTextEdit()
        self.ModeleEdit = QComboBox()
        self.ModeleEdit.addItems(["Aucun","Modèle1", "Modèle2", "Modèle3"])
        self.ChoixGestionnaire = QComboBox()
        self.ChoixGestionnaire.addItems(["Gestionnaire1", "Gestionnaire2", "Gestionnaire3"])
        self.boutonAjouterGestionnaire = QPushButton("+")
        self.boutonAjouterGestionnaire.setFixedWidth(30)

        ligneGestionnaire = QHBoxLayout()
        ligneGestionnaire.addWidget(self.ChoixGestionnaire)
        ligneGestionnaire.addWidget(self.boutonAjouterGestionnaire)

        
        formulaire.addRow("Nom:", self.NomEdit)
        formulaire.addRow("Description:", self.DescriptionEdit)
        formulaire.addRow("Modèle:", self.ModeleEdit)           
        formulaire.addRow("Gestionnaire:", ligneGestionnaire)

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
        modele = self.ModeleEdit.currentText()
        gestionnaire = self.ChoixGestionnaire.currentText()

        if not nom or not description:
            QMessageBox.warning(self, "Erreur", "Veuillez remplir tous les champs.")
            return

        # Ici, vous pouvez ajouter le code pour enregistrer le projet dans la base de données ou effectuer d'autres actions nécessaires.

        QMessageBox.information(self, "Succès", f"Le projet '{nom}' a été créé avec succès.")
        self.close()
        

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = WindowCreationProjet()
    window.show()
    sys.exit(app.exec())