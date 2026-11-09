import sys
from PyQt6.QtWidgets import QApplication
#from WindowCreationEmployeSimon import WindowCreationEmploye
from WindowAccueilSimon import WindowAccueil

app = QApplication(sys.argv)
#window = WindowCreationEmploye()
window = WindowAccueil("EMPLOYE") #Changer entre "EMPLOYE", "GESTIONNAIRE" et "ADMIN" pour tester les accès
window.show()
app.exec()
