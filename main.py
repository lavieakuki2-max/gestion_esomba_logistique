import sys
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                               QHBoxLayout, QPushButton, QLabel, QFrame, QStackedWidget,
                               QDialog, QLineEdit, QMessageBox, QStyle)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QIcon, QPixmap

# Import modules
from modules.dashboard import Dashboard
from modules.fleet import Fleet
from modules.sales import Sales
from modules.rentals import Rentals
from modules.clients import Clients
from modules.settings import Settings
from modules.documents import Documents
from modules.payments import Payments
from modules.expenses import Expenses

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ESOMBA MANAGER")
        self.resize(1200, 800)
        
        # Load Styles
        with open("styles.qss", "r") as f:
            self.setStyleSheet(f.read())
            
        self.setup_ui()
        
    def setup_ui(self):
        # Main Layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        self.sidebar = QFrame()
        self.sidebar.setObjectName("Sidebar")
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(0, 20, 0, 20)
        sidebar_layout.setSpacing(10)
        
        # App Logo/Title in Sidebar
        self.logo_label = QLabel()
        # We can use a standard icon if image is not available, but let's style the text for now
        app_title = QLabel("Gestion\nEsomba")
        app_title.setObjectName("SidebarTitle")
        app_title.setStyleSheet("color: white; font-size: 22px; font-weight: bold; padding: 20px 25px; line-height: 1.2;")
        sidebar_layout.addWidget(app_title)
        
        # Navigation Buttons
        self.nav_buttons = {}
        # (Label, Name, Icon Standard Pixmap)
        buttons = [
            ("Dashboard", "dashboard", QStyle.SP_ComputerIcon),
            ("Parc Auto", "fleet", QStyle.SP_DriveCDIcon),
            ("Ventes", "sales", QStyle.SP_FileDialogDetailedView),
            ("Locations", "rentals", QStyle.SP_DirHomeIcon),
            ("Clients", "clients", QStyle.SP_FileDialogListView),
            ("Paiements", "payments", QStyle.SP_DialogApplyButton),
            ("Documents", "documents", QStyle.SP_FileIcon),
            ("Dépenses", "expenses", QStyle.SP_MessageBoxWarning),
            ("Paramètres", "settings", QStyle.SP_BrowserReload)
        ]
        
        for text, name, icon_type in buttons:
            btn = QPushButton(text)
            btn.setObjectName("SidebarButton")
            btn.setIcon(self.style().standardIcon(icon_type))
            btn.setIconSize(QSize(24, 24))
            btn.setCheckable(True)
            btn.setAutoExclusive(True)
            btn.clicked.connect(lambda checked, n=name: self.switch_page(n))
            sidebar_layout.addWidget(btn)
            self.nav_buttons[name] = btn
            
        sidebar_layout.addStretch()
        
        # Version Info
        version_label = QLabel("v1.0.0")
        version_label.setStyleSheet("color: #7f8c8d; padding: 10px;")
        sidebar_layout.addWidget(version_label, alignment=Qt.AlignCenter)
        
        # Main Content Area
        content_area = QWidget()
        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        # Header
        self.header = QFrame()
        self.header.setObjectName("Header")
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(30, 10, 30, 10)
        
        self.header_title = QLabel("Tableau de bord")
        self.header_title.setObjectName("HeaderTitle")
        header_layout.addWidget(self.header_title)
        
        header_layout.addStretch()
        
        # Header Icons (Search and Profile)
        self.search_header_btn = QPushButton()
        self.search_header_btn.setIcon(self.style().standardIcon(QStyle.SP_FileDialogContentsView))
        self.search_header_btn.setFixedSize(40, 40)
        self.search_header_btn.setStyleSheet("border: none; background: transparent;")
        
        self.profile_header_btn = QPushButton()
        self.profile_header_btn.setIcon(self.style().standardIcon(QStyle.SP_FileDialogListView))
        self.profile_header_btn.setFixedSize(40, 40)
        self.profile_header_btn.setStyleSheet("background-color: #f1f2f6; border-radius: 8px; border: none;")
        
        header_layout.addWidget(self.search_header_btn)
        header_layout.addWidget(self.profile_header_btn)
        
        content_layout.addWidget(self.header)
        
        # Stacked Widget for Pages
        self.pages = QStackedWidget()
        content_layout.addWidget(self.pages)
        
        # Initialize Modules
        self.dashboard_page = Dashboard()
        self.fleet_page = Fleet(self)
        self.sales_page = Sales(self)
        self.rentals_page = Rentals(self)
        self.payments_page = Payments(self)
        self.clients_page = Clients(self)
        self.docs_page = Documents()
        self.expenses_page = Expenses(self)
        self.settings_page = Settings(self)
        
        # Add Modules to Stack
        self.pages.addWidget(self.dashboard_page) # Index 0
        self.pages.addWidget(self.fleet_page)     # Index 1
        self.pages.addWidget(self.sales_page)     # Index 2
        self.pages.addWidget(self.rentals_page)   # Index 3
        self.pages.addWidget(self.payments_page)  # Index 4
        self.pages.addWidget(self.clients_page)   # Index 5
        self.pages.addWidget(self.docs_page)      # Index 6
        self.pages.addWidget(self.expenses_page)  # Index 7
        self.pages.addWidget(self.settings_page)  # Index 8
        
        # Add Sidebar and Content to Main Layout
        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(content_area)
        
        # Set Default Page
        self.nav_buttons["dashboard"].setChecked(True)
        self.switch_page("dashboard")

    def switch_page(self, name):
        # les noms de nos index
        indices = {
            "dashboard": 0,
            "fleet": 1,
            "sales": 2,
            "rentals": 3,
            "payments": 4,
            "clients": 5,
            "documents": 6,
            "expenses": 7,
            "settings": 8
        }
        
        # Mapping des noms de page vers leurs titres d'affichage en français
        display_names = {
            "dashboard": "Tableau de Bord",
            "fleet": "Parc Auto",
            "sales": "Ventes",
            "rentals": "Location",
            "payments": "Paiements",
            "clients": "Clients",
            "documents": "Documents",
            "expenses": "Dépenses",
            "settings": "Paramètres"
        }
        
        if name in indices:
            index = indices[name]
            self.pages.setCurrentIndex(index)
            self.header_title.setText(display_names.get(name, name.title()))
            
            # Auto-refresh data on the current page
            current_widget = self.pages.widget(index)
            if hasattr(current_widget, "load_data"):
                current_widget.load_data()

    def refresh_all(self):
        """Refreshes all pages that have a load_data method."""
        for i in range(self.pages.count()):
            widget = self.pages.widget(i)
            if hasattr(widget, "load_data"):
                widget.load_data()

class LoginDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Connexion - Gestion Esomba Pro")
        self.setFixedSize(400, 350)
        self.setStyleSheet("""
            QDialog { background-color: #2c3e50; }
            QLabel { color: white; font-size: 16px; }
            QLineEdit { padding: 10px; border-radius: 5px; font-size: 14px; }
            QPushButton { 
                background-color: #3498db; color: white; padding: 10px; 
                border-radius: 5px; font-weight: bold; font-size: 16px; 
                border: none;
            }
            QPushButton:hover { background-color: #2980b9; }
        """)
        
        layout = QVBoxLayout(self)
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)
        
        title = QLabel("Bienvenue sur Gestion Esomba Pro")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 20px;")
        layout.addWidget(title)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Nom d'utilisateur")
        layout.addWidget(self.username_input)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Mot de passe")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.returnPressed.connect(self.check_password)
        layout.addWidget(self.password_input)
        
        self.login_btn = QPushButton("SE CONNECTER")
        self.login_btn.clicked.connect(self.check_password)
        layout.addWidget(self.login_btn)
        
    def check_password(self):
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not username or not password:
            QMessageBox.warning(self, "Erreur", "Veuillez entrer un nom d'utilisateur et un mot de passe.")
            return

        import hashlib
        from database import get_db_connection
        
        pwd_hash = hashlib.sha256(password.encode()).hexdigest()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = ? AND password_hash = ?", (username, pwd_hash))
        user = cursor.fetchone()
        conn.close()
        
        if user:
            # You could save user info to a global state or main window here if needed later
            self.accept()
        else:
            QMessageBox.warning(self, "Erreur", "Identifiant ou mot de passe incorrect.")

if __name__ == "__main__":
    from database import init_db
    init_db() # Initialize DB on start
    
    app = QApplication(sys.argv)
    
    # Show Login
    login = LoginDialog()
    if login.exec() == QDialog.Accepted:
        window = MainWindow()
        window.show()
        sys.exit(app.exec())
