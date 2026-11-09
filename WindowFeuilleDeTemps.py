from PyQt6.QtWidgets import (
    QApplication,
    QDialogButtonBox,
    QDoubleSpinBox,
    QInputDialog,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QTimeEdit,
    QWidget,
    QVBoxLayout,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QPushButton,
    QHBoxLayout,
    QHeaderView,
    QAbstractItemView,
    QDialog,
    QFormLayout,
    QDateEdit,
    QComboBox,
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
        self.start_of_week = today - timedelta(days=today.weekday()) #lundi
        self.semaine = QLabel()
        rangeeSemaine = QHBoxLayout()
        rangeeSemaine.setContentsMargins(0, 0, 90, 0)
        rangeeSemaine.addStretch()
        rangeeSemaine.addWidget(self.semaine)
        disposition.addLayout(rangeeSemaine)
        
        #tableau
        self.tableau = QTableWidget(1, 7)
        self.tableau.setHorizontalHeaderLabels(["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"])
        self.tableau.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.tableau.setRowHeight(0, 150)
        self.tableau.setFixedHeight(180)
        self.tableau.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        #fleche
        boutonPrecedent = QPushButton("<")
        boutonSuivant = QPushButton(">")
        boutonPrecedent.clicked.connect(lambda: self.changerSemaine(-1))
        boutonSuivant.clicked.connect(lambda: self.changerSemaine(1))

        rangeeDuTableau = QHBoxLayout()
        rangeeDuTableau.addWidget(boutonPrecedent)
        rangeeDuTableau.addWidget(self.tableau, 1)
        rangeeDuTableau.addWidget(boutonSuivant)
        disposition.addLayout(rangeeDuTableau)

        #boutons dajout
        rangeeDuBas = QHBoxLayout()
        rangeeDuBas.setContentsMargins(0, 0, 90, 0)
        rangeeDuBas.addStretch()
        rangeeDuBas.addWidget(QPushButton("Supprimer"))
        rangeeDuBas.addWidget(QPushButton("Modifier"))

        boutonAjouter = QPushButton("Ajouter")
        boutonAjouter.clicked.connect(self.ajouterHeure)
        rangeeDuBas.addWidget(boutonAjouter)

        disposition.addLayout(rangeeDuBas)
        disposition.addStretch()

        self.saisirParDate = {}
        self.afficherSemaine()

    def changerSemaine(self,sens):
        self.start_of_week += timedelta(weeks=sens)
        self.afficherSemaine()

    def afficherSemaine(self):
        end_of_week = self.start_of_week + timedelta(days=6)
        self.semaine.setText(f"Semaine du {self.start_of_week.strftime('%d/%m/%Y')} au {end_of_week.strftime('%d/%m/%Y')}")

        for i in range(7):
            jour = self.start_of_week + timedelta(days=i)
            saisie = self.saisirParDate.get(jour, [])
            ligne = []
            for debut, fin, projet in saisie:
                ligne.append(f"{debut.strftime('%H:%M')} - {fin.strftime('%H:%M')} ({projet})")
            self.tableau.setItem(0, i, QTableWidgetItem("\n".join(ligne)))
    def ajouterHeure(self):

        fenetre = QDialog(self)
        fenetre.setWindowTitle("Ajouter du temps")
        feuilleTemps = QFormLayout(fenetre)

        #date
        enterDate = QDateEdit()
        enterDate.setCalendarPopup(True)
        enterDate.setDisplayFormat("yyyy-MM-dd")
        enterDate.setDate(self.start_of_week)

        #heure
        enterHeureDebut = QTimeEdit()
        enterHeureDebut.setDisplayFormat("HH:mm")

        enterHeureFin = QTimeEdit()
        enterHeureFin.setDisplayFormat("HH:mm")

        enterProjet = QComboBox()
        enterProjet.addItems(["A", "B", "C", "D"])  

        feuilleTemps.addRow("Date:", enterDate)
        feuilleTemps.addRow("Heure de début:", enterHeureDebut)
        feuilleTemps.addRow("Heure de fin:", enterHeureFin)
        feuilleTemps.addRow("Projet:", enterProjet)

        boutonAnnuler = QPushButton("Annuler")
        boutonAnnuler.clicked.connect(fenetre.reject)
        feuilleTemps.addRow(boutonAnnuler)
        boutonAjouter = QPushButton("Ajouter")
        boutonAjouter.clicked.connect(fenetre.accept)
        feuilleTemps.addRow(boutonAjouter)
        
        if fenetre.exec() == QDialog.DialogCode.Accepted:
            jour = enterDate.date().toPyDate()
            debut = enterHeureDebut.time().toPyTime()
            fin = enterHeureFin.time().toPyTime()
            projet = enterProjet.currentText()

            self.saisirParDate.setdefault(jour, []).append((debut, fin, projet))
            self.afficherSemaine()

    def modifierHeure(self):
            
        selection = self.tableau.selectedIndexes()
        if not selection:
            return

        colonne = selection[0].column()
        jour = self.start_of_week + timedelta(days=colonne)
        saisies = self.saisirParDate.get(jour, [])

        if not saisies:
            return

        indice = 0

        if len(saisies) > 1:
            options = [
                f"{i + 1}. {debut:%H:%M} - {fin:%H:%M} ({projet})"
                for i, (debut, fin, projet) in enumerate(saisies)
            ]

            choix, confirme = QInputDialog.getItem(
                self, "Modifier du temps", "Saisie :", options, 0, False
            )

            if not confirme:
                return

            indice = options.index(choix)

        self.ajouterHeure(jour, indice)  

app = QApplication(sys.argv)
window = WindowFeuilledeTemps()
window.show()
sys.exit(app.exec())