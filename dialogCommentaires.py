from PyQt6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QTextEdit,
    QPushButton,
    QMessageBox,
)
from database import chercher_commentaires_tache, enregistrer_commentaires_tache, peut_commenter_tache

class DialogCommentaire(QDialog):
    def __init__(self, id_tache, titre_tache, id_utilisateur, est_admin, parent=None):
        super().__init__(parent)

        self.id_tache = id_tache
        self.id_utilisateur = id_utilisateur
        self.est_admin = est_admin
        self.setWindowTitle(f"Commentaires — {titre_tache}")
        self.resize(480, 340)

        layout = QVBoxLayout(self)

        self.zone_commentaires = QTextEdit()
        self.zone_commentaires.setPlainText(chercher_commentaires_tache(id_tache))
        layout.addWidget(self.zone_commentaires)

        barre_boutons = QHBoxLayout()
        barre_boutons.addStretch()

        self.bouton_fermer = QPushButton("Fermer")
        self.bouton_fermer.clicked.connect(self.close)

        self.bouton_enregistrer = QPushButton("Enregistrer")
        self.bouton_enregistrer.clicked.connect(self.enregistrer)

        barre_boutons.addWidget(self.bouton_fermer)
        barre_boutons.addWidget(self.bouton_enregistrer)
        layout.addLayout(barre_boutons)

        # Lecture seule si l'utilisateur n'a pas le droit de commenter cette tâche
        if not peut_commenter_tache(id_tache, id_utilisateur, est_admin):
            self.zone_commentaires.setReadOnly(True)
            self.bouton_enregistrer.setVisible(False)
            self.setWindowTitle(f"Commentaires — {titre_tache} (lecture seule)")

    def enregistrer(self):
        texte = self.zone_commentaires.toPlainText()
        try:
            enregistrer_commentaires_tache(self.id_tache, texte, self.id_utilisateur, self.est_admin)
        except ValueError as e:
            QMessageBox.warning(self, "Erreur", str(e))
            return
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Impossible d'enregistrer les commentaires :\n{e}")
            return
        QMessageBox.information(self, "Enregistré", "Les commentaires ont été enregistrés.")
        self.accept()