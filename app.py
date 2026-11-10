from PyQt6.QtWidgets import QApplication
from windowConnexion import WindowConnexion


app = QApplication([])

app.setStyleSheet("""
    QPushButton {
        min-width : 100px;
        min-height : 15px;
        max-width : 100px;    
    }
""")

window = WindowConnexion()
window.show()

app.exec()