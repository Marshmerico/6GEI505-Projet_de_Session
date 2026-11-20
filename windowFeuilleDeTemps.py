from PyQt6.QtWidgets import (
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
    QMessageBox,
)
from PyQt6.QtCore import Qt
from datetime import date, timedelta, datetime
from role import Role
from database import chercher_projets_employe, chercher_taches_employe, ajouter_saisie_temps, chercher_saisies_semaine


def formater_heure(valeur):
    """MySQL renvoie les colonnes TIME en timedelta : on les affiche en HH:MM."""
    if isinstance(valeur, timedelta):
        minutes = int(valeur.total_seconds()) // 60
        return f"{minutes // 60:02d}:{minutes % 60:02d}"
    return valeur.strftime("%H:%M")


class WindowFeuilleDeTemps(QMainWindow):
    def __init__(self, vueRole=False, role=None, id_utilisateur=None):
        super().__init__()
        self.id_utilisateur = id_utilisateur

        if vueRole:
            self.setWindowTitle("Feuille de temps (Gestionnaire)")
        else:
            self.setWindowTitle("Feuille de temps (Employé)")
            
        if vueRole:
            texte_titre = "Approbation de la feuille de temps"
        else:
            texte_titre = "Feuille de temps"


        label_titre = QLabel(texte_titre, self)
        label_titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label_titre.setStyleSheet("font-size: 30px; font-weight: bold; margin-bottom: 20px;")

        contenu = QWidget()
        self.setCentralWidget(contenu)

        disposition = QVBoxLayout(contenu)
        disposition.addWidget(label_titre)
        
        if vueRole:
            donnerEmploye = QFormLayout()
            donnerEmploye.setContentsMargins(90, 0, 90, 0)
            projetComboBox = QLabel("<Projets de l'employé>")

            self.label_nom = QLabel("<Nom>")
            
            donnerEmploye.addRow("Nom :", self.label_nom)
            donnerEmploye.addRow("Projets :", projetComboBox)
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
        self.tableau.verticalHeader().setVisible(False)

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
        
        rangeeDuBas.addStretch()
        rangeeDuBas.addWidget(QPushButton("Supprimer"))
        rangeeDuBas.addWidget(QPushButton("Modifier"))

        if vueRole:
            if role in (Role.Gestionnaire, Role.Admin):
                rangeeDuBas.addWidget(QPushButton("Approuver"))
        else:
            boutonAjouter = QPushButton("Ajouter")
            boutonAjouter.clicked.connect(self.ajouterHeure)
            rangeeDuBas.addWidget(boutonAjouter)

        disposition.addLayout(rangeeDuBas)
        disposition.addStretch()

        self.afficherSemaine()

    def changerSemaine(self,sens):
        self.start_of_week += timedelta(weeks=sens)
        self.afficherSemaine()

    def afficherSemaine(self):
        end_of_week = self.start_of_week + timedelta(days=6)
        self.semaine.setText(f"Semaine du {self.start_of_week.strftime('%d/%m/%Y')} au {end_of_week.strftime('%d/%m/%Y')}")

        # Saisies enregistrées en base pour cette semaine
        saisies_par_jour = {}
        if self.id_utilisateur is not None:
            try:
                saisies = chercher_saisies_semaine(self.id_utilisateur, self.start_of_week, end_of_week)
            except Exception as e:
                print(f"Impossible de charger les saisies : {e}")   # ex. table SAISIE_TEMPS absente
                saisies = []
            for jour, debut, fin, heures, titre, projet in saisies:
                texte = f"{formater_heure(debut)} - {formater_heure(fin)}\n{titre} ({projet})"
                saisies_par_jour.setdefault(jour, []).append(texte)

        for i in range(7):
            jour = self.start_of_week + timedelta(days=i)
            self.tableau.setItem(0, i, QTableWidgetItem("\n\n".join(saisies_par_jour.get(jour, []))))
            
    def ajouterHeure(self):
        if not chercher_projets_employe(self.id_utilisateur):
            QMessageBox.information(self, "Aucune tâche",
                "Aucune tâche ne vous est assignée : vous ne pouvez pas saisir d'heures.")
            return

        fenetre = QDialog(self)
        fenetre.setWindowTitle("Ajouter des heures")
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
        for id_projet, nom in chercher_projets_employe(self.id_utilisateur):
            enterProjet.addItem(nom, id_projet)

        enterTache = QComboBox()

        def remplir_taches():
            enterTache.clear()
            for id_tache, titre, statut in chercher_taches_employe(self.id_utilisateur, enterProjet.currentData()):
                if statut != "TERMINEE":          # pas de saisie sur une tâche terminée
                    enterTache.addItem(titre, id_tache)

        enterProjet.currentIndexChanged.connect(remplir_taches)
        remplir_taches()

        feuilleTemps.addRow("Date :", enterDate)
        feuilleTemps.addRow("Heure de début :", entrerHeureDebut)
        feuilleTemps.addRow("Heure de fin :", entrerHeureFin)
        feuilleTemps.addRow("Projet :", enterProjet)
        feuilleTemps.addRow("Tâche :", enterTache)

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
            if fin <= debut:
                QMessageBox.warning(self, "Erreur", "L'heure de fin doit être après l'heure de début.")
                return
            id_tache = enterTache.currentData()
            if id_tache is None:
                QMessageBox.warning(self, "Erreur", "Veuillez choisir une tâche.")
                return
            heures = round((datetime.combine(jour,fin) - datetime.combine(jour,debut)).total_seconds() / 3600, 2)
            try:
                ajouter_saisie_temps(self.id_utilisateur, id_tache, jour, debut, fin, heures)
            except ValueError as e:
                QMessageBox.warning(self, "Erreur", str(e))
                return
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"La saisie n'a pas pu être enregistrée :\n{e}")
                return

            # Afficher la semaine de la saisie
            self.start_of_week = jour - timedelta(days=jour.weekday())
            self.afficherSemaine()

    def afficher_employe(self, employe):
        self.label_nom.setText(employe)

    def showEvent(self, event):
        """Déclenché automatiquement chaque fois que la fenêtre redevient visible"""
        super().showEvent(event)
        self.tableau.clearSelection()   


