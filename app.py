from PyQt6.QtWidgets import QApplication
from windowConnexion import WindowConnexion


app = QApplication([])

app.setStyleSheet("""
    QPushButton {
    
        min-width : 120px;
        min-height : 15px;
        max-width : 160px;    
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
""")

window = WindowConnexion()
window.show()

app.exec()