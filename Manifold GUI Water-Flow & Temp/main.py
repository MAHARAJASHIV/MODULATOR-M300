import sys
from PyQt5.QtWidgets import QApplication
from ui_main import MainWindow

app = QApplication(sys.argv)

# SAMEER-themed light SCADA styling
app.setStyleSheet("""
QWidget {
    background-color: #F1F5F9;
    color: #0F172A;
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 13px;
}
QLineEdit {
    background-color: #FFFFFF;
    color: #0F172A;
    border: 1px solid #CBD5E1;
    border-radius: 6px;
    padding: 4px 8px;
}
QLineEdit:focus {
    border: 1.5px solid #0066B2;
}
""")

window = MainWindow()
window.show()

sys.exit(app.exec_())