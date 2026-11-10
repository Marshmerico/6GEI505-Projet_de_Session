from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QLineEdit,
    QPushButton,
    QLabel,
    QHBoxLayout,
    QVBoxLayout,
    QFormLayout)

from PyQt6.QtCore import Qt
import sys

class windowCreationTache(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Création de tâche")
        self.setFixedSize(450 ,300)

        disposition = QVBoxLayout(self)

        titre = QLabel("Création de tâche:")
        titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        disposition.addWidget(titre)

        disposition.addStretch()

        formulaire = QFormLayout()
        formulaire.addRow("Nom:", QLineEdit())
        formulaire.addRow("Description:", QLineEdit())
        formulaire.addRow("Temps estimé:", QLineEdit())
        formulaire.addRow("Temps réel:", QLineEdit())
        formulaire.addRow("Date limite:", QLineEdit())
        formulaire.addRow("Personne assignée:", QLineEdit())
        disposition.addLayout(formulaire)

        disposition.addStretch()

        btn_annuler = QPushButton("Annuler")
        btn_annuler.clicked.connect(self.close)
        btn_creer = QPushButton("Créer")
        btn_creer.clicked.connect(self.close)

        boutons = QHBoxLayout()
        boutons.addWidget(btn_annuler)
        boutons.addStretch()
        boutons.addWidget(btn_creer)
        disposition.addLayout(boutons)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = windowCreationTache()
    window.show()
    sys.exit(app.exec())