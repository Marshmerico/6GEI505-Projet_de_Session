import sys
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QLineEdit,
    QPushButton, QVBoxLayout, QMessageBox, QFormLayout
)

class WindowUserCreation(QWidget):
    def __init__(self):
    super().__init__()
    self.setWindowTitle("Création d'utilisateur")
    self.setMinimumWidth(350)

    layout = QFormLayout()

    self.nom_input = QLineEdit()
    self.prenom_input = QLineEdit()
    self.email_input = QLineEdit()
    self.password_input = QLineEdit()
    self.password_input.setEchomode(QLineEdit.Echomode.Password)

    layout.addRow("Nom :", self.nom_input)
    layout.addRow("Prénom :", self.prenom_input)
    layout.addRow("Email :", self.email_input)
    layout.addRow("Mot de passe:", self.password_input)