from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QDialog, QFormLayout, QComboBox,
    QLineEdit, QDateEdit, QMessageBox, QLabel, QStyle, QCheckBox,
    QFrame, QCalendarWidget, QGridLayout, QGraphicsDropShadowEffect,
    QSizePolicy, QScrollArea
)
from PySide6.QtCore import QDate, Qt, QSize
from PySide6.QtGui import QIcon, QFont, QColor
from database import get_db_connection
from utils.pdf_generator import PDFGenerator
from datetime import datetime
import os


class Rentals(QWidget):
    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        self.setObjectName("RentalsPage")
        
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("QScrollArea { border: none; background-color: #f5f6fa; }")
        
        self.container = QWidget()
        self.container.setStyleSheet("background-color: #f5f6fa;")
        
        self.main_layout = QVBoxLayout(self.container)
        self.main_layout.setContentsMargins(30, 20, 30, 30)
        self.main_layout.setSpacing(25)

        # ── TOP CONTENT: Calendar & Wizard ─────────────────────────
        top_content = QHBoxLayout()
        top_content.setSpacing(30)

        # Calendar
        self.calendar_card = QFrame()
        self.calendar_card.setObjectName("CalendarCard")
        self.calendar_card.setMinimumWidth(350)
        cal_layout = QVBoxLayout(self.calendar_card)
        cal_layout.setContentsMargins(15, 15, 15, 15)

        self.calendar = QCalendarWidget()
        self.calendar.setObjectName("RentalCalendar")
        self.calendar.setNavigationBarVisible(True)
        self.calendar.setVerticalHeaderFormat(QCalendarWidget.NoVerticalHeader)
        cal_layout.addWidget(self.calendar)
        self._add_shadow(self.calendar_card)
        top_content.addWidget(self.calendar_card, 2)

        # Wizard (Create New)
        self.wizard_card = QFrame()
        self.wizard_card.setObjectName("WhiteCard")
        wiz_layout = QVBoxLayout(self.wizard_card)
        wiz_layout.setContentsMargins(25, 25, 25, 25)
        wiz_layout.setSpacing(15)

        wiz_title = QLabel("Nouveau contrat\nde location")
        wiz_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1e272e; line-height: 1.2;")
        wiz_layout.addWidget(wiz_title)

        steps_container = QWidget()
        steps_layout = QVBoxLayout(steps_container)
        steps_layout.setSpacing(10)

        self.btn_client = self._wizard_step("Client", "Primary", QStyle.SP_ArrowRight)
        self.btn_vehicle = self._wizard_step("Véhicule", "Secondary", QStyle.SP_ArrowRight)
        self.btn_dates = self._wizard_step("Dates & Prix", "Inactive", QStyle.SP_ArrowRight)

        self.btn_client.clicked.connect(self.open_add_rental_dialog)
        self.btn_vehicle.clicked.connect(self.open_add_rental_dialog)
        self.btn_dates.clicked.connect(self.open_add_rental_dialog)

        steps_layout.addWidget(self.btn_client)
        steps_layout.addWidget(self.btn_vehicle)
        steps_layout.addWidget(self.btn_dates)
        wiz_layout.addWidget(steps_container)
        
        wiz_layout.addStretch()

        btn_gen = QPushButton("Nouvelle Location")
        btn_gen.setObjectName("ActionBlueButton")
        btn_gen.setFixedHeight(45)
        btn_gen.clicked.connect(self.open_add_rental_dialog)
        wiz_layout.addWidget(btn_gen)

        self._add_shadow(self.wizard_card)
        top_content.addWidget(self.wizard_card, 1)

        self.main_layout.addLayout(top_content)

        # ── BOTTOM CONTENT: Tracking Table & Stats ─────────────────

        # Stats Cards
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(16)
        
        self.card_active = self._make_stat_card("En cours", "0", "#3b82f6")  # Blue
        self.card_late   = self._make_stat_card("En retard", "0", "#ef4444")  # Red
        self.card_done   = self._make_stat_card("Terminées", "0", "#10b981")  # Green

        stats_layout.addWidget(self.card_active)
        stats_layout.addWidget(self.card_late)
        stats_layout.addWidget(self.card_done)
        self.main_layout.addLayout(stats_layout)

        # Filters Refresh
        filter_layout = QHBoxLayout()
        lbl = QLabel("Suivi des locations")
        lbl.setStyleSheet("font-size: 18px; font-weight: bold; color: #1e293b;")
        filter_layout.addWidget(lbl)
        filter_layout.addStretch()
        
        self.refresh_btn = QPushButton("  ↻  Actualiser")
        self.refresh_btn.setObjectName("SecondaryButton")
        self.refresh_btn.setFixedHeight(35)
        self.refresh_btn.clicked.connect(self.load_data)
        filter_layout.addWidget(self.refresh_btn)
        self.main_layout.addLayout(filter_layout)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(8)
        self.table.setHorizontalHeaderLabels([
            "N°", "Client", "Véhicule", "Départ", "Retour Prévu", "Durée", "Statut", "Actions"
        ])
        
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.Fixed)
        self.table.setColumnWidth(0, 50)
        hh.setSectionResizeMode(1, QHeaderView.Stretch)
        hh.setSectionResizeMode(2, QHeaderView.Stretch)
        hh.setSectionResizeMode(3, QHeaderView.Fixed)
        self.table.setColumnWidth(3, 100)
        hh.setSectionResizeMode(4, QHeaderView.Fixed)
        self.table.setColumnWidth(4, 100)
        hh.setSectionResizeMode(5, QHeaderView.Fixed)
        self.table.setColumnWidth(5, 75)
        hh.setSectionResizeMode(6, QHeaderView.Fixed)
        self.table.setColumnWidth(6, 110)
        hh.setSectionResizeMode(7, QHeaderView.Fixed)
        self.table.setColumnWidth(7, 180)

        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(False)
        self.table.setMinimumHeight(500)  # <-- Pour éviter l'écrasement dans le ScrollArea
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: white; border: 1px solid #e2e8f0; border-radius: 12px;
            }
            QTableWidget::item { padding: 6px; border-bottom: 1px solid #f1f5f9; color: #1e293b; }
            QTableWidget::item:selected { background-color: #eff6ff; }
            QHeaderView::section {
                background-color: #f8fafc; border: none; border-bottom: 2px solid #e2e8f0;
                color: #64748b; font-weight: 700; font-size: 12px; padding: 10px;
            }
        """)
        self._add_shadow(self.table)
        self.main_layout.addWidget(self.table)
        
        self.scroll.setWidget(self.container)
        outer_layout.addWidget(self.scroll)

    # ── Helpers ──────────────────────────────────────────────────

    def _add_shadow(self, widget):
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 15))
        widget.setGraphicsEffect(shadow)

    def _wizard_step(self, text, state, icon_type):
        btn = QPushButton(text)
        btn.setIcon(self.style().standardIcon(icon_type))
        btn.setIconSize(QSize(18, 18))
        btn.setCursor(Qt.PointingHandCursor)
        if state == "Primary": btn.setProperty("class", "WizardStepPrimary")
        elif state == "Secondary": btn.setProperty("class", "WizardStepSecondary")
        else: btn.setProperty("class", "WizardStepInactive")
        return btn

    def _make_stat_card(self, title: str, value: str, accent: str) -> QFrame:
        card = QFrame()
        card.setFixedHeight(85)
        card.setStyleSheet(f"""
            QFrame {{ background-color: white; border-radius: 12px; border: 1px solid #e2e8f0; border-left: 4px solid {accent}; }}
        """)
        inner = QVBoxLayout(card)
        inner.setContentsMargins(20, 10, 20, 10)
        inner.setSpacing(2)
        
        t = QLabel(title)
        t.setStyleSheet("color: #64748b; font-size: 13px; font-weight: 600; border: none;")
        v = QLabel(value)
        v.setStyleSheet(f"color: {accent}; font-size: 24px; font-weight: bold; border: none;")
        
        inner.addWidget(t)
        inner.addWidget(v)
        card._val = v
        self._add_shadow(card)
        return card

    def _make_badge(self, status: str) -> QWidget:
        if status == "Terminé":
            bg, fg, txt = "#dcfce7", "#166534", "✔ Terminé"
        elif status == "En retard":
            bg, fg, txt = "#fee2e2", "#991b1b", "⚠️ En retard"
        else:
            bg, fg, txt = "#dbeafe", "#1e40af", "⏳ En cours"
            
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(4, 0, 4, 0)
        lbl = QLabel(txt)
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet(f"background-color: {bg}; color: {fg}; padding: 4px 8px; border-radius: 6px; font-size: 12px; font-weight: bold;")
        h.addWidget(lbl)
        return w

    # ── Logic ────────────────────────────────────────────────────

    def load_data(self):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Load Rentals
            query = '''
                SELECT r.id, c.name AS client, v.brand, v.model, r.start_date, r.end_date, r.duration_days, r.status,
                       (SELECT filepath FROM invoices WHERE reference_id=r.id AND type IN ('Contrat', 'Devis') LIMIT 1) as pdf_path,
                       (SELECT type FROM invoices WHERE reference_id=r.id AND type IN ('Contrat', 'Devis') LIMIT 1) as doc_type
                FROM rentals r
                JOIN clients c ON r.client_id = c.id
                JOIN vehicles v ON r.vehicle_id = v.id
                ORDER BY r.start_date DESC
            '''
            cursor.execute(query)
            rows = [dict(row) for row in cursor.fetchall()]
            conn.close()

            # Update dynamic status & compute stats
            today_str = datetime.now().strftime("%Y-%m-%d")
            count_active = 0
            count_late = 0
            count_done = 0

            for r in rows:
                end_date = r["end_date"] or ""
                doc_type = r.get("doc_type")
                
                if doc_type == "Devis":
                    r["_dynamic"] = "Devis"
                elif r["status"] == "En cours":
                    if end_date and end_date < today_str:
                        r["_dynamic"] = "En retard"
                        count_late += 1
                    else:
                        r["_dynamic"] = "En cours"
                        count_active += 1
                else:
                    r["_dynamic"] = "Terminé"
                    count_done += 1

            self.card_active._val.setText(str(count_active))
            self.card_late._val.setText(str(count_late))
            self.card_done._val.setText(str(count_done))

            # Fill Table
            self.table.setRowCount(0)
            for idx, r in enumerate(rows):
                self.table.insertRow(idx)
                self.table.setRowHeight(idx, 55)

                # N°
                item_n = QTableWidgetItem(f"#{r['id']}")
                item_n.setTextAlignment(Qt.AlignCenter)
                item_n.setForeground(QColor("#94a3b8"))
                self.table.setItem(idx, 0, item_n)

                # Client & Vehicule
                self.table.setItem(idx, 1, QTableWidgetItem(str(r["client"])))
                self.table.setItem(idx, 2, QTableWidgetItem(f"{r['brand']} {r['model']}"))

                # Dates
                d1 = QTableWidgetItem(str(r["start_date"] or ""))
                d1.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(idx, 3, d1)

                d2 = QTableWidgetItem(str(r["end_date"] or ""))
                d2.setTextAlignment(Qt.AlignCenter)
                if r["_dynamic"] == "En retard":
                    d2.setForeground(QColor("#ef4444"))
                    f = QFont(); f.setBold(True); d2.setFont(f)
                self.table.setItem(idx, 4, d2)

                # Durée
                duration = r['duration_days'] or "?"
                item_dr = QTableWidgetItem(f"{duration} j")
                item_dr.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(idx, 5, item_dr)

                # Statut Badge
                self.table.setCellWidget(idx, 6, self._make_badge(r["_dynamic"]))

                # Actions
                act_w = QWidget()
                al = QHBoxLayout(act_w)
                al.setContentsMargins(4, 2, 4, 2)
                al.setSpacing(6)
                
                if r["_dynamic"] == "Devis":
                    btn_val = QPushButton("Valider")
                    btn_val.setStyleSheet("""
                        QPushButton { background-color: #10b981; color: white; font-weight: bold; border: none; border-radius: 6px; padding: 6px; font-size: 11px; }
                        QPushButton:hover { background-color: #059669; }
                    """)
                    btn_val.clicked.connect(lambda _, rid=r['id']: self.convert_rental_devis(rid))
                    al.addWidget(btn_val)

                if r["_dynamic"] != "Terminé" and r["_dynamic"] != "Devis":
                    btn_ret = QPushButton("Retourner")
                    btn_ret.setStyleSheet("""
                        QPushButton { background-color: #22c55e; color: white; font-weight: bold; border: none; border-radius: 6px; padding: 6px; font-size: 11px; }
                        QPushButton:hover { background-color: #16a34a; }
                    """)
                    btn_ret.clicked.connect(lambda _, rid=r['id']: self.return_vehicle_by_id(rid))
                    al.addWidget(btn_ret)

                if r.get("pdf_path"):
                    btn_pdf = QPushButton("Ouvrir")
                    btn_pdf.setStyleSheet("""
                        QPushButton { background-color: #eff6ff; color: #2563eb; font-weight: bold; border: 1px solid #bfdbfe; border-radius: 6px; padding: 6px; font-size: 11px; }
                        QPushButton:hover { background-color: #dbeafe; }
                    """)
                    btn_pdf.clicked.connect(lambda _, fp=r['pdf_path']: self.open_pdf(fp))
                    al.addWidget(btn_pdf)

                al.addStretch()
                self.table.setCellWidget(idx, 7, act_w)
                
        except Exception as e:
            import traceback
            print(f"Erreur dans load_data Rentals : {e}")
            print(traceback.format_exc())

    def return_vehicle_by_id(self, rental_id):
        reply = QMessageBox.question(self, "Confirmer le retour", 
            "Confirmer le retour du véhicule ? Ceci le rendra disponible pour de nouvelles locations.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)
            
        if reply == QMessageBox.Yes:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT vehicle_id FROM rentals WHERE id=?", (rental_id,))
            vehicle_id = cursor.fetchone()['vehicle_id']
            
            cursor.execute("UPDATE rentals SET status='Terminé' WHERE id=?", (rental_id,))
            cursor.execute("UPDATE vehicles SET status='Disponible' WHERE id=?", (vehicle_id,))
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, "Succès", "Véhicule retourné et de nouveau disponible.")
            self.load_data()
            if self.main_window:
                self.main_window.refresh_all()

    def convert_rental_devis(self, rental_id):
        reply = QMessageBox.question(self, "Convertir le Devis", 
            "Convertir ce devis en contrat de location définitif ?\nLe véhicule sera marqué comme 'Loué'.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes)
            
        if reply == QMessageBox.Yes:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # 1. Update Rental Status
            cursor.execute("UPDATE rentals SET status='En cours' WHERE id=?", (rental_id,))
            
            # 2. Get info
            cursor.execute('''
                SELECT r.id, r.client_id, r.start_date, r.end_date, r.total_price, r.deposit, r.start_mileage, r.duration_days,
                       v.id as v_id, v.brand, v.model, v.registration, c.name, c.first_name, c.address, c.phone
                FROM rentals r
                JOIN vehicles v ON r.vehicle_id = v.id
                JOIN clients c ON r.client_id = c.id
                WHERE r.id=?
            ''', (rental_id,))
            rental_info = cursor.fetchone()
            
            if not rental_info:
                conn.close()
                return
                
            # 3. Update Vehicle to rented
            cursor.execute("UPDATE vehicles SET status='Loué' WHERE id=?", (rental_info['v_id'],))
            
            # 4. Generate new Contract PDF
            cursor.execute("SELECT key, value FROM settings")
            settings = {row['key']: row['value'] for row in cursor.fetchall()}
            
            client_data = {'name': rental_info['name'], 'first_name': rental_info['first_name'], 
                           'address': rental_info['address'], 'phone': rental_info['phone']}
            vehicle_data = {'brand': rental_info['brand'], 'model': rental_info['model'], 'registration': rental_info['registration']}
            rental_data_dict = dict(rental_info)
            invoice_data = {'id': rental_info['id'], 'date': rental_info['start_date'], 'amount': rental_info['total_price']}
            
            pdf_gen = PDFGenerator()
            # On génère une facture de location (Contrat)
            filepath = pdf_gen.generate_rental_invoice(
                invoice_data=invoice_data, client_data=client_data, vehicle_data=vehicle_data,
                rental_data=rental_data_dict, company_settings=settings
            )
            
            # 5. Update Invoice table
            cursor.execute("UPDATE invoices SET type='Contrat', status='Unpaid', filepath=? WHERE reference_id=? AND type='Devis'", (filepath, rental_id))
            
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, "Succès", f"Devis converti en contrat de location.\nPDF : {filepath}")
            self.load_data()
            if self.main_window:
                self.main_window.refresh_all()

    def open_pdf(self, path):
        if not path or not os.path.exists(path):
            QMessageBox.warning(self, "Erreur", "Fichier introuvable.")
            return
        try:
            os.startfile(path)
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Impossible d'ouvrir : {str(e)}")

    def open_add_rental_dialog(self):
        dialog = AddRentalDialog(self)
        if dialog.exec():
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT r.id, r.client_id, r.start_date, r.end_date, r.total_price, r.deposit, r.start_mileage, r.duration_days,
                       v.brand, v.model, v.registration, c.name, c.first_name, c.address, c.phone
                FROM rentals r
                JOIN vehicles v ON r.vehicle_id = v.id
                JOIN clients c ON r.client_id = c.id
                ORDER BY r.id DESC LIMIT 1
            ''')
            rental_info = cursor.fetchone()
            
            cursor.execute("SELECT key, value FROM settings")
            settings = {row['key']: row['value'] for row in cursor.fetchall()}
            conn.close()
            
            if rental_info:
                client_data = {
                    'name': rental_info['name'],
                    'first_name': rental_info['first_name'],
                    'address': rental_info['address'],
                    'phone': rental_info['phone']
                }
                vehicle_data = {
                    'brand': rental_info['brand'],
                    'model': rental_info['model'],
                    'registration': rental_info['registration']
                }
                rental_data_dict = dict(rental_info)
                invoice_data = {
                    'id': rental_info['id'], 
                    'date': rental_info['start_date'],
                    'amount': rental_info['total_price']
                }
                doc_type = dialog.initial_data.get('doc_type', 'Contrat')
                invoice_status = 'Devis' if doc_type == 'Devis' else 'Unpaid'
                
                pdf_gen = PDFGenerator()
                filepath = pdf_gen.generate_rental_invoice(
                    invoice_data=invoice_data,
                    client_data=client_data,
                    vehicle_data=vehicle_data,
                    rental_data=rental_data_dict,
                    company_settings=settings
                )
                
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO invoices (client_id, date, amount, type, reference_id, filepath, status)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                ''', (rental_info['client_id'], rental_info['start_date'], rental_info['total_price'], doc_type, rental_info['id'], filepath, invoice_status))
                conn.commit()
                conn.close()
                
                QMessageBox.information(self, "Location Réussie", f"Opération réussie. Document généré.\nLe statut du véhicule a été mis à jour.")
                self.load_data()
                if self.main_window:
                    self.main_window.refresh_all()

class AddRentalDialog(QDialog):
    def __init__(self, parent=None, initial_data=None):
        super().__init__(parent)
        self.initial_data = initial_data
        self.setWindowTitle("Nouvelle Location")
        self.setFixedSize(450, 500)
        self.setStyleSheet("""
            QDialog { background-color: #f8fafc; }
            QLabel { color: #1e293b; font-weight: bold; }
            QLineEdit, QComboBox, QDateEdit { background: white; border: 1px solid #e2e8f0; border-radius: 6px; padding: 8px; font-size: 13px; }
            QLineEdit:focus, QComboBox:focus, QDateEdit:focus { border: 1px solid #3b82f6; }
        """)
        self.setup_ui()
        if initial_data:
            self.fill_initial_data()
        
    def fill_initial_data(self):
        idx = self.vehicle_combo.findData(self.initial_data['vehicle_id'])
        if idx != -1: self.vehicle_combo.setCurrentIndex(idx)
        idx = self.client_combo.findData(self.initial_data['client_id'])
        if idx != -1: self.client_combo.setCurrentIndex(idx)
        self.price_input.setText(str(self.initial_data['amount']))

    def setup_ui(self):
        layout = QFormLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)
        
        self.vehicle_combo = QComboBox()
        self.load_vehicles()
        layout.addRow("Véhicule libre :", self.vehicle_combo)
        
        self.client_combo = QComboBox()
        self.load_clients()
        layout.addRow("Client :", self.client_combo)
        
        # Supprimé : doc_type_combo
        
        self.start_date = QDateEdit()
        self.start_date.setDate(QDate.currentDate())
        self.start_date.setCalendarPopup(True)
        self.start_date.setDisplayFormat("dd/MM/yyyy")
        layout.addRow("Date Début :", self.start_date)
        
        self.end_date = QDateEdit()
        self.end_date.setDate(QDate.currentDate().addDays(1))
        self.end_date.setCalendarPopup(True)
        self.end_date.setDisplayFormat("dd/MM/yyyy")
        layout.addRow("Date Fin :", self.end_date)
        
        self.duration_label = QLabel("Durée : 1 jour(s)")
        self.duration_label.setStyleSheet("color: #3b82f6;")
        layout.addRow("", self.duration_label)

        self.with_driver_checkbox = QCheckBox(" Inclure un Chauffeur")
        self.with_driver_checkbox.stateChanged.connect(self.update_price)
        layout.addRow("", self.with_driver_checkbox)
        
        self.price_input = QLineEdit()
        self.price_input.setReadOnly(True)
        self.price_input.setStyleSheet("background-color: #f1f5f9; font-weight: bold; font-size: 15px; color: #1e293b;")
        layout.addRow("Montant Total (€) :", self.price_input)
        
        self.deposit_input = QLineEdit("0")
        layout.addRow("Caution (€) :", self.deposit_input)
        
        self.start_mileage_input = QLineEdit("0")
        layout.addRow("Km Départ :", self.start_mileage_input)
        
        self.start_date.dateChanged.connect(self.update_price)
        self.end_date.dateChanged.connect(self.update_price)
        self.vehicle_combo.currentIndexChanged.connect(self.update_price)
        
        btn_layout = QHBoxLayout()
        
        self.btn_devis = QPushButton("Enregistrer Devis")
        self.btn_devis.setFixedHeight(45)
        self.btn_devis.setStyleSheet("""
            QPushButton { background-color: white; color: #3b82f6; border: 2px solid #3b82f6; border-radius: 8px; font-weight: bold; padding: 0 15px; }
            QPushButton:hover { background-color: #eff6ff; }
        """)
        self.btn_devis.clicked.connect(self.save_as_devis)
        
        self.btn_contrat = QPushButton("Valider Location")
        self.btn_contrat.setFixedHeight(45)
        self.btn_contrat.setStyleSheet("""
            QPushButton { background-color: #2563eb; color: white; border-radius: 8px; font-weight: bold; padding: 0 15px; }
            QPushButton:hover { background-color: #1d4ed8; }
        """)
        self.btn_contrat.clicked.connect(self.save_as_contrat)
        
        btn_layout.addWidget(self.btn_devis)
        btn_layout.addWidget(self.btn_contrat)
        
        layout.addRow(btn_layout)
        self.update_price()

    def update_price(self, *args):
        vehicle_id = self.vehicle_combo.currentData()
        if not vehicle_id:
            self.price_input.setText("0")
            return

        start = self.start_date.date()
        end = self.end_date.date()
        days = start.daysTo(end)
        if days < 1: days = 1
        self.duration_label.setText(f"Durée : {days} jour(s)")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT price_sell, price_driver FROM vehicles WHERE id=?", (vehicle_id,))
        vp = cursor.fetchone()
        conn.close()
        
        if vp:
            d_price = vp['price_sell'] or 0
            dr_price = (vp['price_driver'] or 0) if self.with_driver_checkbox.isChecked() else 0
            self.price_input.setText(str((d_price + dr_price) * days))

    def load_vehicles(self):
        conn = get_db_connection()
        c = conn.cursor()
        c.execute("SELECT id, brand, model FROM vehicles WHERE status='Disponible'")
        for v in c.fetchall():
            self.vehicle_combo.addItem(f"{v['brand']} {v['model']}", v['id'])
        conn.close()
            
    def load_clients(self):
        conn = get_db_connection()
        c = conn.cursor()
        c.execute("SELECT id, name, first_name FROM clients")
        for cl in c.fetchall():
            self.client_combo.addItem(f"{cl['first_name']} {cl['name']}", cl['id'])
        conn.close()

    def save_as_devis(self):
        self._process_save("Devis")
        
    def save_as_contrat(self):
        self._process_save("Contrat")

    def _process_save(self, doc_type):
        vid = self.vehicle_combo.currentData()
        cid = self.client_combo.currentData()
        if not vid or not cid:
            QMessageBox.warning(self, "Erreur", "Véhicule ou Client manquant.")
            return

        try:
            total = float(self.price_input.text().replace(',', '.').strip() or 0)
            dep = float(self.deposit_input.text().replace(',', '.').strip() or 0)
            km = int(self.start_mileage_input.text().strip() or 0)
        except:
            QMessageBox.warning(self, "Erreur", "Valeurs numériques invalides.")
            return
            
        start = self.start_date.date().toString("yyyy-MM-dd")
        end = self.end_date.date().toString("yyyy-MM-dd")
        days = self.start_date.date().daysTo(self.end_date.date())
        if days < 1: days = 1
        driver = 1 if self.with_driver_checkbox.isChecked() else 0
        
        rental_status = 'Devis' if doc_type == 'Devis' else 'En cours'
        
        conn = get_db_connection()
        c = conn.cursor()
        c.execute('''
            INSERT INTO rentals (vehicle_id, client_id, start_date, end_date, total_price, deposit, start_mileage, duration_days, with_driver, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (vid, cid, start, end, total, dep, km, days, driver, rental_status))
        
        if doc_type == "Contrat":
            c.execute("UPDATE vehicles SET status='Loué' WHERE id=?", (vid,))
            
        conn.commit()
        conn.close()
        
        self.initial_data = {'doc_type': doc_type} # pass doc_type to parent implicitly or handle in parent
        self.accept()
