import sys
from PyQt6.QtWidgets import QApplication
from WindowAccueilSimon import WindowAccueil
from WindowAccueil import WindowAccueil

app = QApplication(sys.argv)
#window = WindowCreationEmploye()
window = WindowAccueil("EMPLOYE") #Changer entre "EMPLOYE", "GESTIONNAIRE" et "ADMIN" pour tester les acc�s
window.show()
app.exec()
