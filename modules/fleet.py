from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
                               QLineEdit, QDialog, QFormLayout, QComboBox, QDateEdit, 
                               QMessageBox, QStyle, QScrollArea, QFrame, QGridLayout, QTabWidget, QFileDialog)
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt, QDate
from database import get_db_connection
from utils.pdf_generator import PDFGenerator
from datetime import datetime

class Fleet(QWidget):
    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 30)
        layout.setSpacing(20)
        
        # Search and Actions Bar
        search_layout = QHBoxLayout()
        
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("  Rechercher...")
        self.search_input.setMinimumWidth(200)
        self.search_input.setMaximumWidth(400)
        self.search_input.setFixedHeight(45)
        self.search_input.setStyleSheet("""
            QLineEdit {
                background-color: white;
                border: 1px solid #f1f2f6;
                border-radius: 10px;
                padding-left: 15px;
                font-size: 15px;
                color: #2f3542;
            }
        """)
        self.search_input.addAction(self.style().standardIcon(QStyle.SP_BrowserReload), QLineEdit.LeadingPosition)
        self.search_input.textChanged.connect(self.load_data)
        
        self.status_filter = QComboBox()
        self.status_filter.addItems(["Tous les statuts", "Disponible", "Loué", "Vendu", "En maintenance"])
        self.status_filter.setFixedWidth(160)
        self.status_filter.setFixedHeight(45)
        self.status_filter.setStyleSheet("""
            QComboBox {
                background-color: #f1f2f6;
                border: none;
                border-radius: 10px;
                padding-left: 10px;
                color: #57606f;
            }
        """)
        self.status_filter.currentIndexChanged.connect(self.load_data)
        
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.status_filter)
        search_layout.addStretch()
        
        self.add_btn = QPushButton("+ Ajouter un Véhicule")
        self.add_btn.setMinimumWidth(180)
        self.add_btn.setFixedHeight(45)
        self.add_btn.setObjectName("PrimaryButton")
        self.add_btn.clicked.connect(self.open_add_dialog)
        search_layout.addWidget(self.add_btn)
        
        layout.addLayout(search_layout)
        
        # Vehicle Table
        self.table = QTableWidget()
        self.table.setColumnCount(5) # Marque, Modèle, Année, Statut, Actions
        self.table.setHorizontalHeaderLabels(["Marque", "Modèle", "Année", "Statut", "Actions"])
        
        # Table Styling
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: none;
                border-radius: 15px;
                gridline-color: transparent;
            }
            QTableWidget::item {
                border-bottom: 1px solid #f1f2f6;
                padding: 10px;
            }
            QHeaderView::section {
                background-color: white;
                border: none;
                padding: 15px;
                font-weight: bold;
                font-size: 14px;
                color: #1e272e;
                text-align: left;
            }
        """)
        
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Interactive)
        self.table.horizontalHeader().setStretchLastSection(False)
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.Fixed)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Fixed)
        
        self.table.setColumnWidth(2, 80)
        self.table.setColumnWidth(3, 140)
        self.table.setColumnWidth(4, 350)
        self.table.horizontalHeader().setMinimumSectionSize(80)
        self.table.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        self.table.horizontalHeader().setDefaultAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setVisible(False)
        
        layout.addWidget(self.table)

    def load_data(self, *args):
        search_text = self.search_input.text()
        status_filter = self.status_filter.currentText()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        query = "SELECT * FROM vehicles WHERE 1=1"
        params = []
        
        if search_text:
            query += " AND (brand LIKE ? OR model LIKE ?)"
            params.extend([f'%{search_text}%', f'%{search_text}%'])
            
        if status_filter != "Tous les statuts":
            query += " AND status = ?"
            params.append(status_filter)
            
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        self.table.setRowCount(0)
        for row_idx, row_data_raw in enumerate(rows):
            row_data = dict(row_data_raw)
            self.table.insertRow(row_idx)
            self.table.setRowHeight(row_idx, 75)
            
            brand_item = QTableWidgetItem(str(row_data['brand']))
            brand_item.setData(Qt.UserRole, row_data['id'])
            brand_item.setForeground(Qt.black)
            self.table.setItem(row_idx, 0, brand_item)
            
            model_item = QTableWidgetItem(str(row_data['model']))
            model_item.setForeground(Qt.black)
            self.table.setItem(row_idx, 1, model_item)
            
            year_item = QTableWidgetItem(str(row_data['year']))
            year_item.setForeground(Qt.black)
            self.table.setItem(row_idx, 2, year_item)
            
            status = row_data['status'] or "Disponible"
            badge = self.create_status_badge(status)
            container = QWidget()
            cont_layout = QHBoxLayout(container)
            cont_layout.addWidget(badge)
            cont_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            cont_layout.setContentsMargins(15, 0, 0, 0)
            self.table.setCellWidget(row_idx, 3, container)
            
            # 4. Actions (View, Edit, Delete)
            btn_view = QPushButton(" Voir")
            btn_view.setIcon(self.style().standardIcon(QStyle.SP_FileDialogInfoView))
            btn_view.setFixedHeight(32)
            btn_view.setCursor(Qt.PointingHandCursor)
            btn_view.setStyleSheet("""
                QPushButton {
                    background-color: #f1f2f6;
                    color: #2f3542;
                    border-radius: 6px;
                    padding: 0 10px;
                    font-weight: bold;
                    border: none;
                }
                QPushButton:hover {
                    background-color: #dfe4ea;
                }
            """)
            btn_view.clicked.connect(lambda checked, vid=row_data['id']: self.view_vehicle_details(vid))
            
            btn_edit = QPushButton(" Modifier")
            btn_edit.setIcon(self.style().standardIcon(QStyle.SP_FileDialogDetailedView))
            btn_edit.setFixedHeight(32)
            btn_edit.setCursor(Qt.PointingHandCursor)
            btn_edit.setStyleSheet("""
                QPushButton {
                    background-color: #3498db;
                    color: white;
                    border-radius: 6px;
                    padding: 0 10px;
                    font-weight: bold;
                    border: none;
                }
                QPushButton:hover {
                    background-color: #2980b9;
                }
            """)
            btn_edit.clicked.connect(lambda checked, vid=row_data['id']: self.edit_vehicle_by_id(vid))
            
            btn_delete = QPushButton(" Supprimer")
            btn_delete.setIcon(self.style().standardIcon(QStyle.SP_TrashIcon))
            btn_delete.setFixedHeight(32)
            btn_delete.setCursor(Qt.PointingHandCursor)
            btn_delete.setStyleSheet("""
                QPushButton {
                    background-color: #ff4757;
                    color: white;
                    border-radius: 6px;
                    padding: 0 10px;
                    font-weight: bold;
                    border: none;
                }
                QPushButton:hover {
                    background-color: #ff6b81;
                }
            """)
            btn_delete.clicked.connect(lambda checked, vid=row_data['id']: self.delete_vehicle_by_id(vid))
            
            container_action = QWidget()
            action_layout = QHBoxLayout(container_action)
            action_layout.setContentsMargins(10, 0, 10, 0)
            action_layout.setSpacing(8)
            action_layout.addWidget(btn_view)
            action_layout.addWidget(btn_edit)
            action_layout.addWidget(btn_delete)
            action_layout.setAlignment(Qt.AlignCenter)
            self.table.setCellWidget(row_idx, 4, container_action)

    def create_status_badge(self, status):
        status_display = str(status)
        if "DISPON" in status_display.upper():
            status_display = "Disponible"
        elif "LOU" in status_display.upper():
            status_display = "Loué"
        elif "VEND" in status_display.upper():
            status_display = "Vendu"
        elif "MAINT" in status_display.upper():
            status_display = "En maintenance"
            
        lbl = QLabel(status_display)
        status_norm = status_display.upper()
        
        if status_norm == "DISPONIBLE":
            lbl.setObjectName("BadgeDisponible")
        elif status_norm == "LOUÉ":
            lbl.setObjectName("BadgeLoue")
        elif status_norm == "VENDU":
            lbl.setObjectName("BadgeVendu")
        elif "MAINTENANCE" in status_norm:
            lbl.setObjectName("BadgeMaintenance")
        else:
            lbl.setObjectName("Badge")
            lbl.setStyleSheet("background-color: #dcdde1; color: #2f3542; border-radius: 8px; padding: 6px 16px;")
            
        return lbl

    def view_vehicle_details(self, vehicle_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM vehicles WHERE id=?", (vehicle_id,))
        vehicle_data = cursor.fetchone()
        conn.close()
        
        if vehicle_data:
            dialog = VehicleDetailsDialog(self, vehicle_data)
            dialog.exec()

    def edit_vehicle_by_id(self, vehicle_id):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM vehicles WHERE id=?", (vehicle_id,))
        vehicle_data = cursor.fetchone()
        conn.close()
        
        if vehicle_data:
            dialog = AddVehicleDialog(self, vehicle_data)
            if dialog.exec():
                self.load_data()

    def delete_vehicle_by_id(self, vehicle_id):
        reply = QMessageBox.question(self, "Confirmer", 
                                   "Voulez-vous vraiment supprimer ce véhicule ?\nCette action est irréversible.",
                                   QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            conn = get_db_connection()
            cursor = conn.cursor()
            # Check if rented
            cursor.execute("SELECT status FROM vehicles WHERE id=?", (vehicle_id,))
            res = cursor.fetchone()
            if res and res['status'] == "Loué":
                QMessageBox.warning(self, "Attention", "Impossible de supprimer un véhicule actuellement loué.")
                conn.close()
                return
                
            cursor.execute("DELETE FROM vehicles WHERE id=?", (vehicle_id,))
            conn.commit()
            conn.close()
            self.load_data()

    def open_add_dialog(self):
        dialog = AddVehicleDialog(self)
        if dialog.exec():
            self.load_data()

    # Keep original edit_dialog but it might be less useful now
    def open_edit_dialog(self):
        selected = self.table.selectionModel().selectedRows()
        if not selected:
            QMessageBox.warning(self, "Attention", "Veuillez sélectionner un véhicule.")
            return
        
        # Get ID from UserRole in column 0
        vehicle_id = self.table.item(selected[0].row(), 0).data(Qt.UserRole)
        self.edit_vehicle_by_id(vehicle_id)

    def delete_vehicle(self):
        selected = self.table.selectionModel().selectedRows()
        if not selected:
            QMessageBox.warning(self, "Attention", "Veuillez sélectionner un véhicule.")
            return
        
        vehicle_id = self.table.item(selected[0].row(), 0).data(Qt.UserRole)
        
        reply = QMessageBox.question(self, "Confirmer", 
                                   "Voulez-vous vraiment supprimer ce véhicule ?\nCela peut affecter les ventes/locations associées.",
                                   QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM vehicles WHERE id=?", (vehicle_id,))
            conn.commit()
            conn.close()
            self.load_data()

    def generate_estimate(self):
        selected = self.table.selectionModel().selectedRows()
        if not selected:
            QMessageBox.warning(self, "Attention", "Veuillez sélectionner un véhicule.")
            return
        
        vehicle_id = self.table.item(selected[0].row(), 0).text()
        
        # Get vehicle details
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM vehicles WHERE id=?", (vehicle_id,))
        vehicle_data = cursor.fetchone()
        conn.close()
        
        dialog = GenerateEstimateDialog(self, vehicle_data)
        if dialog.exec():
            client_data = dialog.get_client_data()
            price = dialog.get_price()
            
            # Generate PDF
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT key, value FROM settings")
            settings = {row['key']: row['value'] for row in cursor.fetchall()}
            conn.close()
            
            pdf_gen = PDFGenerator()
            filepath = pdf_gen.generate_estimate(
                estimate_data={'id': vehicle_id, 'date': datetime.now().strftime("%Y-%m-%d"), 'price': price},
                client_data=client_data,
                vehicle_data=vehicle_data,
                company_settings=settings
            )
            
            # Track in invoices table
            est_type = f"Devis {dialog.get_estimate_type()}"
            start_d, end_d = dialog.get_dates()
            
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO invoices (client_id, date, amount, type, reference_id, filepath, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (client_data['id'], datetime.now().strftime("%Y-%m-%d"), price, est_type, vehicle_id, filepath, 'En attente'))
            conn.commit()
            conn.close()
            
            if self.main_window:
                self.main_window.refresh_all()
            
            QMessageBox.information(self, "Succès", f"Devis généré avec succès :\n{filepath}")

class GenerateEstimateDialog(QDialog):
    def __init__(self, parent=None, vehicle_data=None):
        super().__init__(parent)
        self.setWindowTitle("Générer un Devis")
        self.setFixedSize(400, 300)
        self.vehicle_data = vehicle_data
        self.setup_ui()
        
    def setup_ui(self):
        layout = QFormLayout(self)
        
        self.client_combo = QComboBox()
        self.load_clients()
        layout.addRow("Client:", self.client_combo)
        
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Vente", "Location"])
        self.type_combo.currentIndexChanged.connect(self.toggle_dates)
        layout.addRow("Type de Devis:", self.type_combo)
        
        # Rental Dates (Hidden by default)
        self.date_range_widget = QWidget()
        date_layout = QHBoxLayout(self.date_range_widget)
        date_layout.setContentsMargins(0, 0, 0, 0)
        
        self.start_date = QDateEdit()
        self.start_date.setDate(QDate.currentDate())
        self.start_date.setCalendarPopup(True)
        self.end_date = QDateEdit()
        self.end_date.setDate(QDate.currentDate().addDays(7))
        self.end_date.setCalendarPopup(True)
        
        date_layout.addWidget(QLabel("Du:"))
        date_layout.addWidget(self.start_date)
        date_layout.addWidget(QLabel("Au:"))
        date_layout.addWidget(self.end_date)
        
        self.date_range_row_idx = layout.rowCount()
        layout.addRow("Dates Location:", self.date_range_widget)
        self.date_range_widget.hide()
        
        self.price_input = QLineEdit()
        self.price_input.setText(str(self.vehicle_data['price_sell']))
        layout.addRow("Prix Proposé:", self.price_input)
        
        self.save_btn = QPushButton("Générer le Devis")
        self.save_btn.setObjectName("PrimaryButton")
        self.save_btn.clicked.connect(self.accept)
        layout.addRow(self.save_btn)

    def toggle_dates(self):
        is_rental = self.type_combo.currentText() == "Location"
        self.date_range_widget.setVisible(is_rental)

    def get_estimate_type(self):
        return self.type_combo.currentText()

    def get_dates(self):
        return self.start_date.date().toString("yyyy-MM-dd"), self.end_date.date().toString("yyyy-MM-dd")
        
    def load_clients(self):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, address FROM clients")
        clients = cursor.fetchall()
        conn.close()
        for c in clients:
            self.client_combo.addItem(c['name'], {'id': c['id'], 'name': c['name'], 'address': c['address']})
            
    def get_client_data(self):
        return self.client_combo.currentData()
        
    def get_price(self):
        try:
            price_text = self.price_input.text().replace(',', '.').strip()
            return float(price_text) if price_text else 0.0
        except ValueError:
            return self.vehicle_data['price_sell']

class VehicleDetailsDialog(QDialog):
    def __init__(self, parent=None, vehicle_data=None):
        super().__init__(parent)
        self.setWindowTitle(f"Détails - {vehicle_data['brand']} {vehicle_data['model']}")
        self.setFixedSize(500, 600)
        self.vehicle_data = dict(vehicle_data) if vehicle_data else {}
        self.setup_ui()
        
    def setup_ui(self):
        self.setStyleSheet("""
            QDialog { background-color: white; }
            QLabel#Title { font-size: 24px; font-weight: bold; color: #1e293b; }
            QLabel#Label { font-weight: bold; color: #64748b; font-size: 13px; }
            QLabel#Value { color: #1e293b; font-size: 14px; padding: 8px; background-color: #f8fafc; border-radius: 6px; }
            QTabWidget::pane { border: 1px solid #e2e8f0; border-radius: 8px; top: -1px; background-color: white; }
            QTabBar::tab {
                background: #f1f2f6; color: #64748b; padding: 10px 20px;
                border-top-left-radius: 8px; border-top-right-radius: 8px; margin-right: 4px;
            }
            QTabBar::tab:selected { background: white; color: #1e293b; font-weight: bold; border: 1px solid #e2e8f0; border-bottom: none; }
            QPushButton#CloseButton {
                background-color: #f1f2f6; color: #1e293b; border: none; border-radius: 8px;
                padding: 12px; font-weight: bold;
            }
            QTableWidget { border: none; gridline-color: #f1f2f6; }
            QHeaderView::section { background-color: #f8fafc; border: none; font-weight: bold; color: #475569; padding: 8px; }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)
        
        # Header with Brand/Model and Status
        header = QHBoxLayout()
        title = QLabel(f"{self.vehicle_data['brand']} {self.vehicle_data['model']}")
        title.setObjectName("Title")
        header.addWidget(title)
        header.addStretch()
        
        status = self.vehicle_data.get('status', 'Disponible')
        status_lbl = QLabel(status)
        status_lbl.setStyleSheet(f"padding: 5px 15px; border-radius: 12px; font-weight: bold; background-color: {'#dcfce7' if status == 'Disponible' else '#fee2e2'}; color: {'#166534' if status == 'Disponible' else '#991b1b'};")
        header.addWidget(status_lbl)
        layout.addLayout(header)

        # Tabs
        self.tabs = QTabWidget()
        
        # Tab 1: Info Générale
        info_tab = QWidget()
        info_layout = QVBoxLayout(info_tab)
        
        # Image Section in General Tab
        image_frame = QFrame()
        image_frame.setFixedHeight(200)
        image_frame.setStyleSheet("background-color: #f8fafc; border-radius: 10px; border: 1px dashed #e2e8f0;")
        image_layout_inner = QVBoxLayout(image_frame)
        
        self.image_label = QLabel("Aucune photo")
        self.image_label.setAlignment(Qt.AlignCenter)
        if self.vehicle_data.get('image_path'):
            pixmap = QPixmap(self.vehicle_data['image_path'])
            if not pixmap.isNull():
                self.image_label.setPixmap(pixmap.scaled(400, 200, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                self.image_label.setText("")
        
        image_layout_inner.addWidget(self.image_label)
        info_layout.addWidget(image_frame)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameStyle(QFrame.NoFrame)
        scroll_content = QWidget()
        scroll.setWidget(scroll_content)
        grid = QGridLayout(scroll_content)
        grid.setSpacing(15)
        
        data_map = [
            ("Marque", self.vehicle_data.get('brand')),
            ("Modèle", self.vehicle_data.get('model')),
            ("Année", self.vehicle_data.get('year')),
            ("Énergie", self.vehicle_data.get('energy')),
            ("Kilométrage", f"{self.vehicle_data.get('mileage', 0)} km"),
            ("Boîte", self.vehicle_data.get('gearbox')),
            ("Immatriculation", self.vehicle_data.get('registration', 'N/A')),
            ("Catégorie", self.vehicle_data.get('category', 'N/A')),
            ("Tarif Journalier", f"{self.vehicle_data.get('price_sell', 0)} €"),
            ("Tarif au Km", f"{self.vehicle_data.get('price_km', 0)} €"),
            ("Chauffeur/jour", f"{self.vehicle_data.get('price_driver', 0)} €"),
            ("Dernier CT", self.vehicle_data.get('last_tech_check', 'N/A')),
            ("Assurance Exp.", self.vehicle_data.get('insurance_expiry', 'N/A')),
            ("Entretien dû", self.vehicle_data.get('maintenance_due', 'N/A')),
            ("Prix Achat", f"{self.vehicle_data.get('price_buy', 0)} €"),
        ]
        
        for i, (lab, val) in enumerate(data_map):
            l = QLabel(lab)
            l.setObjectName("Label")
            v = QLabel(str(val))
            v.setObjectName("Value")
            grid.addWidget(l, i, 0)
            grid.addWidget(v, i, 1)
        
        info_layout.addWidget(scroll)
        self.tabs.addTab(info_tab, "Général")
        
        # Tab 2: Historique Locations
        history_tab = QWidget()
        history_layout = QVBoxLayout(history_tab)
        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(["Client", "Dates", "Montant", "Statut"])
        self.history_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.load_history()
        history_layout.addWidget(self.history_table)
        self.tabs.addTab(history_tab, "Historique Locations")
        
        # Tab 3: Historique Ventes
        sales_tab = QWidget()
        sales_layout = QVBoxLayout(sales_tab)
        self.sales_table = QTableWidget()
        self.sales_table.setColumnCount(3)
        self.sales_table.setHorizontalHeaderLabels(["Client", "Date", "Prix"])
        self.sales_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.load_sales_history()
        sales_layout.addWidget(self.sales_table)
        self.tabs.addTab(sales_tab, "Historique Ventes")
        
        layout.addWidget(self.tabs)
        
        # Footer
        close_btn = QPushButton("FERMER")
        close_btn.setObjectName("CloseButton")
        close_btn.setCursor(Qt.PointingHandCursor)
        close_btn.clicked.connect(self.accept)
        layout.addWidget(close_btn)

    def load_history(self):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.name as client_name, r.start_date, r.end_date, r.total_price, r.status
            FROM rentals r
            JOIN clients c ON r.client_id = c.id
            WHERE r.vehicle_id = ?
            ORDER BY r.start_date DESC
        """, (self.vehicle_data['id'],))
        rentals = cursor.fetchall()
        conn.close()
        
        self.history_table.setRowCount(0)
        for row_idx, rental in enumerate(rentals):
            self.history_table.insertRow(row_idx)
            self.history_table.setItem(row_idx, 0, QTableWidgetItem(rental['client_name']))
            self.history_table.setItem(row_idx, 1, QTableWidgetItem(f"{rental['start_date']} au {rental['end_date']}"))
            self.history_table.setItem(row_idx, 2, QTableWidgetItem(f"{rental['total_price']} €"))
            self.history_table.setItem(row_idx, 3, QTableWidgetItem(rental['status']))

    def load_sales_history(self):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT c.name as client_name, s.date, s.price
            FROM sales s
            JOIN clients c ON s.client_id = c.id
            WHERE s.vehicle_id = ?
            ORDER BY s.date DESC
        """, (self.vehicle_data['id'],))
        sales = cursor.fetchall()
        conn.close()
        
        self.sales_table.setRowCount(0)
        for row_idx, sale in enumerate(sales):
            self.sales_table.insertRow(row_idx)
            self.sales_table.setItem(row_idx, 0, QTableWidgetItem(sale['client_name']))
            self.sales_table.setItem(row_idx, 1, QTableWidgetItem(str(sale['date'])))
            self.sales_table.setItem(row_idx, 2, QTableWidgetItem(f"{sale['price']} €"))

class AddVehicleDialog(QDialog):
    def __init__(self, parent=None, vehicle_data=None):
        super().__init__(parent)
        self.vehicle_data = vehicle_data
        self.setWindowTitle("Modifier un Véhicule" if vehicle_data else "Ajouter un Véhicule")
        self.resize(550, 750)
        self.setup_ui()
        if vehicle_data:
            self.fill_data()
        
    def setup_ui(self):
        self.setStyleSheet("""
            QDialog { background-color: white; }
            QLabel { font-weight: bold; color: #334155; font-size: 13px; margin-top: 5px; }
            QLineEdit, QComboBox, QDateEdit {
                border: 1px solid #e2e8f0; border-radius: 6px; padding: 8px;
                background-color: #f8fafc; font-size: 14px; color: #1e293b;
            }
            QLineEdit:focus { border: 1px solid #3b82f6; background-color: white; }
            QPushButton#PrimaryButton {
                background-color: #3b82f6; color: white; border: none; border-radius: 8px;
                padding: 12px; font-weight: bold; font-size: 15px; margin-top: 10px;
            }
            QPushButton#PrimaryButton:hover { background-color: #2563eb; }
        """)
        
        main_layout = QVBoxLayout(self)
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameStyle(QFrame.NoFrame)
        container = QWidget()
        scroll.setWidget(container)
        layout = QVBoxLayout(container)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(10)
        
        # Image Selection Section
        img_section = QHBoxLayout()
        self.img_preview = QLabel("Pas de photo")
        self.img_preview.setFixedSize(120, 80)
        self.img_preview.setAlignment(Qt.AlignCenter)
        self.img_preview.setStyleSheet("border: 1px dashed #cbd5e1; border-radius: 4px; background: white;")
        
        pick_btn = QPushButton("Choisir une photo")
        pick_btn.setStyleSheet("background-color: #f1f5f9; color: #475569; padding: 10px; border-radius: 6px; font-weight: bold;")
        pick_btn.clicked.connect(self.select_image)
        
        img_section.addWidget(self.img_preview)
        img_section.addWidget(pick_btn)
        img_section.addStretch()
        layout.addLayout(img_section)
        layout.addWidget(QFrame(frameShape=QFrame.HLine))
        
        self.selected_image_path = None
        
        # Grid for basic info
        infos_grid = QGridLayout()
        infos_grid.setSpacing(15)
        
        self.brand_input = QLineEdit()
        self.brand_input.setPlaceholderText("Ex: Toyota")
        infos_grid.addWidget(QLabel("Marque"), 0, 0)
        infos_grid.addWidget(self.brand_input, 1, 0)
        
        self.model_input = QLineEdit()
        self.model_input.setPlaceholderText("Ex: Corolla")
        infos_grid.addWidget(QLabel("Modèle"), 0, 1)
        infos_grid.addWidget(self.model_input, 1, 1)
        
        self.year_input = QLineEdit()
        self.year_input.setPlaceholderText("Ex: 2022")
        infos_grid.addWidget(QLabel("Année"), 2, 0)
        infos_grid.addWidget(self.year_input, 3, 0)
        
        self.category_input = QComboBox()
        self.category_input.addItems(["Citadine", "Berline", "SUV", "Utilitaire", "Luxe"])
        infos_grid.addWidget(QLabel("Catégorie"), 2, 1)
        infos_grid.addWidget(self.category_input, 3, 1)
        
        self.energy_input = QComboBox()
        self.energy_input.addItems(["Essence", "Diesel", "Hybride", "Électrique"])
        infos_grid.addWidget(QLabel("Énergie"), 4, 0)
        infos_grid.addWidget(self.energy_input, 5, 0)
        
        self.gearbox_input = QComboBox()
        self.gearbox_input.addItems(["Manuelle", "Automatique"])
        infos_grid.addWidget(QLabel("Boîte"), 4, 1)
        infos_grid.addWidget(self.gearbox_input, 5, 1)
        
        self.mileage_input = QLineEdit()
        infos_grid.addWidget(QLabel("Kilométrage"), 6, 0)
        infos_grid.addWidget(self.mileage_input, 7, 0)
        
        self.registration_input = QLineEdit()
        infos_grid.addWidget(QLabel("Immatriculation"), 6, 1)
        infos_grid.addWidget(self.registration_input, 7, 1)
        
        layout.addLayout(infos_grid)
        layout.addWidget(QFrame(frameShape=QFrame.HLine))
        
        # Grid for prices
        prices_grid = QGridLayout()
        prices_grid.setSpacing(15)
        
        self.price_buy_input = QLineEdit()
        prices_grid.addWidget(QLabel("Prix Achat (€)"), 0, 0)
        prices_grid.addWidget(self.price_buy_input, 1, 0)
        
        self.price_sell_input = QLineEdit()
        prices_grid.addWidget(QLabel("Tarif Location (€/j)"), 0, 1)
        prices_grid.addWidget(self.price_sell_input, 1, 1)
        
        self.price_km_input = QLineEdit("0")
        prices_grid.addWidget(QLabel("Tarif au Km (€)"), 2, 0)
        prices_grid.addWidget(self.price_km_input, 3, 0)
        
        self.price_driver_input = QLineEdit("0")
        prices_grid.addWidget(QLabel("Tarif Chauffeur (€/j)"), 2, 1)
        prices_grid.addWidget(self.price_driver_input, 3, 1)
        
        layout.addLayout(prices_grid)
        layout.addWidget(QFrame(frameShape=QFrame.HLine))
        
        # Grid for dates
        dates_grid = QGridLayout()
        dates_grid.setSpacing(15)
        
        self.ct_date = QDateEdit(calendarPopup=True)
        self.ct_date.setDate(QDate.currentDate())
        dates_grid.addWidget(QLabel("Dernier CT"), 0, 0)
        dates_grid.addWidget(self.ct_date, 1, 0)
        
        self.insurance_date = QDateEdit(calendarPopup=True)
        self.insurance_date.setDate(QDate.currentDate().addYears(1))
        dates_grid.addWidget(QLabel("Échéance Assurance"), 0, 1)
        dates_grid.addWidget(self.insurance_date, 1, 1)
        
        self.maintenance_date = QDateEdit(calendarPopup=True)
        self.maintenance_date.setDate(QDate.currentDate().addMonths(6))
        dates_grid.addWidget(QLabel("Échéance Entretien"), 2, 0)
        dates_grid.addWidget(self.maintenance_date, 3, 0)
        
        layout.addLayout(dates_grid)
        
        main_layout.addWidget(scroll)
        
        self.save_btn = QPushButton("ENREGISTRER")
        self.save_btn.setObjectName("PrimaryButton")
        self.save_btn.setCursor(Qt.PointingHandCursor)
        self.save_btn.clicked.connect(self.save_vehicle)
        main_layout.addWidget(self.save_btn)
        main_layout.addSpacing(10)

    def fill_data(self):
        # Convert sqlite3.Row to dict to support .get()
        data = dict(self.vehicle_data)
        
        self.brand_input.setText(data['brand'])
        self.model_input.setText(data['model'])
        self.year_input.setText(str(data['year']))
        self.energy_input.setCurrentText(data['energy'])
        self.mileage_input.setText(str(data['mileage']))
        self.gearbox_input.setCurrentText(data['gearbox'])
        self.price_buy_input.setText(str(data['price_buy']))
        self.price_sell_input.setText(str(data['price_sell']))
        self.price_km_input.setText(str(data.get('price_km', 0)))
        self.price_driver_input.setText(str(data.get('price_driver', 0)))
        if data['last_tech_check']:
            self.ct_date.setDate(QDate.fromString(data['last_tech_check'], "yyyy-MM-dd"))
        self.registration_input.setText(data.get('registration', ""))
        if data.get('insurance_expiry'):
            self.insurance_date.setDate(QDate.fromString(data['insurance_expiry'], "yyyy-MM-dd"))
        if data.get('maintenance_due'):
            self.maintenance_date.setDate(QDate.fromString(data['maintenance_due'], "yyyy-MM-dd"))
        self.category_input.setCurrentText(data.get('category', "Citadine"))
        
        if data.get('image_path'):
            self.selected_image_path = data['image_path']
            pix = QPixmap(self.selected_image_path)
            if not pix.isNull():
                self.img_preview.setPixmap(pix.scaled(120, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                self.img_preview.setText("")

    def select_image(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Sélectionner une photo", "", "Images (*.png *.jpg *.jpeg *.webp)")
        if file_path:
            self.selected_image_path = file_path
            pix = QPixmap(file_path)
            self.img_preview.setPixmap(pix.scaled(120, 80, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            self.img_preview.setText("")
        
    def save_vehicle(self):
        brand = self.brand_input.text()
        model = self.model_input.text()
        try:
            year_text = self.year_input.text().strip()
            year = int(year_text) if year_text else 0
            
            mileage_text = self.mileage_input.text().strip()
            mileage = int(mileage_text) if mileage_text else 0
            
            buy_text = self.price_buy_input.text().replace(',', '.').strip()
            price_buy = float(buy_text) if buy_text else 0.0
            
            sell_text = self.price_sell_input.text().replace(',', '.').strip()
            price_sell = float(sell_text) if sell_text else 0.0

            km_text = self.price_km_input.text().replace(',', '.').strip()
            price_km = float(km_text) if km_text else 0.0

            driver_text = self.price_driver_input.text().replace(',', '.').strip()
            price_driver = float(driver_text) if driver_text else 0.0
        except ValueError:
            QMessageBox.warning(self, "Erreur", "Veuillez entrer des valeurs numériques valides (ex: 15000.50).")
            return

        energy = self.energy_input.currentText()
        gearbox = self.gearbox_input.currentText()
        last_ct = self.ct_date.date().toString("yyyy-MM-dd")
        registration = self.registration_input.text()
        insurance = self.insurance_date.date().toString("yyyy-MM-dd")
        maintenance = self.maintenance_date.date().toString("yyyy-MM-dd")
        category = self.category_input.currentText()
        
        # Handle Image Copying
        final_image_path = self.selected_image_path
        if self.selected_image_path and not self.selected_image_path.startswith("assets/vehicles"):
            import shutil
            import os
            os.makedirs("assets/vehicles", exist_ok=True)
            filename = os.path.basename(self.selected_image_path)
            # Add timestamp to avoid collisions
            name, ext = os.path.splitext(filename)
            new_filename = f"{name}_{int(datetime.now().timestamp())}{ext}"
            final_image_path = os.path.join("assets/vehicles", new_filename)
            shutil.copy2(self.selected_image_path, final_image_path)
            
        conn = get_db_connection()
        cursor = conn.cursor()
        
        if self.vehicle_data:
            cursor.execute('''
                UPDATE vehicles 
                SET brand=?, model=?, year=?, energy=?, mileage=?, gearbox=?, price_buy=?, price_sell=?, price_km=?, price_driver=?, last_tech_check=?, registration=?, insurance_expiry=?, maintenance_due=?, category=?, image_path=?
                WHERE id=?
            ''', (brand, model, year, energy, mileage, gearbox, price_buy, price_sell, price_km, price_driver, last_ct, registration, insurance, maintenance, category, final_image_path, self.vehicle_data['id']))
        else:
            cursor.execute('''
                INSERT INTO vehicles (brand, model, year, energy, mileage, gearbox, price_buy, price_sell, price_km, price_driver, last_tech_check, registration, insurance_expiry, maintenance_due, category, image_path)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (brand, model, year, energy, mileage, gearbox, price_buy, price_sell, price_km, price_driver, last_ct, registration, insurance, maintenance, category, final_image_path))
            
        conn.commit()
        conn.close()
        
        if hasattr(self.parent(), 'main_window') and self.parent().main_window:
            self.parent().main_window.refresh_all()
            
        self.accept()
