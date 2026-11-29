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
    QInputDialog,
    QLineEdit,
)
from PyQt6.QtCore import Qt, QDate, QTime, QTimer
from PyQt6.QtGui import QTextCharFormat, QColor
from datetime import date, timedelta, datetime
from role import Role
from html import escape
from database import chercher_projets_employe, chercher_taches_saisissables, ajouter_saisie_temps, chercher_saisies_semaine, chercher_saisies_en_attente, approuver_saisie, refuser_saisie, modifier_saisie, supprimer_saisie


def formater_heure(valeur):
    """MySQL renvoie les colonnes TIME en timedelta : on les affiche en HH:MM."""
    if isinstance(valeur, timedelta):
        minutes = int(valeur.total_seconds()) // 60
        return f"{minutes // 60:02d}:{minutes % 60:02d}"
    return valeur.strftime("%H:%M")

def convertir_heures(valeur):
    """Convertir une colonne TIME de MySQL en QTime (pour QTimeEdit) """
    if isinstance(valeur, timedelta):
        minutes = int(valeur.total_seconds()) // 60
        return QTime(minutes // 60, minutes % 60)
    return QTime(valeur.hour, valeur.minute)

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
        self.tableau.setFixedHeight(290)
        # Affichage complet : retour à la ligne, aucun « … », défilement si une journée est chargée
        self.tableau.setWordWrap(True)
        self.tableau.setTextElideMode(Qt.TextElideMode.ElideNone)
        self.tableau.setVerticalScrollMode(QAbstractItemView.ScrollMode.ScrollPerPixel)
        self.tableau.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.tableau.verticalHeader().setVisible(False)

        #double click pour modifier ou supprimer une saisie
        self.saisies_colonne = {}
        if not vueRole:
            self.tableau.cellDoubleClicked.connect(self.ouvrirSaisie)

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

        #total des heures (semaine)
        self.label_total = QLabel()
        rangeeTotal = QHBoxLayout()
        rangeeTotal.setContentsMargins(0, 0, 90, 0)
        rangeeTotal.addStretch()
        rangeeTotal.addWidget(self.label_total)
        disposition.addLayout(rangeeTotal)

        #boutons dajout
        rangeeDuBas = QHBoxLayout()
        rangeeDuBas.setContentsMargins(90, 0, 90, 0)
        
        rangeeDuBas.addStretch()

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
        total_heures = 0.0
        if self.id_utilisateur is not None:
            try:
                saisies = chercher_saisies_semaine(self.id_utilisateur, self.start_of_week, end_of_week, self.filtre_gestionnaire())
            except Exception as e:
                print(f"Impossible de charger les saisies : {e}")   # ex. table SAISIE_TEMPS absente
                saisies = []
            for saisie in saisies:
                saisies_par_jour.setdefault(saisie[1],[]).append(saisie)
                total_heures += float(saisie[4])

        self.label_total.setText(f"Total de la semaine: {total_heures:.2f}h")

        self.saisies_colonne = {}
        for i in range(7):
            jour = self.start_of_week + timedelta(days=i)
            saisies = saisies_par_jour.get(jour, [])
            self.saisies_colonne[i]=saisies

            # Infobulle : toutes les informations des saisies du jour
            infobulle = "\n\n".join(
                f"{formater_heure(debut)} - {formater_heure(fin)} ({float(heures):g} h)\n"
                f"Tâche : {titre}\nProjet : {projet}\n"
                f"Statut : {'Refusée' if refuse else 'Approuvée' if approuve else 'En attente'}"
                + (f"\nCommentaire : {commentaire}" if commentaire else "")
                for id_saisie, _jour, debut, fin, heures, titre, projet, approuve, commentaire, refuse in saisies
            )

            if self.vueRole:
                # Vue du gestionnaire : vert = approuvée, rouge = refusée, gris = en attente (Simon, #38)
                lignes = []
                for id_saisie, _jour, debut, fin, heures, titre, projet, approuve, commentaire, refuse in saisies:
                    texte = f"{formater_heure(debut)} - {formater_heure(fin)} ({float(heures):g} h)<br>{escape(titre)}"
                    if commentaire:
                        texte += f"<br><i>« {escape(commentaire)} »</i>"
                    if refuse:
                        texte = f"<span style='color: #FF0000'>{texte}</span>"
                    elif approuve:
                        texte = f"<span style='color: #008000'>{texte}</span>" 
                    lignes.append(texte)


                etiquette = QLabel("<br><br>".join(lignes))
                etiquette.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
                etiquette.setWordWrap(True)
                etiquette.setToolTip(infobulle)
                self.tableau.setCellWidget(0, i, etiquette)
            else:
                textes = []
                for id_saisie, _jour, debut, fin, heures, titre, projet, approuve, commentaire, refuse in saisies:
                    texte = f"{formater_heure(debut)} - {formater_heure(fin)} ({float(heures):g} h)\n{titre}"
                    if commentaire:
                        texte += f"\n« {commentaire} »"
                    if approuve:
                        texte += "\n✓ Approuvée"
                    textes.append(texte)
                item = QTableWidgetItem("\n\n".join(textes))
                item.setTextAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
                item.setToolTip(infobulle)
                self.tableau.setItem(0, i, item)

        self.ajuster_hauteur()

    def ajuster_hauteur(self):
        """La rangée prend la hauteur de son contenu (au moins la hauteur visible du tableau)."""
        hauteur_min = 255
        if self.vueRole:
            hauteur = hauteur_min
            for i in range(7):
                etiquette = self.tableau.cellWidget(0, i)
                if etiquette is not None:
                    largeur = max(self.tableau.columnWidth(i) - 6, 40)
                    hauteur = max(hauteur, etiquette.heightForWidth(largeur) + 10)
            self.tableau.setRowHeight(0, hauteur)
        else:
            self.tableau.resizeRowToContents(0)
            if self.tableau.rowHeight(0) < hauteur_min:
                self.tableau.setRowHeight(0, hauteur_min)

    def ouvrirSaisie(self, ligne, colonne):
        """Double click sur un jour -> modifier ou supprimer une saisie"""
        saisies = self.saisies_colonne.get(colonne, [])
        if not saisies:
            return

        if len(saisies) == 1:
            saisie = saisies[0]
        else:
            listeSaisie = [f"{formater_heure(s[2])} - {formater_heure(s[3])} {(s[5])} ({s[6]})" for s in saisies]
            choix, ok = QInputDialog.getItem(self, "Choisir une saisie", "Saisies de la journée:", listeSaisie, 0, False)
            if not ok:
                return
            saisie = saisies[listeSaisie.index(choix)]

        if saisie[7]: #si saisie déja approuvé
            QMessageBox.information(self, "Saisie approuvée", "Cette saisie a déja été approuvé. Elle ne peut pas être modifiée ni supprimée")
            return

        self.popupModifierSaisie(saisie)
        
    def popupModifierSaisie(self, saisie):
        id_saisie, jour, debut, fin, heures, titre, projet, approuve, commentaire, refuse = saisie

        fenetre = QDialog(self)
        fenetre.setWindowTitle("Modifier ou supprimer une saisie")
        formulaire = QFormLayout(fenetre)

        champDate = QDateEdit()
        champDate.setCalendarPopup(True)
        champDate.setDisplayFormat("yyyy-MM-dd")
        champDate.setMaximumDate(QDate.currentDate())
        champDate.setDate(QDate(jour.year, jour.month, jour.day))

        champDebut = QTimeEdit()
        champDebut.setDisplayFormat("HH:mm")
        champDebut.setTime(convertir_heures(debut))

        champFin = QTimeEdit()
        champFin.setDisplayFormat("HH:mm")
        champFin.setTime(convertir_heures(fin))

        champCommentaire = QLineEdit(commentaire or "")

        formulaire.addRow("Tâche: ", QLabel(f"{titre} ({projet})"))
        formulaire.addRow("Date: ", champDate)
        formulaire.addRow("Heure de début: ", champDebut)
        formulaire.addRow("Heure de fin: ", champFin) 
        formulaire.addRow("Commentaire: ", champCommentaire)

        action = {"choix": None}

        def enregistrer():
            action["choix"] = "enregistrer"
            fenetre.accept()

        def supprimer():
            action["choix"] = "supprimer"
            fenetre.accept()

        boutonAnnuler = QPushButton("Annuler")
        boutonAnnuler.setAutoDefault(False)
        boutonAnnuler.clicked.connect(fenetre.reject)
        
        boutonSupprimer = QPushButton("Supprimer")
        boutonSupprimer.setAutoDefault(False)
        boutonSupprimer.clicked.connect(supprimer)

        boutonEnregistrer = QPushButton("Enregistrer")
        boutonEnregistrer.setDefault(True)
        boutonEnregistrer.clicked.connect(enregistrer)

        boutons = QHBoxLayout()
        boutons.addWidget(boutonAnnuler)
        boutons.addWidget(boutonSupprimer)
        boutons.addWidget(boutonEnregistrer)
        formulaire.addRow(boutons)

        fenetre.exec()

        if action["choix"] == "supprimer":
            confirmation = QMessageBox.question(self, "Supprimer la saisie", f"Êtes-vous sûr de supprimer définitivement la saisie?\n" f"{jour.strftime('%d/%m/%Y')} {formater_heure(debut)} - {formater_heure(fin)}\n({projet})",
                                                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
            if confirmation != QMessageBox.StandardButton.Yes:
                return
            try:
                supprimer_saisie(id_saisie, self.id_utilisateur)
            except ValueError as e:
                QMessageBox.warning(self, "Erreur", str(e))
                self.afficherSemaine()
                return
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"La saisie n'a pas pu être supprimée: {e}")
                return
            self.afficherSemaine()

        elif action["choix"] == "enregistrer":
            nouveau_jour = champDate.date().toPyDate()
            nouveau_debut = champDebut.time().toPyTime()
            nouveau_fin = champFin.time().toPyTime()
            if nouveau_fin <= nouveau_debut:
                QMessageBox.warning(self, "Erreur", "L'heure de fin doit être après l'heure de début")
                return
            nouvelles_heures = round((datetime.combine(nouveau_jour, nouveau_fin) - datetime.combine(nouveau_jour, nouveau_debut)).total_seconds()/3600,2)
            try:
                modifier_saisie(id_saisie, self.id_utilisateur, nouveau_jour, nouveau_debut, nouveau_fin, nouvelles_heures, champCommentaire.text().strip() or None)
            except ValueError as e:
                QMessageBox.warning(self, "Erreur", str(e))
                self.afficherSemaine()
                return
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"La saisie n'a pas pu être modifiée: {e}")
                return

            self.start_of_week = nouveau_jour - timedelta(days = nouveau_jour.weekday())
            self.afficherSemaine()
            
    def ajouterHeure(self):
        projets = chercher_projets_employe(self.id_utilisateur, sans_completes=True)
        if not projets:
            QMessageBox.information(self, "Aucune tâche",
                "Aucune tâche ne vous est assignée dans un projet en cours : vous ne pouvez pas saisir d'heures.")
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
        for id_projet, nom in projets:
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

        entrerCommentaire = QLineEdit()
        feuilleTemps.addRow("Commentaire: ", entrerCommentaire)

        boutonAnnuler = QPushButton("Annuler")
        boutonAnnuler.setAutoDefault(False)
        boutonAnnuler.clicked.connect(fenetre.reject)
        feuilleTemps.addRow(boutonAnnuler)
        boutonAjouter = QPushButton("Ajouter")
        boutonAjouter.setDefault(True)          # Entrée = Ajouter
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
            commentaire = entrerCommentaire.text().strip() or None
            try:
                en_retard = ajouter_saisie_temps(self.id_utilisateur, id_tache, jour, debut, fin, heures, commentaire)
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

            for id_saisie, jour, debut, fin, heures, titre, projet, approuve, commentaire in lignes:
                texte = f"{jour.strftime('%d/%m/%Y')} {formater_heure(debut)} - {formater_heure(fin)} {titre} ({projet})"
                if commentaire:
                    texte += f"\n  *{commentaire}"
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

        etat = {"refus": False}  #Pour changer entre modes (mode approbation et mode refus)

        def ids_checked():
            ids = []
            for i in range(liste.count()):
                item = liste.item(i)
                if bool(item.flags() & Qt.ItemFlag.ItemIsUserCheckable) and item.checkState() == Qt.CheckState.Checked:
                    ids.append(item.data(Qt.ItemDataRole.UserRole))
            return ids

        def decocher_tout():
            for i in range (liste.count()):
                item = liste.item(i)
                if bool(item.flags() & Qt.ItemFlag.ItemIsUserCheckable):
                    item.setCheckState(Qt.CheckState.Unchecked) 

        def appliquer(ids):
            """Appliquer les changements (refus ou approbation)"""
            action = refuser_saisie if etat["refus"] else approuver_saisie
            titre = "Refus" if etat["refus"] else "Approbation"
            for id_saisie in ids:
                try:
                    action(id_saisie, self.id_approbateur, self.role == Role.Admin)
                except ValueError as e:
                    QMessageBox.warning(fenetre, titre, str(e))
            self.remplirListeSaisies(liste)
            self.afficherSemaine()
            mettre_a_jour_bouton()

        def mettre_a_jour():
            if etat["refus"]:
                boutonMode.setText("Mode approbation")
                boutonAction.setText("Refuser la sélection")
                boutonAction.setStyleSheet("background-color: #FFCDD2; color: #FF0000; border:1px solid #FF0000; font-weight: bold;")
                liste.setStyleSheet("QListWidget {color: #FF0000;}")
            else:
                boutonMode.setText("Mode refus")
                boutonAction.setText("Approuver la sélection")
                boutonAction.setStyleSheet("")
                liste.setStyleSheet("")

        def action():
            ids = ids_checked()
            if not ids:
                QMessageBox.information(fenetre, "Refus" if etat ["refus"] else "Approbation", "Veuillez cocher au moins un élément.")
                return
            if etat["refus"]:
                n = len(ids)
                reponse = QMessageBox.question(
                    fenetre, "Refuser la sélection",
                    f"Êtes-vous sûr de refuser {n} saisie{'s' if n > 1 else ''} ?\n"
                    f"{'Elles ne seront' if n>1 else 'Elle ne sera'} plus affichée{'s' if n>1 else''} dans la fenêtre de validation.",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
                if reponse !=QMessageBox.StandardButton.Yes:
                    return
            appliquer(ids)

        def changerMode(checked):
            """Changer le mode lorsqu'on clique sur le bouton"""
            ids = ids_checked()
            if ids:
                n = len(ids)
                plusieurs = n > 1
                participe = "refusée" if etat["refus"] else "approuvée"
                texte = (f"{n} saisie{'s' if plusieurs else ''} cochée{'s' if plusieurs else ''} {'seront' if plusieurs else 'sera'} {participe}{'s' if plusieurs else''}.")
                if etat["refus"]:
                    texte += f"\n{'Elles ne seront' if plusieurs else 'Elle ne sera'} plus affichée{'s' if plusieurs else''} dans la validation."
                boite = QMessageBox(fenetre)
                boite.setIcon(QMessageBox.Icon.Question)
                boite.setWindowTitle("Changement de mode")
                boite.setText(texte)
                boite.setInformativeText("Voulez-vous enregistrer les modifications ou ignorer la sélection?")
                boutonEnregistrer = boite.addButton("Enregistrer", QMessageBox.ButtonRole.AcceptRole)
                boutonIgnorer = boite.addButton("Ignorer", QMessageBox.ButtonRole.DestructiveRole)
                BoutonAnnuler = boite.addButton("Annuler", QMessageBox.ButtonRole.RejectRole)
                boite.setEscapeButton(BoutonAnnuler)
                boite.exec()
                choix = boite.clickedButton()
                if choix is boutonEnregistrer:
                    appliquer(ids)
                elif choix is boutonIgnorer:
                    decocher_tout()
                else:
                    boutonMode.setChecked(not checked)
                    return

            etat["refus"] = checked
            mettre_a_jour()

        def mettre_a_jour_bouton():
            boutonAction.setDefault(len(ids_checked()) > 0)

        boutonMode = QPushButton("Mode refus")
        boutonMode.setCheckable(True)
        boutonMode.setAutoDefault(False)
        boutonMode.setStyleSheet("QPushButton:checked {background-color: #FFCDD2; color: #FF0000;border: 1px solid #FF0000; font-weight: bold;}")
        boutonMode.clicked.connect(changerMode)
        
        boutonAction = QPushButton("Approuver la sélection")
        boutonAction.setAutoDefault(False)
        boutonAction.clicked.connect(action)

        boutonFermer = QPushButton("Fermer")
        boutonFermer.setAutoDefault(False)
        boutonFermer.clicked.connect(fenetre.accept)

        boutons = QHBoxLayout()
        boutons.addWidget(boutonMode)
        boutons.addStretch()
        boutons.addWidget(boutonAction)
        boutons.addWidget(boutonFermer)
        disposition.addLayout(boutons)
        liste.itemChanged.connect(mettre_a_jour_bouton)
        fenetre.exec()

    def showEvent(self, event):
        """Déclenché automatiquement chaque fois que la fenêtre redevient visible"""
        super().showEvent(event)
        self.tableau.clearSelection()
        QTimer.singleShot(0, self.ajuster_hauteur)   


