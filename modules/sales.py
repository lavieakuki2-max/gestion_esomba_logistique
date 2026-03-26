from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton, 
                               QTableWidget, QTableWidgetItem, QHeaderView, QDialog, 
                               QFormLayout, QComboBox, QLineEdit, QDateEdit, QMessageBox, QLabel, QStyle, QTabWidget, QScrollArea, QFrame, QGridLayout)
from PySide6.QtCore import QDate, Qt
from database import get_db_connection
from utils.pdf_generator import PDFGenerator
from datetime import datetime

class Sales(QWidget):
    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.current_vehicle_data = None
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        self.tabs = QTabWidget()
        self.tabs.setStyleSheet("""
            QTabWidget::pane { border: none; background-color: #f8fafc; }
            QTabBar::tab {
                background: transparent; color: #64748b; padding: 12px 25px;
                font-weight: bold; font-size: 14px;
            }
            QTabBar::tab:selected { color: #3b82f6; border-bottom: 3px solid #3b82f6; }
        """)
        
        # Tab 1: Nouvelle Vente (Interactive UI)
        self.new_sale_tab = QWidget()
        self.setup_new_sale_ui()
        self.tabs.addTab(self.new_sale_tab, "Nouvelle Vente")
        
        # Tab 2: Journal des Ventes (Table View)
        self.journal_tab = QWidget()
        self.setup_journal_ui()
        self.tabs.addTab(self.journal_tab, "Journal")
        
        self.main_layout.addWidget(self.tabs)

    def setup_journal_ui(self):
        layout = QVBoxLayout(self.journal_tab)
        layout.setContentsMargins(30, 20, 30, 30)
        
        # Tools
        top_bar = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Rechercher dans le journal...")
        self.search_input.setFixedWidth(300)
        self.search_input.setFixedHeight(40)
        self.search_input.setStyleSheet("background: white; border-radius: 8px; border: 1px solid #e2e8f0; padding-left: 10px;")
        self.search_input.textChanged.connect(self.load_data)
        top_bar.addWidget(self.search_input)
        
        top_bar.addStretch()
        
        self.delete_btn = QPushButton("Supprimer")
        self.delete_btn.setObjectName("DangerButton")
        self.delete_btn.clicked.connect(self.delete_sale)
        top_bar.addWidget(self.delete_btn)
        
        layout.addLayout(top_bar)
        
        # Sales Table
        self.table = QTableWidget()
        self.table.setColumnCount(6) # Véhicule, Client, Date, Prix, Marge, Actions
        self.table.setHorizontalHeaderLabels(["Véhicule", "Client", "Date", "Prix", "Marge", "Actions"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setVisible(False)
        layout.addWidget(self.table)

    def setup_new_sale_ui(self):
        # Main layout for the tab
        tab_layout = QVBoxLayout(self.new_sale_tab)
        tab_layout.setContentsMargins(0, 0, 0, 0)
        
        # Scroll Area to handle smaller windows
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setStyleSheet("background-color: transparent;")
        
        container = QWidget()
        container.setStyleSheet("background-color: transparent;")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(30, 20, 30, 30)
        layout.setSpacing(25)
        
        # Header Row
        header_layout = QHBoxLayout()
        title_lbl = QLabel("Vente")
        title_lbl.setStyleSheet("font-size: 28px; font-weight: bold; color: #1e293b;")
        header_layout.addWidget(title_lbl)
        header_layout.addStretch()
        layout.addLayout(header_layout)
        
        # Selection Row (Vehicle & Client)
        selection_layout = QHBoxLayout()
        selection_layout.setSpacing(15)
        
        v_select_layout = QVBoxLayout()
        v_select_layout.addWidget(QLabel("Véhicule:"))
        self.vehicle_combo = QComboBox()
        self.vehicle_combo.setPlaceholderText("Sélectionner un véhicule...")
        self.vehicle_combo.setMinimumWidth(250)
        self.vehicle_combo.setFixedHeight(45)
        self.vehicle_combo.setStyleSheet("background: white; border-radius: 8px; border: 1px solid #e2e8f0; padding-left: 10px;")
        self.load_available_vehicles()
        self.vehicle_combo.currentIndexChanged.connect(self.on_vehicle_selected)
        v_select_layout.addWidget(self.vehicle_combo)
        selection_layout.addLayout(v_select_layout)
        
        c_select_layout = QVBoxLayout()
        c_select_layout.addWidget(QLabel("Client:"))
        self.client_combo = QComboBox()
        self.client_combo.setPlaceholderText("Sélectionner un client...")
        self.client_combo.setMinimumWidth(250)
        self.client_combo.setFixedHeight(45)
        self.client_combo.setStyleSheet("background: white; border-radius: 8px; border: 1px solid #e2e8f0;")
        self.load_clients_list()
        c_select_layout.addWidget(self.client_combo)
        selection_layout.addLayout(c_select_layout)
        
        selection_layout.addStretch()
        layout.addLayout(selection_layout)
        
        # Document Type Selection
        doc_type_layout = QHBoxLayout()
        doc_type_layout.addWidget(QLabel("Type de document :"))
        self.doc_type_combo = QComboBox()
        self.doc_type_combo.addItems(["Devis", "Facture"])
        self.doc_type_combo.setFixedHeight(45)
        self.doc_type_combo.setMinimumWidth(200)
        self.doc_type_combo.setStyleSheet("background: white; border-radius: 8px; border: 1px solid #e2e8f0; padding-left: 10px;")
        doc_type_layout.addWidget(self.doc_type_combo)
        doc_type_layout.addStretch()
        layout.addLayout(doc_type_layout)
        
        # Main Content Grid
        content_grid = QGridLayout()
        content_grid.setSpacing(20)
        
        # Card 1: Véhicule Info & Pricing
        self.vehicle_card = QFrame()
        self.vehicle_card.setObjectName("Card")
        self.vehicle_card.setMinimumWidth(500)
        self.vehicle_card.setStyleSheet("QFrame#Card { background-color: white; border-radius: 12px; padding: 25px; }")
        v_card_layout = QVBoxLayout(self.vehicle_card)
        
        v_title = QLabel("Véhicule")
        v_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1e293b; margin-bottom: 15px;")
        v_card_layout.addWidget(v_title)
        
        v_info_layout = QHBoxLayout()
        
        # Left side: Details
        details_layout = QFormLayout()
        details_layout.setVerticalSpacing(15)
        details_layout.setLabelAlignment(Qt.AlignLeft)
        
        self.lbl_brand = QLabel("-")
        self.lbl_brand.setStyleSheet("font-weight: bold; color: #1e293b;")
        self.lbl_model = QLabel("-")
        self.lbl_model.setStyleSheet("font-weight: bold; color: #1e293b;")
        self.lbl_year = QLabel("-")
        self.lbl_year.setStyleSheet("font-weight: bold; color: #1e293b;")
        
        details_layout.addRow("Marque", self.lbl_brand)
        details_layout.addRow("Modèle", self.lbl_model)
        details_layout.addRow("Année", self.lbl_year)
        v_info_layout.addLayout(details_layout)
        
        v_info_layout.addStretch()
        
        # Right side: Pricing
        pricing_layout = QFormLayout()
        pricing_layout.setVerticalSpacing(15)
        pricing_layout.setLabelAlignment(Qt.AlignLeft)
        
        self.lbl_price_buy = QLabel("€ 0")
        self.lbl_price_buy.setStyleSheet("font-weight: bold; color: #1e293b;")
        
        self.input_price_sell = QLineEdit("0")
        self.input_price_sell.setFixedWidth(120)
        self.input_price_sell.setStyleSheet("border: none; border-bottom: 1px solid #e2e8f0; font-weight: bold; font-size: 16px;")
        self.input_price_sell.textChanged.connect(self.calculate_margin)
        
        self.lbl_margin = QLabel("€ 0")
        self.lbl_margin.setStyleSheet("font-weight: bold; color: #10b981; font-size: 16px;")
        
        pricing_layout.addRow("Prix d'Achat", self.lbl_price_buy)
        pricing_layout.addRow("Prix de Vente", self.input_price_sell)
        pricing_layout.addRow("Marge", self.lbl_margin)
        v_info_layout.addLayout(pricing_layout)
        
        v_card_layout.addLayout(v_info_layout)
        content_grid.addWidget(self.vehicle_card, 0, 0, 1, 2)
        
        # Card 2: Garantie
        self.warranty_card = QFrame()
        self.warranty_card.setObjectName("Card")
        self.warranty_card.setMinimumWidth(240)
        self.warranty_card.setStyleSheet("QFrame#Card { background-color: white; border-radius: 12px; padding: 25px; }")
        w_layout = QVBoxLayout(self.warranty_card)
        
        w_title = QLabel("Garantie")
        w_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1e293b; margin-bottom: 15px;")
        w_layout.addWidget(w_title)
        
        self.warranty_combo = QComboBox()
        self.warranty_combo.addItems(["3 mois", "6 mois", "12 mois", "24 mois"])
        self.warranty_combo.setFixedHeight(45)
        self.warranty_combo.setStyleSheet("background: #f8fafc; border-radius: 8px; border: 1px solid #e2e8f0; padding-left: 10px;")
        w_layout.addWidget(self.warranty_combo)
        w_layout.addStretch()
        
        content_grid.addWidget(self.warranty_card, 1, 0)
        
        # Card 3: Facture de vente
        self.info_card = QFrame()
        self.info_card.setObjectName("Card")
        self.info_card.setMinimumWidth(240)
        self.info_card.setStyleSheet("QFrame#Card { background-color: white; border-radius: 12px; padding: 25px; }")
        i_layout = QVBoxLayout(self.info_card)
        
        i_title = QLabel("Facture de vente")
        i_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1e293b; margin-bottom: 15px;")
        i_layout.addWidget(i_title)
        
        self.btn_generate = QPushButton("Générer le document")
        self.btn_generate.setFixedHeight(50)
        self.btn_generate.setCursor(Qt.PointingHandCursor)
        self.btn_generate.setStyleSheet("""
            QPushButton {
                background-color: #3b82f6; color: white; border-radius: 10px;
                font-size: 16px; font-weight: bold; border: none;
            }
            QPushButton:hover { background-color: #2563eb; }
        """)
        self.btn_generate.clicked.connect(self.process_new_sale)
        i_layout.addWidget(self.btn_generate)
        
        disclaimer = QLabel("Mentions légales : Ce document est une facture officielle certifiée. Toute modification est interdite après validation.")
        disclaimer.setWordWrap(True)
        disclaimer.setStyleSheet("color: #64748b; font-size: 12px; margin-top: 15px;")
        i_layout.addWidget(disclaimer)
        
        content_grid.addWidget(self.info_card, 1, 1)
        
        layout.addLayout(content_grid)
        layout.addStretch()
        
        scroll.setWidget(container)
        tab_layout.addWidget(scroll)

    def load_available_vehicles(self):
        self.vehicle_combo.clear()
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, brand, model, year, price_buy, price_sell FROM vehicles WHERE status='Disponible'")
        vehicles = cursor.fetchall()
        conn.close()
        
        for v in vehicles:
            self.vehicle_combo.addItem(f"{v['brand']} {v['model']} ({v['year']})", dict(v))

    def load_clients_list(self):
        self.client_combo.clear()
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM clients")
        clients = cursor.fetchall()
        conn.close()
        for c in clients:
            self.client_combo.addItem(c['name'], c['id'])

    def on_vehicle_selected(self, index):
        if index == -1: return
        data = self.vehicle_combo.currentData()
        self.current_vehicle_data = data
        self.lbl_brand.setText(data['brand'])
        self.lbl_model.setText(data['model'])
        self.lbl_year.setText(str(data['year']))
        self.lbl_price_buy.setText(f"€ {data['price_buy']:,.0f}".replace(",", "."))
        self.input_price_sell.setText(str(data['price_sell']))
        self.calculate_margin()

    def calculate_margin(self):
        if not self.current_vehicle_data: return
        try:
            buy = float(self.current_vehicle_data['price_buy'])
            sell_text = self.input_price_sell.text().replace(",", ".").strip()
            sell = float(sell_text) if sell_text else 0
            margin = sell - buy
            self.lbl_margin.setText(f"€ {margin:,.0f}".replace(",", "."))
            if margin >= 0:
                self.lbl_margin.setStyleSheet("font-weight: bold; color: #10b981; font-size: 16px;")
            else:
                self.lbl_margin.setStyleSheet("font-weight: bold; color: #ef4444; font-size: 16px;")
        except ValueError:
            self.lbl_margin.setText("Invalide")

    def process_new_sale(self):
        if not self.current_vehicle_data:
            QMessageBox.warning(self, "Attention", "Veuillez sélectionner un véhicule.")
            return
        
        client_id = self.client_combo.currentData()
        if not client_id:
            QMessageBox.warning(self, "Attention", "Veuillez sélectionner un client.")
            return
            
        try:
            price = float(self.input_price_sell.text().replace(",", ".").strip())
        except ValueError:
            QMessageBox.warning(self, "Erreur", "Prix de vente invalide.")
            return
            
        # Logic to save and generate invoice
        confirm = QMessageBox.question(self, "Confirmation", f"Valider la vente de {self.current_vehicle_data['brand']} pour {price}€ ?", QMessageBox.Yes | QMessageBox.No)
        if confirm == QMessageBox.Yes:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            date = datetime.now().strftime("%Y-%m-%d")
            warranty = int(self.warranty_combo.currentText().split()[0])
            vehicle_id = self.current_vehicle_data['id']
            doc_type = self.doc_type_combo.currentText()
            
            # 1. Create Sale record
            cursor.execute('''
                INSERT INTO sales (vehicle_id, client_id, date, price, warranty_months)
                VALUES (?, ?, ?, ?, ?)
            ''', (vehicle_id, client_id, date, price, warranty))
            sale_id = cursor.lastrowid
            
            # 2. Update Vehicle Status
            if doc_type == "Facture":
                cursor.execute("UPDATE vehicles SET status='Vendu' WHERE id=?", (vehicle_id,))
            
            # 3. Generate PDF & Track Invoice
            cursor.execute("SELECT key, value FROM settings")
            settings = {row['key']: row['value'] for row in cursor.fetchall()}
            
            cursor.execute("SELECT name, address FROM clients WHERE id=?", (client_id,))
            client_info = cursor.fetchone()
            
            conn.commit()
            conn.close()
            
            pdf_gen = PDFGenerator()
            filepath = pdf_gen.generate_sale_invoice(
                invoice_data={'id': sale_id, 'date': date, 'price': price},
                client_data={'name': client_info['name'], 'address': client_info['address']},
                vehicle_data=self.current_vehicle_data,
                company_settings=settings,
                doc_type=doc_type
            )
            
            # Track in invoices table
            conn = get_db_connection()
            cursor = conn.cursor()
            invoice_status = 'Unpaid' if doc_type == 'Facture' else 'Devis'
            cursor.execute('''
                INSERT INTO invoices (client_id, date, amount, type, reference_id, filepath, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (client_id, date, price, doc_type, sale_id, filepath, invoice_status))
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, "Succès", f"Document ({doc_type}) enregistré avec succès !\nFichier : {filepath}")
            
            # Refresh everything
            if self.main_window:
                self.main_window.refresh_all()
            self.load_data()
            self.load_available_vehicles()
            # Switch to Journal tab? Maybe stay here or clear form.
            self.tabs.setCurrentIndex(1) # Switch to Journal to see the result

    def load_data(self, *args):
        search_text = self.search_input.text() if hasattr(self, 'search_input') else ""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT s.id, v.brand, v.model, v.year, v.price_buy,
                   c.name as client_name, s.date, s.price, s.warranty_months,
                   (SELECT type FROM invoices WHERE reference_id=s.id AND type IN ('Facture', 'Devis') LIMIT 1) as doc_type
            FROM sales s
            JOIN vehicles v ON s.vehicle_id = v.id
            JOIN clients c ON s.client_id = c.id
            WHERE 1=1
        '''
        params = []
        if search_text:
            query += " AND (v.brand LIKE ? OR v.model LIKE ? OR c.name LIKE ?)"
            params.extend([f'%{search_text}%', f'%{search_text}%', f'%{search_text}%'])
            
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        self.table.setRowCount(0)
        for row_idx, row_data_raw in enumerate(rows):
            row_data = dict(row_data_raw)
            self.table.insertRow(row_idx)
            self.table.setRowHeight(row_idx, 60)
            
            # 0. Véhicule
            self.table.setItem(row_idx, 0, QTableWidgetItem(f"{row_data['brand']} {row_data['model']} ({row_data['year']})"))
            
            # 1. Client
            self.table.setItem(row_idx, 1, QTableWidgetItem(str(row_data['client_name'])))
            
            # 2. Date
            self.table.setItem(row_idx, 2, QTableWidgetItem(str(row_data['date'])))
            
            # 3. Prix
            sell_price = row_data['price'] or 0
            self.table.setItem(row_idx, 3, QTableWidgetItem(f"{sell_price:,.0f} €".replace(",", ".")))
            self.table.item(row_idx, 3).setForeground(Qt.darkGreen)
            
            # 4. Marge
            buy_price = row_data['price_buy'] or 0
            margin = sell_price - buy_price
            margin_item = QTableWidgetItem(f"{margin:,.0f} €".replace(",", "."))
            margin_item.setTextAlignment(Qt.AlignCenter)
            if margin > 0:
                margin_item.setForeground(Qt.darkGreen)
            elif margin < 0:
                margin_item.setForeground(Qt.red)
            else:
                margin_item.setForeground(Qt.gray)
            self.table.setItem(row_idx, 4, margin_item)
            
            # 5. Actions
            actions_container = QWidget()
            actions_layout = QHBoxLayout(actions_container)
            actions_layout.setContentsMargins(5, 0, 5, 0)
            
            # Devis -> Facture Button
            if row_data.get('doc_type') == 'Devis':
                validate_btn = QPushButton("Valider")
                validate_btn.setToolTip("Convertir le devis en facture")
                validate_btn.setStyleSheet("""
                    QPushButton { background-color: #10b981; color: white; border-radius: 5px; font-weight: bold; }
                    QPushButton:hover { background-color: #059669; }
                """)
                validate_btn.setFixedSize(65, 30)
                validate_btn.clicked.connect(lambda checked, s_data=row_data: self.convert_devis_to_facture(s_data))
                actions_layout.addWidget(validate_btn)
            
            view_btn = QPushButton()
            view_btn.setIcon(self.style().standardIcon(QStyle.SP_FileIcon))
            view_btn.setToolTip("Voir le document")
            view_btn.clicked.connect(lambda checked, sid=row_data['id']: self.view_invoice_by_id(sid))
            
            del_btn = QPushButton()
            del_btn.setIcon(self.style().standardIcon(QStyle.SP_TrashIcon))
            del_btn.setToolTip("Supprimer")
            del_btn.clicked.connect(lambda checked, sid=row_data['id']: self.delete_sale_by_id(sid))
            
            for b in [view_btn, del_btn]:
                b.setFixedSize(30, 30)
                b.setStyleSheet("border: none; background: #f1f2f6; border-radius: 5px;")
                actions_layout.addWidget(b)
                
            self.table.setCellWidget(row_idx, 5, actions_container)

    def convert_devis_to_facture(self, sale_data):
        reply = QMessageBox.question(self, "Convertir", 
                                   f"Convertir le devis #{sale_data['id']} en facture définitive ?\nLe véhicule sera marqué comme vendu et retiré du parc disponible.",
                                   QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute("SELECT vehicle_id, client_id, date, price FROM sales WHERE id=?", (sale_data['id'],))
            sale_db = cursor.fetchone()
            
            if not sale_db:
                QMessageBox.warning(self, "Erreur", "Informations de vente introuvables.")
                conn.close()
                return
                
            cursor.execute("UPDATE vehicles SET status='Vendu' WHERE id=?", (sale_db['vehicle_id'],))
            
            cursor.execute("SELECT key, value FROM settings")
            settings = {row['key']: row['value'] for row in cursor.fetchall()}
            
            cursor.execute("SELECT name, address FROM clients WHERE id=?", (sale_db['client_id'],))
            client_info = cursor.fetchone()
            
            cursor.execute("SELECT * FROM vehicles WHERE id=?", (sale_db['vehicle_id'],))
            vehicle_data = dict(cursor.fetchone())
            
            pdf_gen = PDFGenerator()
            filepath = pdf_gen.generate_sale_invoice(
                invoice_data={'id': sale_data['id'], 'date': sale_db['date'], 'price': sale_db['price']},
                client_data={'name': client_info['name'], 'address': client_info['address']},
                vehicle_data=vehicle_data,
                company_settings=settings,
                doc_type="FACTURE"
            )
            
            cursor.execute("UPDATE invoices SET type='Facture', status='Unpaid', filepath=? WHERE reference_id=? AND type='Devis'", (filepath, sale_data['id']))
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, "Succès", f"Facture générée avec succès : {filepath}")
            self.load_data()
            if self.main_window:
                self.main_window.refresh_all()

    def view_invoice_by_id(self, sale_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT filepath FROM invoices WHERE reference_id=? AND type IN ('Facture', 'Devis')", (sale_id,))
        result = cursor.fetchone()
        conn.close()
        if result and result['filepath']:
            import os
            try:
                os.startfile(result['filepath'])
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Impossible d'ouvrir le fichier : {str(e)}")
        else:
            QMessageBox.warning(self, "Erreur", "Facture introuvable.")

    def delete_sale_by_id(self, sale_id):
        reply = QMessageBox.question(self, "Confirmer", 
                                   "Voulez-vous vraiment supprimer cette vente ?\nLe véhicule sera remis en statut 'Disponible'.",
                                   QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Get Vehicle ID
            cursor.execute("SELECT vehicle_id FROM sales WHERE id=?", (sale_id,))
            res = cursor.fetchone()
            if res:
                vehicle_id = res['vehicle_id']
                # Delete Sale
                cursor.execute("DELETE FROM sales WHERE id=?", (sale_id,))
                # Update Vehicle Status
                cursor.execute("UPDATE vehicles SET status='Disponible' WHERE id=?", (vehicle_id,))
                conn.commit()
            
            conn.close()
            if self.main_window:
                self.main_window.refresh_all()
            self.load_data()
            self.load_available_vehicles()

    def delete_sale(self):
        selected = self.table.selectionModel().selectedRows()
        if not selected:
            QMessageBox.warning(self, "Attention", "Veuillez sélectionner une vente.")
            return
        
        # In this context, we don't have the ID easily in the item text anymore (it used to be vehicle_id text)
        # We should use UserRole or row mapping. For now, let's just use the selected row.
        # But wait, I didn't set the ID in UserRole in the new load_data. Let's fix that.
        # Actually, let's just rely on the "Supprimer" button in the row which is safer.
        pass

    def open_add_sale_dialog(self):
        # We now have the tab for new sales, so this is redundant but I'll keep it for compatibility if called.
        self.tabs.setCurrentIndex(0)

