from PyQt6.QtCore import Qt, QSize
from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QHBoxLayout,
    QVBoxLayout,
    QLineEdit,
    QPushButton,
)

class WindowAccueil(QWidget):
    def __init__(self, role = "EMPLOYE"):
        super().__init__()

        self.role = role.upper()

        if self.role == "EMPLOYE":
            self.setWindowTitle("Accueil (Employé)")
        else:
            self.setWindowTitle("Accueil (Admin/Gestionnaire)")

        self.setFixedSize(QSize(600, 350))

        self.bouton_accueil = QPushButton("Accueil")
        self.bouton_feuille = QPushButton("Feuille de temps")
        self.bouton_deconnexion = QPushButton("Déconnexion")

        self.bouton_accueil.setFixedSize(90,30)
        self.bouton_feuille.setFixedSize(120,30)
        self.bouton_deconnexion.setFixedSize(100,30)

        navigation = QHBoxLayout()
        navigation.setSpacing(2)

        navigation.addWidget(self.bouton_accueil)
        if self.role in ("GESTIONNAIRE" , "ADMIN"):
            self.bouton_employe = QPushButton("Employé")
            self.bouton_employe.setFixedSize(90,30)
            navigation.addWidget(self.bouton_employe)

        navigation.addWidget(self.bouton_feuille)
        navigation.addWidget(self.bouton_deconnexion)

        navigation.addStretch()


        self.label_utilisateur = QLabel("<Nom Utilisateur> (<Role>)")   #À CHANGER POUR AFFICHER LE VRAI NOM/RÔLE
        self.label_utilisateur.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        navigation.addWidget(self.label_utilisateur)


        label_recherche = QLabel("Recherche :")

        self.champ_recherche = QLineEdit()
        self.champ_recherche.setFixedSize(200, 30)

        recherche = QHBoxLayout()
        recherche.addStretch()
        recherche.addWidget(label_recherche)
        recherche.addWidget(self.champ_recherche)
        recherche.addSpacing(15)
        recherche.addStretch()

        
        label_projets = QLabel("Liste des projets")
        label_projets.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout = QVBoxLayout()
        layout.setContentsMargins(5,5, 5, 10)
        layout.setSpacing(0)
 

        layout.addLayout(navigation)
        layout.addSpacing(20)
        layout.addLayout(recherche)
        layout.addStretch(0)
        layout.addWidget(label_projets)

        layout.addStretch()

        if self.role in ("GESTIONNAIRE", "ADMIN"):
            self.bouton_creer_projet = QPushButton("Nouveau projet")
            self.bouton_creer_projet.setFixedSize(120,30)
            layout.addWidget(
                self.bouton_creer_projet,
                alignment = Qt.AlignmentFlag.AlignHCenter
            )



        self.setLayout(layout)