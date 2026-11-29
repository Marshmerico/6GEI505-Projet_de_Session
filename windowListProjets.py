from PyQt6.QtWidgets import QLabel, QListWidget, QListWidgetItem, QPushButton, QVBoxLayout, QHBoxLayout, QWidget, QLineEdit, QInputDialog, QMessageBox
from PyQt6.QtCore import Qt, pyqtSignal

from role import Role
from windowCreationProjet import WindowCreationProjet
from statuts import STATUTS_PROJET
from database import chercher_statuts_projets, chercher_list_projets, chercher_projets_employe, supprimer_projet, creer_modele_depuis_projet, ProjetExistantError, chercher_list_modeles, supprimer_modele

class WindowListProjets(QWidget):
    projet_selectionne = pyqtSignal(int)
    def __init__(self, role : Role, id_utilisateur):
        super().__init__()

        label_titre = QLabel("Projets", self)
        label_titre.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label_titre.setStyleSheet("font-size: 30px; font-weight: bold; margin-bottom: 20px;")

        self.textbox_recherche = QLineEdit()
        self.textbox_recherche.setPlaceholderText("Rechercher un projet...")
        self.textbox_recherche.setFixedWidth(600)
        self.textbox_recherche.textChanged.connect(self.filter_projets)

        label_recherche = QLabel("Recherche :")

        recherche = QHBoxLayout()
        recherche.addStretch()
        recherche.addWidget(label_recherche)
        recherche.addWidget(self.textbox_recherche)
        recherche.addStretch()

        self.liste_projets = QListWidget()
        self.liste_projets.setFixedWidth(600)
        self.liste_projets.setFixedHeight(500)
        self.liste_projets.itemDoubleClicked.connect(self.open_window_projet)

        self.liste_initial_projet = []
        self.role = role
        self.id_utilisateur = id_utilisateur
        self.charger_projets()

        self.btn_new_projet = QPushButton("Nouveau projet")
        self.btn_new_projet.clicked.connect(self.open_creation_projet)

        if role == Role.Employé:
            self.btn_new_projet.setVisible(False)

        layout_principal = QVBoxLayout()

        self.btn_modifier = QPushButton("Modifier")
        self.btn_modifier.clicked.connect(self.open_modification_projet)
        self.btn_supprimer = QPushButton("Supprimer le projet")
        self.btn_supprimer.clicked.connect(self.supprimer_projet_selectionne)
        self.btn_modele = QPushButton("Enregistrer comme modèle")
        self.btn_modele.clicked.connect(self.enregistrer_modele)
        self.btn_supprimer_modele = QPushButton("Supprimer un modèle")
        self.btn_supprimer_modele.clicked.connect(self.supprimer_modele_choisi)
        
        self.btn_modifier.setVisible(role != Role.Employé)
        self.btn_supprimer.setVisible(role != Role.Employé)
        self.btn_modele.setVisible(role != Role.Employé)
        self.btn_modele.setStyleSheet("max-width: 220px;")
        self.btn_supprimer_modele.setVisible(role != Role.Employé)
        self.btn_supprimer_modele.setStyleSheet("max-width: 220px;")
        

        ligne_boutons = QHBoxLayout()
        ligne_boutons.addStretch()
        ligne_boutons.addWidget(self.btn_new_projet)
        ligne_boutons.addWidget(self.btn_modifier)
        ligne_boutons.addWidget(self.btn_supprimer)
        ligne_boutons.addWidget(self.btn_modele)
        ligne_boutons.addWidget(self.btn_supprimer_modele)
        ligne_boutons.addStretch()

        layout_principal.addWidget(label_titre)
        layout_principal.addLayout(recherche)
        layout_principal.addWidget(self.liste_projets, alignment=Qt.AlignmentFlag.AlignCenter)
        layout_principal.addLayout(ligne_boutons)

        self.setLayout(layout_principal)

    def filter_projets(self,text):
        texte = text.lower()
        filtres = [(id_projet, nom) for id_projet, nom in self.liste_initial_projet
                if texte in nom.lower()]
        self.afficher_projets(filtres)

    def open_window_projet(self, item):
        id_projet = item.data(Qt.ItemDataRole.UserRole)
        self.projet_selectionne.emit(id_projet)

    def open_creation_projet(self):
        self.fenetre_creation_projet = WindowCreationProjet(id_utilisateur=self.id_utilisateur, role=self.role)
        self.fenetre_creation_projet.projet_cree.connect(self.charger_projets)
        self.fenetre_creation_projet.show()

    def charger_projets(self):
        """Va chercher les projets dans la BD et met à jour l'affichage."""
        if self.role == Role.Employé:
            self.liste_initial_projet = chercher_projets_employe(self.id_utilisateur)
        else:
            self.liste_initial_projet = chercher_list_projets()  
        self.statuts_projets = chercher_statuts_projets()   # lu une fois, pas à chaque touche de la recherche
        self.filter_projets(self.textbox_recherche.text())

    def afficher_projets(self, projets):
        self.liste_projets.clear()
        statuts = self.statuts_projets
        couleurs_etat = {"ACTIF": "#43A047", "EN_ATTENTE": "#9E9E9E", "COMPLETE": "#1E88E5"}
        for id_projet, nom in projets:
            code_etat = statuts.get(id_projet)
            item = QListWidgetItem()
            item.setData(Qt.ItemDataRole.UserRole, id_projet)   # on garde l'id dans l'item
            item.setData(Qt.ItemDataRole.UserRole + 1, nom)     # et le nom du projet

            # Une ligne : le nom à gauche, l'état tout à droite
            ligne = QWidget()
            disposition_ligne = QHBoxLayout(ligne)
            disposition_ligne.setContentsMargins(6, 3, 10, 3)
            disposition_ligne.addWidget(QLabel(nom))
            disposition_ligne.addStretch()
            label_etat = QLabel(STATUTS_PROJET.get(code_etat, ""))
            label_etat.setStyleSheet(f"color: {couleurs_etat.get(code_etat, '#9E9E9E')}; font-weight: bold;")
            disposition_ligne.addWidget(label_etat)
            # Les clics traversent la ligne : sélection et double-clic restent gérés par la liste
            ligne.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

            item.setSizeHint(ligne.sizeHint())
            self.liste_projets.addItem(item)
            self.liste_projets.setItemWidget(item, ligne)

    def showEvent(self, event):
        """Déclenché automatiquement chaque fois que la fenêtre redevient visible"""
        super().showEvent(event)
        self.liste_projets.clearSelection()

    def open_modification_projet(self):
        if self.role == Role.Employé:
            return

        item = self.liste_projets.currentItem()
        if item is None or not item.isSelected():
            QMessageBox.warning(self, "Modifier", "Sélectionnez un projet.")
            return

        id_projet = item.data(Qt.ItemDataRole.UserRole)

        self.fenetre_modification_projet = WindowCreationProjet(id_projet, self.id_utilisateur, self.role)
        self.fenetre_modification_projet.projet_cree.connect(self.charger_projets)
        self.fenetre_modification_projet.show()

    def supprimer_projet_selectionne(self):
        if self.role == Role.Employé:
            return

        item = self.liste_projets.currentItem()
        if item is None or not item.isSelected():
            QMessageBox.warning(self, "Supprimer", "Sélectionnez un projet.")
            return

        confirmation = QMessageBox.question(
            self,
            "Supprimer le projet",
            f"Supprimer définitivement « {item.data(Qt.ItemDataRole.UserRole + 1)} » ?\n\n",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if confirmation != QMessageBox.StandardButton.Yes:
            return

        id_projet = item.data(Qt.ItemDataRole.UserRole)

        try:
            supprimer_projet(id_projet, self.id_utilisateur, self.role == Role.Admin)
        except ValueError as erreur:
            QMessageBox.warning(self, "Suppression impossible", str(erreur))
            return
        except Exception as erreur:
            QMessageBox.critical(self, "Erreur", str(erreur))
            return

        self.charger_projets()
        QMessageBox.information(self, "Succès", "Le projet a été supprimé.")


    def enregistrer_modele(self):
        if self.role == Role.Employé:
            return

        item = self.liste_projets.currentItem()
        if item is None or not item.isSelected():
            QMessageBox.warning(self, "Modèle", "Sélectionnez un projet.")
            return

        nom, ok = QInputDialog.getText(
            self,
            "Enregistrer comme modèle",
            "Nom du modèle :",
            QLineEdit.EchoMode.Normal,
            f"Modèle - {item.data(Qt.ItemDataRole.UserRole + 1)}",
        )
        nom = nom.strip()
        if not ok or not nom:
            return

        id_projet = item.data(Qt.ItemDataRole.UserRole)

        try:
            creer_modele_depuis_projet(id_projet, nom)
        except ProjetExistantError:
            QMessageBox.warning(self, "Erreur", "Un projet ou un modèle porte déjà ce nom.")
            return
        except ValueError as e:
            QMessageBox.warning(self, "Erreur", str(e))
            return
        except Exception as e:
            QMessageBox.critical(self, "Erreur", str(e))
            return

        QMessageBox.information(self, "Succès", f"Le modèle « {nom} » a été créé.")


    def supprimer_modele_choisi(self):
        if self.role == Role.Employé:
            return

        modeles = chercher_list_modeles()  
        if not modeles:
            QMessageBox.information(self, "Modèles", "Aucun modèle à supprimer.")
            return
        noms = [nom for _id, nom in modeles]
        nom, ok = QInputDialog.getItem(self, "Supprimer un modèle", "Modèle à supprimer :", noms, 0, False)
        if not ok:
            return
        id_modele = modeles[noms.index(nom)][0]

        texte, ok = QInputDialog.getText(
            self, "Confirmation",
            f"Cette suppression est définitive.\nPour confirmer, tapez exactement le nom du modèle :\n\n{nom}",
        )
        if not ok:
            return
        if texte.strip() != nom:
            QMessageBox.warning(self, "Suppression annulée", "Le nom tapé ne correspond pas : le modèle n'a pas été supprimé.")
            return

        # 3. Supprimer
        try:
            supprimer_modele(id_modele)
        except ValueError as e:
            QMessageBox.warning(self, "Erreur", str(e))
            return
        except Exception as e:
            QMessageBox.critical(self, "Erreur", str(e))
            return

        QMessageBox.information(self, "Succès", f"Le modèle « {nom} » a été supprimé.")