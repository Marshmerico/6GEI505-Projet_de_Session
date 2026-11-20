from PyQt6.QtWidgets import (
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
    QMessageBox,
    QListWidgetItem,
)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QBrush, QColor
from datetime import date, timedelta, datetime
from role import Role
from database import chercher_list_projets, chercher_taches_employe, ajouter_heures_tache, chercher_saisies_semaine, chercher_projets_employe, approuver_saisie, chercher_saisies_employe_semaine


class WindowFeuilleDeTemps(QMainWindow):
    def __init__(self, vueRole=False, role=None, id_utilisateur=None):
        super().__init__()
        self.id_utilisateur = id_utilisateur
        self.vueRole = vueRole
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
            donnerEmploye.setContentsMargins(90, 0, 30, 0)
            self.label_projets = QLabel("<Projets de l'employé>")

            self.label_nom = QLabel("<Nom>")
            
            donnerEmploye.addRow("Nom :", self.label_nom)
            donnerEmploye.addRow("Projets :", self.label_projets)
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

        if role == Role.Admin:
            rangeeDuBas.addWidget(QPushButton("Réinitialiser le mot de passe"))
        rangeeDuBas.addStretch()
        rangeeDuBas.addWidget(QPushButton("Supprimer"))
        rangeeDuBas.addWidget(QPushButton("Modifier"))

        if vueRole:
            if role in (Role.Gestionnaire, Role.Admin):
                boutonApprouver = QPushButton("Approuver")
                boutonApprouver.clicked.connect(self.ouvrirMenuApprobation)
                rangeeDuBas.addWidget(boutonApprouver)
                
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

        saisies = {}
        if self.id_utilisateur is not None:
            for jour_saisie, debut, fin, projet, approuve in chercher_saisies_semaine(self.id_utilisateur, self.start_of_week, end_of_week):
                saisies.setdefault(jour_saisie, []).append((debut, fin, projet, approuve))

        for i in range(7):
            jour = self.start_of_week + timedelta(days=i)
            saisie = saisies.get(jour, [])
            if self.vueRole:
                lignes = []
                for debut, fin, projet, approuve in saisie:
                    couleur = "#008000" if approuve else "#FF0000"
                    lignes.append(f"<span style='color: {couleur}'>{debut.strftime('%H:%M')} - {fin.strftime('%H:%M')} ({projet})</span")
                etiquette = QLabel("<br>".join(lignes))
                etiquette.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
                etiquette.setWordWrap(True)
                self.tableau.setCellWidget(0, i, etiquette)
            else:
                ligne = []
                for debut, fin, projet, approuve in saisie:
                    ligne.append(f"{debut.strftime('%H:%M')} - {fin.strftime('%H:%M')} ({projet})")
                self.tableau.setItem(0, i, QTableWidgetItem("\n".join(ligne)))
            

            

    def ajouterHeure(self):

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
        for id_projet, nom in chercher_list_projets():
            enterProjet.addItem(nom, id_projet)

        enterTache = QComboBox()

        def remplir_taches():
            enterTache.clear()
            for id_tache, titre, _nom, _status in chercher_taches_employe(self.id_utilisateur, enterProjet.currentData()):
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
                QMessageBox.warning(self, "Erreur", "Veuillez sélectionner une tâche")
                return
            heures = round((datetime.combine(jour,fin) - datetime.combine(jour,debut)).total_seconds() / 3600, 2)
            ajouter_heures_tache(id_tache, heures, self.id_utilisateur, jour, debut, fin)
            self.afficherSemaine()

    def afficher_employe(self, employe, id_employe):
        self.id_utilisateur = id_employe
        self.label_nom.setText(employe)
        projets = chercher_projets_employe(id_employe)
        self.label_projets.setText(", ".join(projets) if projets else "Aucun projet")
        self.afficherSemaine()

    def remplirListeSaisies(self, liste):
        liste.clear()
        fin_semaine = self.start_of_week + timedelta(days=6)
        saisies = chercher_saisies_employe_semaine(self.id_utilisateur,self.start_of_week, fin_semaine)
        for id_saisie, jour, debut, fin, projet, approuve in saisies:
            texte = f"{jour.strftime('%d/%m')} {debut.strftime('%H:%M')} - {fin.strftime('%H:%M')} ({projet})"
            item = QListWidgetItem(texte)
            item.setData(Qt.ItemDataRole.UserRole, id_saisie)
            if approuve:
               item.setText(texte + "   * Approuvé")
               item.setFlags(item.flags() & ~Qt.ItemFlag.ItemIsUserCheckable)
               item.setCheckState(Qt.CheckState.Checked)
            else:
               item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
               item.setCheckState(Qt.CheckState.Unchecked)
            liste.addItem(item)

    
    def ouvrirMenuApprobation(self):
        if self.id_utilisateur is None:
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner un employé")
            return

        
        fenetre = QDialog(self)
        fenetre.setWindowTitle(f"Approbation des heures: {self.label_nom.text()}")
        fenetre.resize(700,450)
        disposition = QVBoxLayout(fenetre)
        liste = QListWidget()
        disposition.addWidget(liste)
        self.remplirListeSaisies(liste)

        def approuver():
            nb = 0
            for i in range(liste.count()):
                item = liste.item(i)
                if bool(item.flags() & Qt.ItemFlag.ItemIsUserCheckable) and item.checkState() == Qt.CheckState.Checked:
                    if approuver_saisie(item.data(Qt.ItemDataRole.UserRole)):
                        nb += 1
            if nb == 0:
                QMessageBox.information(fenetre, "Approbation", "Veuillez cocher au moins un élément")
            self.remplirListeSaisies(liste)

        boutonApprouver = QPushButton("Approuver la sélection")
        boutonApprouver.clicked.connect(approuver)
        
        boutonFermer = QPushButton("Fermer")
        boutonFermer.clicked.connect(fenetre.accept)

        boutons = QHBoxLayout()
        boutons.addWidget(boutonApprouver)
        boutons.addWidget(boutonFermer)
        disposition.addLayout(boutons)
        fenetre.exec()








