from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QDialog, QFormLayout, QComboBox,
    QLineEdit, QDateEdit, QMessageBox, QLabel, QFrame,
    QGraphicsDropShadowEffect, QScrollArea
)
from PySide6.QtCore import QDate, Qt, QSize
from PySide6.QtGui import QColor, QFont
from database import get_db_connection

class Expenses(QWidget):
    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        self.setObjectName("ExpensesPage")
        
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

        # ── STATS & HEADER ─────────────────────────────────────────
        header_layout = QHBoxLayout()
        lbl = QLabel("Gestion des Dépenses")
        lbl.setStyleSheet("font-size: 24px; font-weight: bold; color: #1e293b;")
        header_layout.addWidget(lbl)
        header_layout.addStretch()
        
        btn_add = QPushButton("  Saisir une Dépense")
        btn_add.setObjectName("ActionBlueButton")
        btn_add.setFixedHeight(45)
        btn_add.clicked.connect(self.open_add_expense_dialog)
        header_layout.addWidget(btn_add)
        
        self.main_layout.addLayout(header_layout)

        # Stats Cards
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(16)
        
        self.card_total = self._make_stat_card("Total Dépenses (Ce mois)", "0 €", "#ef4444")
        self.card_count = self._make_stat_card("Nombre d'Occurrences", "0", "#64748b")

        stats_layout.addWidget(self.card_total)
        stats_layout.addWidget(self.card_count)
        self.main_layout.addLayout(stats_layout)

        # ── TABLE ──────────────────────────────────────────────────
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["ID", "Date", "Catégorie", "Description", "Montant"])
        
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.Fixed)
        self.table.setColumnWidth(0, 50)
        hh.setSectionResizeMode(1, QHeaderView.Fixed)
        self.table.setColumnWidth(1, 120)
        hh.setSectionResizeMode(2, QHeaderView.Fixed)
        self.table.setColumnWidth(2, 150)
        hh.setSectionResizeMode(3, QHeaderView.Stretch)
        hh.setSectionResizeMode(4, QHeaderView.Fixed)
        self.table.setColumnWidth(4, 120)

        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setVisible(False)
        self.table.setMinimumHeight(450)
        self.table.setStyleSheet("""
            QTableWidget { background-color: white; border: 1px solid #e2e8f0; border-radius: 12px; }
            QTableWidget::item { padding: 6px; border-bottom: 1px solid #f1f5f9; color: #1e293b; }
            QTableWidget::item:selected { background-color: #eff6ff; }
            QHeaderView::section {
                background-color: #f8fafc; border: none; border-bottom: 2px solid #e2e8f0;
                color: #64748b; font-weight: 700; font-size: 13px; padding: 12px;
            }
        """)
        self._add_shadow(self.table)
        self.main_layout.addWidget(self.table)
        
        self.scroll.setWidget(self.container)
        outer_layout.addWidget(self.scroll)

    def _add_shadow(self, widget):
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 15))
        widget.setGraphicsEffect(shadow)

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

    def load_data(self):
        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Load Expenses
            query = "SELECT * FROM expenses ORDER BY date DESC, id DESC"
            cursor.execute(query)
            rows = [dict(row) for row in cursor.fetchall()]
            
            import datetime
            now = datetime.datetime.now()
            current_month = now.strftime("%Y-%m")
            
            total_month = 0
            
            self.table.setRowCount(0)
            for idx, r in enumerate(rows):
                self.table.insertRow(idx)
                self.table.setRowHeight(idx, 55)

                item_n = QTableWidgetItem(str(r['id']))
                item_n.setTextAlignment(Qt.AlignCenter)
                item_n.setForeground(QColor("#94a3b8"))
                self.table.setItem(idx, 0, item_n)

                d1 = QTableWidgetItem(str(r["date"] or ""))
                d1.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(idx, 1, d1)
                
                cat = QTableWidgetItem(str(r["category"] or ""))
                self.table.setItem(idx, 2, cat)
                
                desc = QTableWidgetItem(str(r["description"] or ""))
                self.table.setItem(idx, 3, desc)

                amt = float(r["amount"] or 0)
                item_amt = QTableWidgetItem(f"{amt:,.0f} €".replace(",", "."))
                item_amt.setTextAlignment(Qt.AlignCenter)
                item_amt.setForeground(QColor("#ef4444"))
                f = QFont(); f.setBold(True); item_amt.setFont(f)
                self.table.setItem(idx, 4, item_amt)
                
                if str(r["date"]).startswith(current_month):
                    total_month += amt

            self.card_total._val.setText(f"{total_month:,.0f} €".replace(",", "."))
            self.card_count._val.setText(str(len(rows)))
            conn.close()
                
        except Exception as e:
            print(f"Erreur load_data Expenses: {e}")

    def open_add_expense_dialog(self):
        dialog = AddExpenseDialog(self)
        if dialog.exec():
            # Refresh dashboard if needed
            self.load_data()
            if self.main_window:
                self.main_window.refresh_all()

class AddExpenseDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Saisir une Dépense")
        self.setFixedSize(400, 350)
        self.setStyleSheet("""
            QDialog { background-color: #f8fafc; }
            QLabel { color: #1e293b; font-weight: bold; }
            QLineEdit, QComboBox, QDateEdit { background: white; border: 1px solid #e2e8f0; border-radius: 6px; padding: 8px; font-size: 13px; }
            QLineEdit:focus, QComboBox:focus { border: 1px solid #3b82f6; }
        """)
        self.setup_ui()
        
    def setup_ui(self):
        layout = QFormLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)
        
        self.date_edit = QDateEdit()
        self.date_edit.setDate(QDate.currentDate())
        self.date_edit.setCalendarPopup(True)
        self.date_edit.setDisplayFormat("yyyy-MM-dd")
        layout.addRow("Date :", self.date_edit)
        
        self.cat_combo = QComboBox()
        self.cat_combo.addItems([
            "Carburant / Transport",
            "Entretien / Dépannage",
            "Douane / Taxes",
            "Loyer / Factures",
            "Salaires / Commissions",
            "Marketing",
            "Autre"
        ])
        layout.addRow("Catégorie :", self.cat_combo)
        
        self.desc_input = QLineEdit()
        self.desc_input.setPlaceholderText("Ex: Plein essence véhicule X")
        layout.addRow("Description :", self.desc_input)
        
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("0.00")
        layout.addRow("Montant (€) :", self.amount_input)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        self.save_btn = QPushButton("Enregistrer la dépense")
        self.save_btn.setFixedHeight(45)
        self.save_btn.setStyleSheet("""
            QPushButton { background-color: #ef4444; color: white; border-radius: 8px; font-weight: bold; padding: 0 20px; }
            QPushButton:hover { background-color: #dc2626; }
        """)
        self.save_btn.clicked.connect(self.save_expense)
        btn_layout.addWidget(self.save_btn)
        
        layout.addRow(btn_layout)

    def save_expense(self):
        desc = self.desc_input.text().strip()
        cat = self.cat_combo.currentText()
        amt_str = self.amount_input.text().replace(',', '.').strip()
        
        if not desc or not amt_str:
            QMessageBox.warning(self, "Erreur", "Veuillez remplir la description et le montant.")
            return
            
        try:
            amt = float(amt_str)
        except ValueError:
            QMessageBox.warning(self, "Erreur", "Montant invalide.")
            return
            
        date_str = self.date_edit.date().toString("yyyy-MM-dd")
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO expenses (description, amount, date, category)
            VALUES (?, ?, ?, ?)
        ''', (desc, amt, date_str, cat))
        conn.commit()
        conn.close()
        
        self.accept()
