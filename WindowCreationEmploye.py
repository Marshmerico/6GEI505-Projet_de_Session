from PyQt6.QtCore import Qt, QSize
from PyQt6.QtWidgets import(
    QApplication,
    QGridLayout,
    QLabel,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QWidget,
    QVBoxLayout)

class WindowCreationEmploye(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Création d'employé")
        self.setFixedSize(QSize(400, 150))

        titre = QLabel("Création d'employé")
        titre.setAlignment(Qt.AlignmentFlag.AlignCenter)


        label_nom = QLabel("Nom :")
        label_nom.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignCenter)

        label_role = QLabel("Role :")
        label_role.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignCenter)

        label_mdp = QLabel("Mot de passe :")
        label_mdp.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignCenter)


        self.champ_nom = QLineEdit()
        self.champ_role = QLineEdit()
        self.champ_mdp = QLineEdit()


        grille = QGridLayout()

        grille.addWidget(label_nom, 0, 0)
        grille.addWidget(self.champ_nom, 0, 1)

        grille.addWidget(label_role, 1, 0)
        grille.addWidget(self.champ_role, 1, 1)

        grille.addWidget(label_mdp, 2, 0)
        grille.addWidget(self.champ_mdp, 2, 1)

        
        self.bouton_creer = QPushButton("Créer")
        self.bouton_annuler = QPushButton("Annuler")

        boutons = QHBoxLayout()
        boutons.addWidget(self.bouton_creer)
        boutons.addWidget(self.bouton_annuler)


        layout = QVBoxLayout()
        layout.addWidget(titre)
        layout.addLayout(grille)
        layout.addLayout(boutons)
        self.setLayout(layout)
