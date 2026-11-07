from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QPushButton,
    QHBoxLayout,
    QHeaderView,
)
from datetime import date, timedelta
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
import sys
class WindowFeuilledeTemps(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Feuille de temps (employé)")
        self.resize(1000, 500)

        contenu = QWidget()
        self.setCentralWidget(contenu)

        disposition = QVBoxLayout(contenu)
        rangeeDuHaut = QHBoxLayout()
        rangeeDuHaut.addWidget(QPushButton("Accueil"))
        rangeeDuHaut.addWidget(QPushButton("Employé"))
        rangeeDuHaut.addWidget(QPushButton("Feuille de temps"))
        rangeeDuHaut.addWidget(QPushButton("Déconnexion"))

        rangeeDuHaut.addStretch()       
        rangeeDuHaut.addWidget(QLabel("< Nom Utilisateur > ( <Role>)"))
        disposition.addLayout(rangeeDuHaut)

        #date
        disposition.addSpacing(10)
        today = date.today()
        start_of_week = today - timedelta(days=today.weekday())
        end_of_week = start_of_week + timedelta(days=6)
        self.semaine = QLabel(f"Semaine du {start_of_week.strftime('%d/%m/%Y')} au {end_of_week.strftime('%d/%m/%Y')}")
        rangeeSemaine = QHBoxLayout()
        rangeeSemaine.setContentsMargins(0, 0, 90, 0)
        rangeeSemaine.addStretch()
        rangeeSemaine.addWidget(self.semaine)
        disposition.addLayout(rangeeSemaine)
        
        #tableau
        tableau = QTableWidget(1, 7)
        tableau.setHorizontalHeaderLabels(["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"])
        tableau.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        tableau.setRowHeight(0, 150)
        tableau.setFixedHeight(180)

        #fleche
        rangeeDuTableau = QHBoxLayout()
        rangeeDuTableau.addWidget(QPushButton("←"))
        rangeeDuTableau.addWidget(tableau, 1)
        rangeeDuTableau.addWidget(QPushButton("→"))
        
        disposition.addLayout(rangeeDuTableau)
        #boutons dajout
        rangeeDuBas = QHBoxLayout()
        rangeeDuBas.setContentsMargins(0, 0, 90, 0)
        rangeeDuBas.addStretch()
        rangeeDuBas.addWidget(QPushButton("Supprimer"))
        rangeeDuBas.addWidget(QPushButton("Modifier"))
        rangeeDuBas.addWidget(QPushButton("Ajouter"))
        disposition.addLayout(rangeeDuBas)

        disposition.addStretch()

app = QApplication(sys.argv)


window = WindowFeuilledeTemps()
window.show()

sys.exit(app.exec())