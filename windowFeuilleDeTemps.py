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
    QListWidget,
    QListWidgetItem,
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QTextCharFormat, QColor
from datetime import date, timedelta, datetime
from role import Role
from database import chercher_projets_employe, chercher_taches_saisissables, ajouter_saisie_temps, chercher_saisies_semaine, chercher_saisies_en_attente, approuver_saisie


def formater_heure(valeur):
    """MySQL renvoie les colonnes TIME en timedelta : on les affiche en HH:MM."""
    if isinstance(valeur, timedelta):
        minutes = int(valeur.total_seconds()) // 60
        return f"{minutes // 60:02d}:{minutes % 60:02d}"
    return valeur.strftime("%H:%M")


class WindowFeuilleDeTemps(QMainWindow):
    def __init__(self, vueRole=False, role=None, id_utilisateur=None, id_approbateur=None):
        super().__init__()
        self.id_utilisateur = id_utilisateur     # l'employé dont on affiche la feuille
        self.vueRole = vueRole
        self.role = role
        self.id_approbateur = id_approbateur     # le gestionnaire (ou l'admin) connecté, en vue d'approbation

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
                saisies = chercher_saisies_semaine(self.id_utilisateur, self.start_of_week, end_of_week,
                                                   self.filtre_gestionnaire())
            except Exception as e:
                print(f"Impossible de charger les saisies : {e}")   # ex. table SAISIE_TEMPS absente
                saisies = []
            for id_saisie, jour, debut, fin, heures, titre, projet, approuve in saisies:
                saisies_par_jour.setdefault(jour, []).append((debut, fin, titre, projet, approuve))

        for i in range(7):
            jour = self.start_of_week + timedelta(days=i)
            saisies = saisies_par_jour.get(jour, [])
            if self.vueRole:
                # Vue du gestionnaire : vert = approuvée, rouge = en attente (Simon, #38)
                lignes = []
                for debut, fin, titre, projet, approuve in saisies:
                    couleur = "#008000" if approuve else "#FF0000"
                    lignes.append(f"<span style='color: {couleur}'>{formater_heure(debut)} - {formater_heure(fin)}<br>{titre} ({projet})</span>")
                etiquette = QLabel("<br><br>".join(lignes))
                etiquette.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
                etiquette.setWordWrap(True)
                self.tableau.setCellWidget(0, i, etiquette)
            else:
                textes = [f"{formater_heure(debut)} - {formater_heure(fin)}\n{titre} ({projet})"
                          for debut, fin, titre, projet, approuve in saisies]
                self.tableau.setItem(0, i, QTableWidgetItem("\n\n".join(textes)))
            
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
        enterDate.setMaximumDate(QDate.currentDate())   # pas de saisie dans le futur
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
        dates_taches = {}   # id_tache -> (date_debut, date_fin)

        def remplir_taches():
            enterTache.clear()
            dates_taches.clear()
            # toutes les tâches assignées, sous-tâches comprises, sauf les terminées
            for id_tache, titre, debut_tache, fin_tache in chercher_taches_saisissables(self.id_utilisateur, enterProjet.currentData()):
                dates_taches[id_tache] = (debut_tache, fin_tache)
                enterTache.addItem(titre, id_tache)

        def surligner_dates_tache():
            """Dans le calendrier : vert = période prévue de la tâche, orange = après la fin prévue (retard)."""
            calendrier = enterDate.calendarWidget()
            calendrier.setDateTextFormat(QDate(), QTextCharFormat())    # efface les anciennes couleurs
            debut_tache, fin_tache = dates_taches.get(enterTache.currentData(), (None, None))
            if not debut_tache or not fin_tache:
                return

            format_prevu = QTextCharFormat()
            format_prevu.setBackground(QColor("#2E7D32"))
            format_prevu.setForeground(QColor("white"))
            format_retard = QTextCharFormat()
            format_retard.setBackground(QColor("#E65100"))
            format_retard.setForeground(QColor("white"))

            jour = QDate(debut_tache.year, debut_tache.month, debut_tache.day)
            fin = QDate(fin_tache.year, fin_tache.month, fin_tache.day)
            aujourd_hui = QDate.currentDate()
            while jour <= fin:
                calendrier.setDateTextFormat(jour, format_prevu)
                jour = jour.addDays(1)
            while jour <= aujourd_hui:          # jours de retard, jusqu'à aujourd'hui
                calendrier.setDateTextFormat(jour, format_retard)
                jour = jour.addDays(1)

            # proposer une date valide : aujourd'hui si possible, sinon le dernier jour prévu
            debut_q = QDate(debut_tache.year, debut_tache.month, debut_tache.day)
            if enterDate.date() < debut_q:
                enterDate.setDate(min(aujourd_hui, fin) if debut_q <= aujourd_hui else debut_q)

        enterProjet.currentIndexChanged.connect(remplir_taches)
        enterTache.currentIndexChanged.connect(surligner_dates_tache)
        remplir_taches()
        surligner_dates_tache()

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
                en_retard = ajouter_saisie_temps(self.id_utilisateur, id_tache, jour, debut, fin, heures)
            except ValueError as e:
                QMessageBox.warning(self, "Erreur", str(e))
                return
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"La saisie n'a pas pu être enregistrée :\n{e}")
                return

            # Afficher la semaine de la saisie
            self.start_of_week = jour - timedelta(days=jour.weekday())
            self.afficherSemaine()

            if en_retard:
                QMessageBox.warning(self, "Tâche en retard",
                    f"La saisie a été enregistrée, mais la date est après la fin prévue de la tâche "
                    f"« {enterTache.currentText()} ».\nLa tâche est en retard : pensez à prévenir votre gestionnaire.")

    def afficher_employe(self, employe, id_employe):
        self.id_utilisateur = id_employe
        self.label_nom.setText(employe)
        projets = [nom for _id_projet, nom in chercher_projets_employe(id_employe)]
        self.label_projets.setText(", ".join(projets) if projets else "Aucun projet")
        self.afficherSemaine()

    def filtre_gestionnaire(self):
        """En vue d'approbation, un gestionnaire ne voit que les heures saisies sur SES projets."""
        if self.vueRole and self.role == Role.Gestionnaire:
            return self.id_approbateur
        return None

    def remplirListeSaisies(self, liste):
        liste.clear()
        debut_semaine = self.start_of_week
        fin_semaine = self.start_of_week + timedelta(days = 6)
        saisies = chercher_saisies_en_attente(self.id_utilisateur, self.filtre_gestionnaire())

        saisies_semaine = [s for s in saisies if debut_semaine <= s[1] <= fin_semaine]
        saisies_restantes = [s for s in saisies if not (debut_semaine <= s[1] <= fin_semaine)]

        def ajouter_header(texte):
            entete = QListWidgetItem(texte)
            entete.setFlags(Qt.ItemFlag.ItemIsEnabled)
            police = entete.font()
            police.setBold(True)
            entete.setFont(police)
            liste.addItem(entete)

        def ajouter_saisies(lignes):
            if not lignes:
                vide = QListWidgetItem("   (aucune heure en attente)")
                vide.setFlags(Qt.ItemFlag.ItemIsEnabled)
                liste.addItem(vide)
                return

            for id_saisie, jour, debut, fin, heures, titre, projet, approuve in lignes:
                texte = f"{jour.strftime('%d/%m/%Y')} {formater_heure(debut)} - {formater_heure(fin)} {titre} ({projet})"
                item = QListWidgetItem(texte)
                item.setData(Qt.ItemDataRole.UserRole, id_saisie)
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(Qt.CheckState.Unchecked)
                liste.addItem(item)

        ajouter_header(f"Semaine du {debut_semaine.strftime('%d/%m/%Y')} au {fin_semaine.strftime('%d/%m/%Y')}")
        ajouter_saisies(saisies_semaine)
        if saisies_restantes:
            ajouter_header("Autres semaines")
            ajouter_saisies(saisies_restantes)
                

    def ouvrirMenuApprobation(self):
        if self.id_utilisateur is None:
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner un employé")
            return

        fenetre = QDialog(self)
        fenetre.setWindowTitle(f"Approbation des heures : {self.label_nom.text()}")
        fenetre.resize(700, 450)
        disposition = QVBoxLayout(fenetre)
        liste = QListWidget()
        disposition.addWidget(liste)
        self.remplirListeSaisies(liste)

        def approuver():
            nb = 0
            for i in range(liste.count()):
                item = liste.item(i)
                if bool(item.flags() & Qt.ItemFlag.ItemIsUserCheckable) and item.checkState() == Qt.CheckState.Checked:
                    try:
                        if approuver_saisie(item.data(Qt.ItemDataRole.UserRole), self.id_approbateur,
                                            self.role == Role.Admin):
                            nb += 1
                    except ValueError as e:
                        QMessageBox.warning(fenetre, "Approbation", str(e))
            if nb == 0:
                QMessageBox.information(fenetre, "Approbation", "Veuillez cocher au moins un élément")
            self.remplirListeSaisies(liste)
            self.afficherSemaine()

        boutonApprouver = QPushButton("Approuver la sélection")
        boutonApprouver.clicked.connect(approuver)

        boutonFermer = QPushButton("Fermer")
        boutonFermer.clicked.connect(fenetre.accept)

        boutons = QHBoxLayout()
        boutons.addWidget(boutonApprouver)
        boutons.addWidget(boutonFermer)
        disposition.addLayout(boutons)
        fenetre.exec()

    def showEvent(self, event):
        """Déclenché automatiquement chaque fois que la fenêtre redevient visible"""
        super().showEvent(event)
        self.tableau.clearSelection()   


