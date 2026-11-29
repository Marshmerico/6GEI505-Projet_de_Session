from windowConnexion import WindowConnexion
import sys
import traceback
import mysql.connector
from PyQt6.QtWidgets import QApplication, QMessageBox



app = QApplication([])

app.setStyleSheet("""
    QPushButton {
    
        min-width : 120px;
        height : 18px;
        max-width : 160px;    
    }
    QPushButton#boutonArborescence {
        min-width : 32px;
        max-width : 32px;
        min-height : 28px;
        max-height : 28px;
        padding : 0px;
    }
        QTableWidget::item:selected {
        background-color: palette(highlight);
        color: palette(highlighted-text);
    }
    QHeaderView::section {
        background-color: palette(button);
        color: palette(button-text);
        font-weight: normal;
        border: 1px solid palette(mid);
        padding: 4px;
    }
    QPushButton#boutonWip {
        background-color: transparent;
        border: none;
        min-width: 22px;
        max-width: 22px;
        min-height: 22px;
        max-height: 22px;
        padding: 0px;
    }
""")

window = WindowConnexion()
window.show()

def gerer_erreur(type_erreur, erreur, trace):
    traceback.print_exception(type_erreur, erreur, trace)   
    if isinstance(erreur, mysql.connector.Error):                             
        message = "La connexion à la base de données est perdue. Vérifiez que le serveur MySQL est démarré"
    else:
        message = f"Une erreur inattendue est survenue :\n{erreur}"
    QMessageBox.critical(None, "Erreur", message)

sys.excepthook = gerer_erreur
app.exec()