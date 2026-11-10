from PyQt6.QtWidgets import (
    QApplication,
    QLineEdit,
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QFormLayout,
    QHBoxLayout,
    QListWidget,
    QTextEdit,
    QComboBox
)
from PyQt6.QtCore import Qt
import sys


class windowCreationProjet(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Création de projet")
        self.setFixedSize(350, 275)
        
        disposition = QVBoxLayout(self)

        titre = QLabel("Création de projet")
        titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        disposition.addWidget(titre)

        disposition.addStretch()

        description = QTextEdit()
        description.setFixedHeight(75)

        formulaire = QFormLayout()
        formulaire.addRow("Nom:", QLineEdit())
        formulaire.addRow("Description:", description)
        disposition.addLayout(formulaire)

        disposition.addStretch()

        modele = QComboBox()
        modele.setPlaceholderText("Modèle")
        modele.setCurrentIndex(-1)

        gestionnaire = QComboBox()
        gestionnaire.setPlaceholderText("Gestionnaire")
        gestionnaire.setCurrentIndex(-1)

        btn_plus = QPushButton("+") #à voir pour la visibilité (admin seulement?)
        btn_plus.setStyleSheet("min-width: 30px; max-width: 30px;")
        
        ligne_modele = QHBoxLayout()
        ligne_modele.addSpacing(25)
        ligne_modele.addWidget(modele)
        ligne_modele.addStretch()
        disposition.addLayout(ligne_modele)

        ligne_gestionnaire = QHBoxLayout()
        ligne_gestionnaire.addSpacing(25)
        ligne_gestionnaire.addWidget(gestionnaire)
        ligne_gestionnaire.addWidget(btn_plus)
        ligne_gestionnaire.addStretch()
        disposition.addLayout(ligne_gestionnaire)

        disposition.addStretch()

        btn_annuler = QPushButton("Annuler")
        btn_annuler.clicked.connect(self.close)
        btn_creer = QPushButton("Créer")

        boutons = QHBoxLayout()
        boutons.addWidget(btn_annuler)
        boutons.addStretch()
        boutons.addWidget(btn_creer)
        disposition.addLayout(boutons)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = windowCreationProjet()
    window.show()
    sys.exit(app.exec())