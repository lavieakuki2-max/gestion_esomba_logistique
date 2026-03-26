from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                               QTableWidget, QTableWidgetItem, QHeaderView, QDialog, 
                               QFormLayout, QLineEdit, QMessageBox, QLabel, QStyle, QDateEdit, QFrame, QGridLayout, QGraphicsDropShadowEffect, QStackedWidget)
from PySide6.QtCore import Qt, QDate, QSize
from PySide6.QtGui import QColor, QIcon
import os
from database import get_db_connection

class Clients(QWidget):
    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        self.setObjectName("ClientsPage")
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(30, 20, 30, 30)
        self.main_layout.setSpacing(25)
        
        # Header Area
        header_layout = QHBoxLayout()
        self.page_title = QLabel("Clients & Facturation")
        self.page_title.setStyleSheet("font-size: 24px; font-weight: bold; color: #1e293b;")
        header_layout.addWidget(self.page_title)
        header_layout.addStretch()
        
        # Search & Action Icons
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Rechercher...")
        self.search_input.setFixedWidth(250)
        self.search_input.setFixedHeight(40)
        self.search_input.setStyleSheet("border-radius: 8px; border: 1px solid #e2e8f0; padding-left: 10px; background: white;")
        self.search_input.textChanged.connect(self.load_data)
        header_layout.addWidget(self.search_input)
        
        icon_btn_style = "background: white; border-radius: 8px; border: 1px solid #e2e8f0; padding: 5px;"
        self.btn_search_icon = QPushButton()
        self.btn_search_icon.setIcon(self.style().standardIcon(QStyle.SP_FileDialogContentsView))
        self.btn_search_icon.setFixedSize(40, 40)
        self.btn_search_icon.setStyleSheet(icon_btn_style)
        self.btn_search_icon.clicked.connect(self.load_data)
        header_layout.addWidget(self.btn_search_icon)
        
        self.btn_user_icon = QPushButton()
        self.btn_user_icon.setIcon(self.style().standardIcon(QStyle.SP_FileDialogNewFolder))
        self.btn_user_icon.setFixedSize(40, 40)
        self.btn_user_icon.setStyleSheet(icon_btn_style)
        self.btn_user_icon.setToolTip("Ajouter un nouveau client")
        self.btn_user_icon.clicked.connect(self.open_add_client_dialog)
        header_layout.addWidget(self.btn_user_icon)
        
        self.main_layout.addLayout(header_layout)
        
        # View Toggle (Tabs)
        self.toggle_layout = QHBoxLayout()
        self.toggle_layout.setSpacing(20)
        
        self.btn_dashboard_view = QPushButton("Tableau de Bord")
        self.btn_dashboard_view.setCheckable(True)
        self.btn_dashboard_view.setChecked(True)
        self.btn_dashboard_view.setAutoExclusive(True)
        self.btn_dashboard_view.setProperty("class", "TabButton")
        self.btn_dashboard_view.clicked.connect(lambda: self.switch_view(0))
        
        self.btn_list_view = QPushButton("Tous les Clients")
        self.btn_list_view.setCheckable(True)
        self.btn_list_view.setAutoExclusive(True)
        self.btn_list_view.setProperty("class", "TabButton")
        self.btn_list_view.clicked.connect(lambda: self.switch_view(1))
        
        self.toggle_layout.addWidget(self.btn_dashboard_view)
        self.toggle_layout.addWidget(self.btn_list_view)
        self.toggle_layout.addStretch()
        
        self.main_layout.addLayout(self.toggle_layout)
        
        # Stacked Widget for Views
        self.content_stack = QStackedWidget()
        
        # --- 1. DASHBOARD VIEW ---
        self.dashboard_widget = QWidget()
        self.dashboard_layout = QVBoxLayout(self.dashboard_widget)
        self.dashboard_layout.setContentsMargins(0, 0, 0, 0)
        
        # Main Dashboard Content (Split)
        content_layout = QHBoxLayout()
        content_layout.setSpacing(25)
        
        # --- LEFT COLUMN ---
        left_layout = QVBoxLayout()
        left_layout.setSpacing(25)
        
        # Client Info Card
        self.client_card = QFrame()
        self.client_card.setObjectName("ClientCard")
        info_card_layout = QVBoxLayout(self.client_card)
        info_card_layout.setContentsMargins(25, 25, 25, 25)
        
        self.lbl_name = QLabel("Sélectionnez un client")
        self.lbl_name.setObjectName("ClientName")
        info_card_layout.addWidget(self.lbl_name)
        
        self.lbl_email = QLabel("Email: ---")
        self.lbl_email.setObjectName("ClientDetail")
        info_card_layout.addWidget(self.lbl_email)
        
        self.lbl_phone = QLabel("Téléphone: ---")
        self.lbl_phone.setObjectName("ClientDetail")
        info_card_layout.addWidget(self.lbl_phone)
        
        self.lbl_finance = QLabel("Restant Dû : 0 €  |  Encaissé : 0 €")
        self.lbl_finance.setStyleSheet("font-weight: bold; color: #10b981; margin-top: 10px; font-size: 14px;")
        info_card_layout.addWidget(self.lbl_finance)
        
        self._add_shadow(self.client_card)
        left_layout.addWidget(self.client_card)
        
        # History Card
        self.history_card = QFrame()
        self.history_card.setObjectName("HistoryCard")
        history_layout = QVBoxLayout(self.history_card)
        history_layout.setContentsMargins(25, 25, 25, 25)
        
        hist_title = QLabel("Historique")
        hist_title.setObjectName("HistoryTitle")
        history_layout.addWidget(hist_title)
        
        self.lbl_recent_purchase = QLabel("Achat: ---")
        self.lbl_recent_purchase.setObjectName("ClientDetail")
        history_layout.addWidget(self.lbl_recent_purchase)
        
        self.lbl_recent_rental = QLabel("Location: ---")
        self.lbl_recent_rental.setObjectName("ClientDetail")
        history_layout.addWidget(self.lbl_recent_rental)
        
        self._add_shadow(self.history_card)
        left_layout.addWidget(self.history_card)
        
        content_layout.addLayout(left_layout, 1)
        
        # --- RIGHT COLUMN ---
        self.invoice_card = QFrame()
        self.invoice_card.setObjectName("UnpaidInvoiceCard")
        right_layout = QVBoxLayout(self.invoice_card)
        right_layout.setContentsMargins(25, 25, 25, 25)
        
        inv_title = QLabel("Dossier Financier & Devis")
        inv_title.setObjectName("InvoiceTitle")
        right_layout.addWidget(inv_title)
        
        self.mini_table = QTableWidget()
        self.mini_table.setObjectName("MiniTable")
        self.mini_table.setColumnCount(4)
        self.mini_table.setHorizontalHeaderLabels(["Date", "Type", "Montant", "Statut"])
        self.mini_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.mini_table.verticalHeader().setVisible(False)
        self.mini_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.mini_table.setShowGrid(False)
        right_layout.addWidget(self.mini_table)
        
        self.gen_invoice_btn = QPushButton("Voir tous les paiements")
        self.gen_invoice_btn.setObjectName("ActionBlueButton")
        self.gen_invoice_btn.setFixedHeight(50)
        self.gen_invoice_btn.clicked.connect(self.go_to_invoices)
        right_layout.addWidget(self.gen_invoice_btn)
        
        mentions = QLabel("Mentions légales : toute facture impayée\nentraîne des frais supplémentaires...")
        mentions.setStyleSheet("font-size: 11px; color: #94a3b8; margin-top: 10px;")
        right_layout.addWidget(mentions)
        
        self._add_shadow(self.invoice_card)
        content_layout.addWidget(self.invoice_card, 1)
        
        self.dashboard_layout.addLayout(content_layout)
        self.content_stack.addWidget(self.dashboard_widget)
        
        # --- 2. LIST VIEW ---
        self.list_widget = QFrame()
        self.list_widget.setObjectName("WhiteCard")
        self.list_layout = QVBoxLayout(self.list_widget)
        self.list_layout.setContentsMargins(20, 20, 20, 20)
        
        self.full_table = QTableWidget()
        self.full_table.setColumnCount(5)
        self.full_table.setHorizontalHeaderLabels(["ID", "Nom & Prénom", "Email", "Téléphone", "Actions"])
        
        # Table Header Styling & Sizing
        header = self.full_table.horizontalHeader()
        header.setSectionResizeMode(QHeaderView.Interactive)
        header.setStretchLastSection(False)
        header.setSectionResizeMode(0, QHeaderView.Fixed) # ID
        header.setSectionResizeMode(1, QHeaderView.Stretch) # Name
        header.setSectionResizeMode(2, QHeaderView.Stretch) # Email
        header.setSectionResizeMode(3, QHeaderView.Stretch) # Phone
        header.setSectionResizeMode(4, QHeaderView.Fixed) # Actions
        
        self.full_table.setColumnWidth(0, 50)
        self.full_table.setColumnWidth(4, 350)
        
        self.full_table.verticalHeader().setVisible(False)
        self.full_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.full_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.full_table.setShowGrid(False)
        self.list_layout.addWidget(self.full_table)
        
        self.content_stack.addWidget(self.list_widget)
        
        self.main_layout.addWidget(self.content_stack)

    def _add_shadow(self, widget):
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 20))
        widget.setGraphicsEffect(shadow)

    def switch_view(self, index):
        self.content_stack.setCurrentIndex(index)
        self.load_data()

    def go_to_invoices(self):
        if self.main_window:
            self.main_window.switch_page("payments")

    def load_data(self, *args):
        if self.content_stack.currentIndex() == 0:
            self.load_dashboard_data()
        else:
            self.load_list_data()

    def load_dashboard_data(self):
        search_text = self.search_input.text()
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get the targeted client
        if search_text:
            query = "SELECT * FROM clients WHERE name LIKE ? OR first_name LIKE ? OR email LIKE ? OR phone LIKE ? LIMIT 1"
            cursor.execute(query, (f'%{search_text}%', f'%{search_text}%', f'%{search_text}%', f'%{search_text}%'))
        else:
            cursor.execute("SELECT * FROM clients ORDER BY id DESC LIMIT 1")
            
        client = cursor.fetchone()
        
        if client:
            client_id = client['id']
            self.lbl_name.setText(client['name'])
            self.lbl_email.setText(f"Email: {client['email']}")
            self.lbl_phone.setText(f"Téléphone: {client['phone']}")
            
            # Load Recent Activity (History)
            cursor.execute("""
                SELECT 'Vente' as type, v.brand, v.model, s.date as date
                FROM sales s
                JOIN vehicles v ON s.vehicle_id = v.id
                WHERE s.client_id = ?
                UNION ALL
                SELECT 'Location' as type, v.brand, v.model, r.start_date as date
                FROM rentals r
                JOIN vehicles v ON r.vehicle_id = v.id
                WHERE r.client_id = ?
                ORDER BY date DESC LIMIT 2
            """, (client_id, client_id))
            history_rows = cursor.fetchall()
            
            recent_purchase = "Achat: Aucun"
            recent_rental = "Location: Aucune"
            
            for h in history_rows:
                if h['type'] == 'Vente':
                    recent_purchase = f"Achat: {h['brand']} {h['model']}"
                else:
                    recent_rental = f"Location: {h['brand']} {h['model']}"
            
            self.lbl_recent_purchase.setText(recent_purchase)
            self.lbl_recent_rental.setText(recent_rental)
            
            # Load Client Documents (Quotes, Invoices)
            cursor.execute("""
                SELECT id, date, type, amount, status 
                FROM invoices 
                WHERE client_id = ?
                ORDER BY date DESC LIMIT 8
            """, (client_id,))
            invoices = cursor.fetchall()
            
            # Compute real stats
            cursor.execute('''
                SELECT SUM(i.amount - IFNULL((SELECT SUM(amount) FROM payments WHERE invoice_id = i.id), 0)) as unpaid_total 
                FROM invoices i WHERE client_id = ? AND status IN ('Unpaid', 'Partial', 'Impayé')
            ''', (client_id,))
            unpaid_row = cursor.fetchone()
            unpaid_total = unpaid_row['unpaid_total'] if unpaid_row and unpaid_row['unpaid_total'] else 0
            
            cursor.execute('''
                SELECT SUM(p.amount) as paid_total
                FROM payments p JOIN invoices i ON p.invoice_id = i.id WHERE i.client_id = ?
            ''', (client_id,))
            paid_row = cursor.fetchone()
            paid_total = paid_row['paid_total'] if paid_row and paid_row['paid_total'] else 0
            
            self.lbl_finance.setText(f"Restant Dû : {unpaid_total:,.0f} €  |  Encaissé : {paid_total:,.0f} €".replace(",", "."))
            if unpaid_total > 0:
                self.lbl_finance.setStyleSheet("font-weight: bold; color: #ef4444; margin-top: 10px; font-size: 14px;")
            else:
                self.lbl_finance.setStyleSheet("font-weight: bold; color: #10b981; margin-top: 10px; font-size: 14px;")

            self.mini_table.setRowCount(0)
            for i in invoices:
                row = self.mini_table.rowCount()
                self.mini_table.insertRow(row)
                self.mini_table.setItem(row, 0, QTableWidgetItem(str(i['date'])))
                self.mini_table.setItem(row, 1, QTableWidgetItem(str(i['type'])))
                
                amt_item = QTableWidgetItem(f"{i['amount']:,.0f} €".replace(",", "."))
                amt_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.mini_table.setItem(row, 2, amt_item)
                
                doc_type = i['type']
                inv_id = i['id']
                amount = i['amount']
                
                if doc_type == 'Devis' or doc_type == 'Brouillon':
                    status = "Devis"
                    color = "#f59e0b"
                else:
                    cursor.execute("SELECT SUM(amount) FROM payments WHERE invoice_id = ?", (inv_id,))
                    paid = cursor.fetchone()[0] or 0
                    if paid >= amount:
                        status = "Payé"
                        color = "#10b981"
                    elif paid > 0:
                        status = "Partiel"
                        color = "#f59e0b"
                    else:
                        status = "Impayé"
                        color = "#ef4444"
                
                badge = QLabel(status)
                badge.setStyleSheet(f"color: white; background-color: {color}; border-radius: 4px; padding: 2px 6px; font-weight: bold; font-size: 11px;")
                badge.setAlignment(Qt.AlignCenter)
                badge_widget = QWidget()
                l = QHBoxLayout(badge_widget)
                l.setContentsMargins(5, 2, 5, 2)
                l.addWidget(badge)
                self.mini_table.setCellWidget(row, 3, badge_widget)
        else:
            self.lbl_name.setText("Client non trouvé")
            self.lbl_email.setText("Email: ---")
            self.lbl_phone.setText("Téléphone: ---")
            self.lbl_finance.setText("Restant Dû : 0 €  |  Encaissé : 0 €")
            self.lbl_finance.setStyleSheet("font-weight: bold; color: #10b981; margin-top: 10px; font-size: 14px;")
            self.lbl_recent_purchase.setText("Achat: ---")
            self.lbl_recent_rental.setText("Location: ---")
            self.mini_table.setRowCount(0)
            
        conn.close()

    def load_list_data(self):
        search_text = self.search_input.text()
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM clients"
        params = []
        if search_text:
            query += " WHERE name LIKE ? OR first_name LIKE ? OR email LIKE ? OR phone LIKE ?"
            params = [f'%{search_text}%', f'%{search_text}%', f'%{search_text}%', f'%{search_text}%']
        
        query += " ORDER BY name ASC"
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        self.full_table.setRowCount(0)
        for row_idx, row in enumerate(rows):
            self.full_table.insertRow(row_idx)
            self.full_table.setRowHeight(row_idx, 50)
            
            client_id = row['id']
            first_name = row['first_name'] if row['first_name'] else ""
            full_name = f"{row['name']} {first_name}"
            
            self.full_table.setItem(row_idx, 0, QTableWidgetItem(str(client_id)))
            self.full_table.setItem(row_idx, 1, QTableWidgetItem(full_name))
            self.full_table.setItem(row_idx, 2, QTableWidgetItem(row['email'] or "---"))
            self.full_table.setItem(row_idx, 3, QTableWidgetItem(row['phone'] or "---"))
            
            # Actions Cell
            actions_widget = QWidget()
            actions_layout = QHBoxLayout(actions_widget)
            actions_layout.setContentsMargins(10, 5, 10, 5)
            actions_layout.setSpacing(8)
            
            button_style_base = """
                QPushButton {
                    border-radius: 6px;
                    padding: 5px 12px;
                    font-weight: bold;
                    font-size: 12px;
                    border: none;
                }
            """
            
            # View Detailed Btn
            btn_view = QPushButton(" Voir")
            btn_view.setIcon(self.style().standardIcon(QStyle.SP_FileDialogInfoView))
            btn_view.setFixedHeight(34)
            btn_view.setStyleSheet(button_style_base + """
                QPushButton { background-color: #e0f2fe; color: #0369a1; }
                QPushButton:hover { background-color: #bae6fd; }
            """)
            btn_view.clicked.connect(lambda checked, n=row['name']: self.view_client_details(n))
            
            # Edit Btn
            btn_edit = QPushButton(" Modifier")
            btn_edit.setIcon(self.style().standardIcon(QStyle.SP_FileDialogDetailedView))
            btn_edit.setFixedHeight(34)
            btn_edit.setStyleSheet(button_style_base + """
                QPushButton { background-color: #fef3c7; color: #92400e; }
                QPushButton:hover { background-color: #fde68a; }
            """)
            btn_edit.clicked.connect(lambda checked, cid=client_id: self.edit_client_by_id(cid))
            
            # Delete Btn
            btn_delete = QPushButton(" Supprimer")
            btn_delete.setIcon(self.style().standardIcon(QStyle.SP_TrashIcon))
            btn_delete.setFixedHeight(34)
            btn_delete.setStyleSheet(button_style_base + """
                QPushButton { background-color: #fee2e2; color: #991b1b; }
                QPushButton:hover { background-color: #fecaca; }
            """)
            btn_delete.clicked.connect(lambda checked, cid=client_id: self.delete_client_by_id(cid))
            
            actions_layout.addWidget(btn_view)
            actions_layout.addWidget(btn_edit)
            actions_layout.addWidget(btn_delete)
            actions_layout.setAlignment(Qt.AlignCenter)
            
            self.full_table.setCellWidget(row_idx, 4, actions_widget)
            
        conn.close()

    def view_client_details(self, name):
        self.search_input.setText(name)
        self.btn_dashboard_view.setChecked(True)
        self.switch_view(0)

    def open_client_history(self, client_id, client_name):
        dialog = ClientDocumentsDialog(self, client_id, client_name)
        dialog.exec()

    def edit_client_by_id(self, client_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM clients WHERE id=?", (client_id,))
        client_data = cursor.fetchone()
        conn.close()
        
        if client_data:
            dialog = AddClientDialog(self, client_data)
            if dialog.exec():
                self.load_data()

    def delete_client_by_id(self, client_id):
        reply = QMessageBox.question(self, "Confirmer", "Voulez-vous vraiment supprimer ce client ?",
                                   QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM clients WHERE id=?", (client_id,))
            conn.commit()
            conn.close()
            self.load_data()

    def open_add_client_dialog(self):
        dialog = AddClientDialog(self)
        if dialog.exec():
            self.load_data()


class AddClientDialog(QDialog):
    def __init__(self, parent=None, client_data=None):
        super().__init__(parent)
        self.client_data = client_data
        self.setWindowTitle("Modifier un Locataire" if client_data else "Ajouter un Locataire")
        self.setFixedSize(350, 400)
        self.setup_ui()
        if client_data:
            self.fill_data()
        
    def setup_ui(self):
        layout = QFormLayout(self)
        
        self.last_name_input = QLineEdit()
        layout.addRow("Nom:", self.last_name_input)

        self.first_name_input = QLineEdit()
        layout.addRow("Prénom:", self.first_name_input)
        
        self.email_input = QLineEdit()
        layout.addRow("Email:", self.email_input)
        
        self.phone_input = QLineEdit()
        layout.addRow("Téléphone:", self.phone_input)
        
        self.address_input = QLineEdit()
        layout.addRow("Adresse:", self.address_input)

        self.license_num_input = QLineEdit()
        layout.addRow("N° Permis:", self.license_num_input)

        self.license_expiry_input = QDateEdit()
        self.license_expiry_input.setDate(QDate.currentDate().addYears(5))
        self.license_expiry_input.setCalendarPopup(True)
        layout.addRow("Expiration Permis:", self.license_expiry_input)
        
        self.save_btn = QPushButton("Enregistrer")
        self.save_btn.setObjectName("PrimaryButton")
        self.save_btn.clicked.connect(self.save_client)
        layout.addRow(self.save_btn)

    def fill_data(self):
        if self.client_data:
            data = dict(self.client_data)
            self.last_name_input.setText(data.get('name', ""))
            self.first_name_input.setText(data.get('first_name', ""))
            self.email_input.setText(data.get('email', ""))
            self.phone_input.setText(data.get('phone', ""))
            self.address_input.setText(data.get('address', ""))
            self.license_num_input.setText(data.get('license_num', ""))
            if data.get('license_expiry'):
                self.license_expiry_input.setDate(QDate.fromString(data['license_expiry'], "yyyy-MM-dd"))
        
    def save_client(self):
        name = self.last_name_input.text()
        first_name = self.first_name_input.text()
        email = self.email_input.text()
        phone = self.phone_input.text()
        address = self.address_input.text()
        license_num = self.license_num_input.text()
        license_expiry = self.license_expiry_input.date().toString("yyyy-MM-dd")
        
        if not name:
            QMessageBox.warning(self, "Erreur", "Le nom est obligatoire.")
            return
            
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if self.client_data:
            cursor.execute('''
                UPDATE clients SET name=?, first_name=?, email=?, phone=?, address=?, license_num=?, license_expiry=?
                WHERE id=?
            ''', (name, first_name, email, phone, address, license_num, license_expiry, self.client_data['id']))
        else:
            cursor.execute('''
                INSERT INTO clients (name, first_name, email, phone, address, license_num, license_expiry)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (name, first_name, email, phone, address, license_num, license_expiry))
            
        conn.commit()
        conn.close()
        
        if self.main_window:
            self.main_window.refresh_all()
            
        self.accept()

class ClientDocumentsDialog(QDialog):
    def __init__(self, parent=None, client_id=None, client_name=""):
        super().__init__(parent)
        self.client_id = client_id
        self.client_name = client_name
        self.setWindowTitle(f"Historique : {client_name}")
        self.setMinimumSize(700, 450)
        self.setup_ui()
        self.load_documents()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        header = QLabel(f"Documents pour {self.client_name}")
        header.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(header)
        
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Date", "Type", "Montant", "Statut", "Actions"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.table)
        
        close_btn = QPushButton("Fermer")
        close_btn.clicked.connect(self.close)
        close_btn.setFixedWidth(100)
        layout.addWidget(close_btn, alignment=Qt.AlignRight)

    def load_documents(self):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, date, type, amount, status, filepath 
            FROM invoices 
            WHERE client_id = ? 
            ORDER BY date DESC
        """, (self.client_id,))
        rows = cursor.fetchall()
        conn.close()
        
        self.table.setRowCount(0)
        for row_idx, row in enumerate(rows):
            self.table.insertRow(row_idx)
            self.table.setItem(row_idx, 0, QTableWidgetItem(str(row['date'])))
            self.table.setItem(row_idx, 1, QTableWidgetItem(str(row['type'])))
            self.table.setItem(row_idx, 2, QTableWidgetItem(f"{row['amount']} €"))
            
            status_item = QTableWidgetItem(str(row['status']))
            if row['status'] == "Paid" or row['status'] == "Payé":
                status_item.setForeground(Qt.darkGreen)
            else:
                status_item.setForeground(Qt.red)
            self.table.setItem(row_idx, 3, status_item)
            
            # Actions
            path = row['filepath']
            if path and os.path.exists(path):
                view_btn = QPushButton("Ouvrir PDF")
                view_btn.setStyleSheet("background: #f1f2f6; border-radius: 4px; padding: 4px;")
                view_btn.clicked.connect(lambda checked, p=path: self.open_pdf(p))
                self.table.setCellWidget(row_idx, 4, view_btn)
            else:
                self.table.setItem(row_idx, 4, QTableWidgetItem("N/A"))

    def open_pdf(self, path):
        try:
            os.startfile(path)
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Impossible d'ouvrir le fichier : {str(e)}")
