from PyQt6.QtWidgets import QApplication
from windowConnexion import WindowConnexion


app = QApplication([])

app.setStyleSheet("""
    QPushButton {
        min-width : 120px;
        min-height : 15px;
        max-width : 160px;    
    }
""")

window = WindowConnexion()
window.show()

app.exec()