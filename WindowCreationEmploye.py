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
)

from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
import sys

class WindowCreationEmploye(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Création d'un employé")
        self.setFixedSize(400, 300)

        disposition = QVBoxLayout(self)

        titre = QLabel("Création d'un employé")
        titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        titre.setFixedHeight(50)
        disposition.addWidget(titre)

        formulaire = QFormLayout()
        self.nomEdit = QLineEdit()
        self.prenomEdit = QLineEdit()

        self.role = QComboBox()
        self.role.addItems(["Employé", "Administateur","Gestionnaire"])

        self.motDePasseEdit = QLineEdit()
        self.motDePasseEdit.setEchoMode(QLineEdit.EchoMode.Password)

        formulaire.addRow("Nom:", self.nomEdit)
        formulaire.addRow("Prénom:", self.prenomEdit)
        formulaire.addRow("Rôle:", self.role)
        formulaire.addRow("Mot de passe:", self.motDePasseEdit)

        disposition.addLayout(formulaire)

        boutonAnnuler = QPushButton("Annuler")
        boutonAnnuler.clicked.connect(self.close)
        boutonCreer = QPushButton("Créer")

        boutons = QHBoxLayout()
        boutons.addWidget(boutonAnnuler)
        boutons.addWidget(boutonCreer)
        disposition.addLayout(boutons)

app = QApplication(sys.argv)
window = WindowCreationEmploye()
window.show()
sys.exit(app.exec())