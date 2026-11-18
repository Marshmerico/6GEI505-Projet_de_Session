from PyQt6.QtWidgets import QInputDialog, QLineEdit, QMessageBox

from database import reinitialiser_mot_de_passe

    
def reinitialiser_avec_dialogue(parent, id_utilisateur, nom_complet):
    """Demande un nouveau mot de passe (deux fois), le change en base et déverrouille le compte.
    Utilisé par la liste des employés et par la page des comptes. Retourne True si c'est réussi."""
    mdp, ok = QInputDialog.getText(parent, "Réinitialiser le mot de passe",
        f"Nouveau mot de passe pour {nom_complet} :", QLineEdit.EchoMode.Password)
    if not ok:
        return False
    confirmation, ok = QInputDialog.getText(parent, "Réinitialiser le mot de passe",
        "Confirmez le mot de passe :", QLineEdit.EchoMode.Password)
    if not ok:
        return False
    if mdp != confirmation:
        QMessageBox.warning(parent, "Erreur", "Les mots de passe ne correspondent pas.")
        return False

    try:
        reinitialiser_mot_de_passe(id_utilisateur, mdp)
    except ValueError as e:
        QMessageBox.warning(parent, "Erreur", str(e))
        return False
    except Exception as e:
        QMessageBox.critical(parent, "Erreur", f"La réinitialisation a échoué :\n{e}")
        return False

    QMessageBox.information(parent, "Succès",
        f"Le mot de passe de {nom_complet} a été réinitialisé et son compte est déverrouillé.")
    return True
