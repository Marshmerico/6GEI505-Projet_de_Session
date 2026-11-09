from PyQt6.QtWidgets import (
    QApplication,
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
    def __init__(self, vueRole=False):
        super().__init__()

        if vueRole:
            self.setWindowTitle("Feuille de temps (Gestionnaire)")
        else:
            self.setWindowTitle("Feuille de temps (Employé)")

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
        
        if vueRole:
            donnerEmploye = QFormLayout()
            donnerEmploye.setContentsMargins(90, 0, 90, 0)
            projetComboBox = QComboBox()
            projetComboBox.addItems(["Projet1", "Projet2", "Projet3"])
            
            donnerEmploye.addRow("Nom:", QLabel("<Nom>"))
            donnerEmploye.addRow("Prénom:", QLabel("<Prénom>"))
            donnerEmploye.addRow("liste des projets:", projetComboBox)
            disposition.addLayout(donnerEmploye)

        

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

        #fleche ( -1 recule et 1 avance)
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
        rangeeDuBas.setContentsMargins(90, 0, 90, 0)

        if vueRole:
            rangeeDuBas.addWidget(QPushButton("Renitialiser le mot de passe"))
        rangeeDuBas.addStretch()
        rangeeDuBas.addWidget(QPushButton("Supprimer"))
        rangeeDuBas.addWidget(QPushButton("Modifier"))

        if vueRole:
            rangeeDuBas.addWidget(QPushButton("Approuver"))
        else:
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
        entrerHeureDebut = QTimeEdit()
        entrerHeureDebut.setDisplayFormat("HH:mm")

        entrerHeureFin = QTimeEdit()
        entrerHeureFin.setDisplayFormat("HH:mm")

        enterProjet = QComboBox()
        enterProjet.addItems(["A", "B", "C", "D"])  

        feuilleTemps.addRow("Date:", enterDate)
        feuilleTemps.addRow("Heure de début:", entrerHeureDebut)
        feuilleTemps.addRow("Heure de fin:", entrerHeureFin)
        feuilleTemps.addRow("Projet:", enterProjet)

        boutonAnnuler = QPushButton("Annuler")
        boutonAnnuler.clicked.connect(fenetre.reject)
        feuilleTemps.addRow(boutonAnnuler)
        boutonAjouter = QPushButton("Ajouter")
        boutonAjouter.clicked.connect(fenetre.accept)
        feuilleTemps.addRow(boutonAjouter)
        
        if fenetre.exec() == QDialog.DialogCode.Accepted:
            jour = enterDate.date().toPyDate()
            debut = entrerHeureDebut.time().toPyTime()
            fin = entrerHeureFin.time().toPyTime()
            projet = enterProjet.currentText()

            self.saisirParDate.setdefault(jour, []).append((debut, fin, projet))
            self.afficherSemaine()


app = QApplication(sys.argv)
window = WindowFeuilledeTemps()
#window = WindowFeuilledeTemps(vueRole=True)
window.show()
sys.exit(app.exec())