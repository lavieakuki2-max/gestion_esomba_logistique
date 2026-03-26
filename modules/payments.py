from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
    QTableWidgetItem, QHeaderView, QPushButton, QLineEdit,
    QLabel, QMessageBox, QFrame, QComboBox, QDialog,
    QFormLayout, QDateEdit, QSizePolicy, QProgressBar
)
from PySide6.QtCore import Qt, QDate
from PySide6.QtGui import QColor, QFont
from database import get_db_connection
from datetime import datetime


class Payments(QWidget):
    def __init__(self, main_window=None):
        super().__init__()
        self.setObjectName("PaymentPage")
        self.main_window = main_window
        self.setup_ui()
        self.load_data()

    # ── UI Setup ─────────────────────────────────────────────────

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 20)
        layout.setSpacing(20)

        # ── Stat Cards ─────────────────────────────────────────
        stats_row = QHBoxLayout()
        stats_row.setSpacing(16)
        self.card_encaisse  = self._stat_card("Total Encaissé",     "0 €",  "#10b981")
        self.card_attente   = self._stat_card("En Attente",         "0 €",  "#f59e0b")
        self.card_solde     = self._stat_card("Factures Soldées",   "0",    "#3b82f6")
        for c in [self.card_encaisse, self.card_attente, self.card_solde]:
            stats_row.addWidget(c)
        layout.addLayout(stats_row)

        # ── Filters ─────────────────────────────────────────────
        filters_row = QHBoxLayout()
        filters_row.setSpacing(12)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍  Rechercher par client...")
        self.search_input.setFixedHeight(42)
        self.search_input.setStyleSheet("""
            QLineEdit {
                background-color: white;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding-left: 14px;
                font-size: 14px;
                color: #1e293b;
            }
            QLineEdit:focus { border: 1px solid #3b82f6; }
        """)
        self.search_input.textChanged.connect(self.load_data)

        self.filter_status = QComboBox()
        self.filter_status.addItems(["Tous les statuts", "Impayé", "Partiel", "Payé"])
        self.filter_status.setFixedHeight(42)
        self.filter_status.setMinimumWidth(180)
        self.filter_status.currentIndexChanged.connect(self.load_data)

        self.refresh_btn = QPushButton("  ↻  Actualiser")
        self.refresh_btn.setObjectName("SecondaryButton")
        self.refresh_btn.setFixedHeight(42)
        self.refresh_btn.setMinimumWidth(140)
        self.refresh_btn.clicked.connect(self.load_data)

        filters_row.addWidget(self.search_input, stretch=1)
        filters_row.addWidget(self.filter_status)
        filters_row.addWidget(self.refresh_btn)
        layout.addLayout(filters_row)

        # ── Table ───────────────────────────────────────────────
        self.table = QTableWidget()
        self.table.setObjectName("PayTable")
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            "N°", "Date", "Client", "Type", "Total", "Payé", "Reste", "Statut", "Actions"
        ])

        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.Fixed);      self.table.setColumnWidth(0, 50)
        hh.setSectionResizeMode(1, QHeaderView.Fixed);      self.table.setColumnWidth(1, 110)
        hh.setSectionResizeMode(2, QHeaderView.Stretch)
        hh.setSectionResizeMode(3, QHeaderView.Fixed);      self.table.setColumnWidth(3, 100)
        hh.setSectionResizeMode(4, QHeaderView.Fixed);      self.table.setColumnWidth(4, 115)
        hh.setSectionResizeMode(5, QHeaderView.Fixed);      self.table.setColumnWidth(5, 115)
        hh.setSectionResizeMode(6, QHeaderView.Fixed);      self.table.setColumnWidth(6, 115)
        hh.setSectionResizeMode(7, QHeaderView.Fixed);      self.table.setColumnWidth(7, 110)
        hh.setSectionResizeMode(8, QHeaderView.Fixed);      self.table.setColumnWidth(8, 130)

        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setShowGrid(False)
        self.table.verticalHeader().setVisible(False)
        self.table.setAlternatingRowColors(False)
        self.table.setStyleSheet("""
            QTableWidget {
                background-color: white;
                border: 1px solid #e2e8f0;
                border-radius: 12px;
            }
            QTableWidget::item {
                padding: 6px 10px;
                border-bottom: 1px solid #f1f5f9;
                color: #1e293b;
            }
            QTableWidget::item:selected {
                background-color: #eff6ff;
                color: #1e293b;
            }
            QHeaderView::section {
                background-color: #f8fafc;
                border: none;
                border-bottom: 2px solid #e2e8f0;
                color: #64748b;
                font-weight: 700;
                font-size: 12px;
                padding: 12px 10px;
            }
        """)
        layout.addWidget(self.table)

    # ── Helpers ──────────────────────────────────────────────────

    def _stat_card(self, title: str, value: str, accent: str) -> QFrame:
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 12px;
                border: 1px solid #e2e8f0;
            }
        """)
        card.setFixedHeight(90)
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        inner = QVBoxLayout(card)
        inner.setContentsMargins(18, 12, 18, 12)
        inner.setSpacing(4)

        t = QLabel(title)
        t.setStyleSheet("color: #64748b; font-size: 12px; font-weight: 600; background: transparent; border: none;")
        v = QLabel(value)
        v.setStyleSheet(f"color: {accent}; font-size: 26px; font-weight: bold; background: transparent; border: none;")

        inner.addWidget(t)
        inner.addWidget(v)
        card._val = v
        return card

    def _status_badge(self, status: str) -> QWidget:
        styles = {
            "Payé":    ("#dcfce7", "#166534", "✔  Payé"),
            "Partiel": ("#fef9c3", "#92400e", "⬤  Partiel"),
            "Impayé":  ("#fee2e2", "#991b1b", "✖  Impayé"),
        }
        bg, fg, txt = styles.get(status, ("#f1f5f9", "#475569", status))
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(6, 0, 6, 0)
        h.setAlignment(Qt.AlignCenter)
        lbl = QLabel(txt)
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet(f"""
            QLabel {{
                background-color: {bg};
                color: {fg};
                padding: 3px 10px;
                border-radius: 6px;
                font-size: 12px;
                font-weight: 700;
            }}
        """)
        h.addWidget(lbl)
        return w

    def _compute_status(self, paid: float, total: float) -> str:
        if paid >= total:
            return "Payé"
        elif paid > 0:
            return "Partiel"
        return "Impayé"

    # ── Data ─────────────────────────────────────────────────────

    def load_data(self, *args):
        search    = self.search_input.text().strip()
        stat_filt = self.filter_status.currentText()

        conn   = get_db_connection()
        cursor = conn.cursor()

        query = """
            SELECT i.id, i.date, i.type, c.name AS client_name,
                   i.amount AS total_amount,
                   COALESCE((SELECT SUM(p.amount) FROM payments p
                             WHERE p.invoice_id = i.id), 0) AS paid_amount
            FROM   invoices i
            JOIN   clients  c ON i.client_id = c.id
            WHERE  1=1
        """
        params = []
        if search:
            query += " AND c.name LIKE ?"
            params.append(f"%{search}%")
        query += " ORDER BY i.date DESC"
        cursor.execute(query, params)
        rows = [dict(r) for r in cursor.fetchall()]
        conn.close()

        # Compute status & filter
        for r in rows:
            r["status"] = self._compute_status(r["paid_amount"], r["total_amount"])
        if stat_filt != "Tous les statuts":
            rows = [r for r in rows if r["status"] == stat_filt]

        # Update stat cards
        total_enc  = sum(r["paid_amount"] for r in rows)
        total_att  = sum(max(r["total_amount"] - r["paid_amount"], 0) for r in rows)
        nb_solde   = sum(1 for r in rows if r["status"] == "Payé")
        self.card_encaisse._val.setText(f"{total_enc:,.0f} €")
        self.card_attente._val.setText(f"{total_att:,.0f} €")
        self.card_solde._val.setText(str(nb_solde))

        # Fill table
        self.table.setRowCount(0)
        for idx, r in enumerate(rows):
            self.table.insertRow(idx)
            self.table.setRowHeight(idx, 62)

            total     = r["total_amount"]
            paid      = r["paid_amount"]
            remaining = max(total - paid, 0)

            # 0 · N°
            n = QTableWidgetItem(f"#{r['id']}")
            n.setTextAlignment(Qt.AlignCenter)
            n.setForeground(QColor("#94a3b8"))
            self.table.setItem(idx, 0, n)

            # 1 · Date
            d = QTableWidgetItem(str(r["date"]))
            d.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(idx, 1, d)

            # 2 · Client
            self.table.setItem(idx, 2, QTableWidgetItem(str(r["client_name"])))

            # 3 · Type badge
            type_w = QWidget()
            tl = QHBoxLayout(type_w)
            tl.setContentsMargins(6, 0, 6, 0)
            tl.setAlignment(Qt.AlignCenter)
            type_colors = {
                "Facture": ("#eff6ff", "#2563eb"),
                "Contrat": ("#f0fdf4", "#16a34a"),
                "Devis":   ("#fef3c7", "#d97706"),
            }
            tbg, tfg = type_colors.get(r["type"], ("#f1f5f9", "#475569"))
            tlbl = QLabel(str(r["type"]))
            tlbl.setAlignment(Qt.AlignCenter)
            tlbl.setStyleSheet(f"""
                QLabel {{
                    background-color: {tbg}; color: {tfg};
                    padding: 3px 10px; border-radius: 6px;
                    font-size: 12px; font-weight: 700;
                }}
            """)
            tl.addWidget(tlbl)
            self.table.setCellWidget(idx, 3, type_w)

            # 4 · Total
            ti = QTableWidgetItem(f"{total:,.0f} €")
            ti.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            f = QFont(); f.setBold(True)
            ti.setFont(f)
            self.table.setItem(idx, 4, ti)

            # 5 · Payé
            pi = QTableWidgetItem(f"{paid:,.0f} €")
            pi.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            pi.setForeground(QColor("#10b981") if paid > 0 else QColor("#94a3b8"))
            self.table.setItem(idx, 5, pi)

            # 6 · Reste
            ri = QTableWidgetItem(f"{remaining:,.0f} €")
            ri.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            ri.setForeground(QColor("#ef4444") if remaining > 0 else QColor("#10b981"))
            self.table.setItem(idx, 6, ri)

            # 7 · Statut
            self.table.setCellWidget(idx, 7, self._status_badge(r["status"]))

            # 8 · Actions
            act_w = QWidget()
            al = QHBoxLayout(act_w)
            al.setContentsMargins(8, 4, 8, 4)
            al.setSpacing(6)
            al.setAlignment(Qt.AlignCenter)

            if remaining > 0:
                pay_btn = QPushButton("Payer")
                pay_btn.setFixedHeight(34)
                pay_btn.setMinimumWidth(80)
                pay_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #2563eb;
                        color: white;
                        border: none;
                        border-radius: 7px;
                        font-size: 13px;
                        font-weight: bold;
                        padding: 0 12px;
                    }
                    QPushButton:hover   { background-color: #1d4ed8; }
                    QPushButton:pressed { background-color: #1e40af; }
                """)
                pay_btn.clicked.connect(
                    lambda _, inv_id=r["id"], rem=remaining: self.open_payment_dialog(inv_id, rem)
                )
                al.addWidget(pay_btn)
            else:
                done_lbl = QLabel("✔ Soldé")
                done_lbl.setAlignment(Qt.AlignCenter)
                done_lbl.setStyleSheet("""
                    QLabel {
                        color: #16a34a;
                        font-weight: bold;
                        font-size: 13px;
                    }
                """)
                al.addWidget(done_lbl)

            self.table.setCellWidget(idx, 8, act_w)

    # ── Payment dialog ────────────────────────────────────────────

    def open_payment_dialog(self, invoice_id: int, remaining: float):
        dlg = RecordPaymentDialog(self, invoice_id, remaining)
        if dlg.exec():
            self.load_data()
            if self.main_window:
                self.main_window.refresh_all()


# ── Dialog ────────────────────────────────────────────────────────

class RecordPaymentDialog(QDialog):
    def __init__(self, parent=None, invoice_id=None, remaining=0.0):
        super().__init__(parent)
        self.invoice_id = invoice_id
        self.remaining  = remaining
        self.setWindowTitle("Enregistrer un Paiement")
        self.setFixedSize(420, 380)
        self.setStyleSheet("""
            QDialog   { background-color: #f8fafc; }
            QLabel    { color: #1e293b; }
            QLineEdit, QComboBox, QDateEdit {
                background-color: white;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 14px;
                color: #1e293b;
                min-height: 38px;
            }
            QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
                border: 1px solid #3b82f6;
            }
        """)
        self._build_ui()

    def _build_ui(self):
        main = QVBoxLayout(self)
        main.setContentsMargins(28, 24, 28, 24)
        main.setSpacing(16)

        # Header info
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background-color: #eff6ff;
                border-radius: 10px;
                border: 1px solid #bfdbfe;
            }
        """)
        hl = QVBoxLayout(header)
        hl.setContentsMargins(16, 12, 16, 12)

        lbl_title = QLabel(f"Facture #{self.invoice_id}")
        lbl_title.setStyleSheet("font-weight: bold; font-size: 14px; color: #1e40af; background: transparent; border: none;")

        lbl_rem = QLabel(f"Reste à payer : {self.remaining:,.0f} €")
        lbl_rem.setStyleSheet("font-size: 22px; font-weight: bold; color: #2563eb; background: transparent; border: none;")

        hl.addWidget(lbl_title)
        hl.addWidget(lbl_rem)
        main.addWidget(header)

        # Fields
        form = QFormLayout()
        form.setSpacing(12)
        form.setLabelAlignment(Qt.AlignRight)

        self.amount_input = QLineEdit(str(self.remaining))
        self.amount_input.setPlaceholderText("Montant à enregistrer")

        self.date_input = QDateEdit(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        self.date_input.setDisplayFormat("dd/MM/yyyy")

        self.method_combo = QComboBox()
        self.method_combo.addItems(["Espèces", "Virement", "Chèque", "Carte Bancaire", "Mobile Money"])

        self.note_input = QLineEdit()
        self.note_input.setPlaceholderText("Optionnel")

        form.addRow("Montant (€) :", self.amount_input)
        form.addRow("Date :",        self.date_input)
        form.addRow("Méthode :",     self.method_combo)
        form.addRow("Note :",        self.note_input)
        main.addLayout(form)

        main.addStretch()

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.setSpacing(10)

        cancel_btn = QPushButton("Annuler")
        cancel_btn.setFixedHeight(42)
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #f1f5f9;
                color: #64748b;
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #e2e8f0; }
        """)
        cancel_btn.clicked.connect(self.reject)

        save_btn = QPushButton("✔  Valider le Paiement")
        save_btn.setFixedHeight(42)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #2563eb;
                color: white;
                border: none;
                border-radius: 8px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover   { background-color: #1d4ed8; }
            QPushButton:pressed { background-color: #1e40af; }
        """)
        save_btn.clicked.connect(self.save_payment)

        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(save_btn)
        main.addLayout(btn_row)

    def save_payment(self):
        try:
            amount = float(self.amount_input.text().replace(",", ".").strip())
            if amount <= 0:
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, "Montant invalide",
                                "Veuillez saisir un montant valide supérieur à 0.")
            return

        conn   = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO payments (invoice_id, amount, date, method, note) VALUES (?, ?, ?, ?, ?)",
            (
                self.invoice_id,
                amount,
                self.date_input.date().toString("yyyy-MM-dd"),
                self.method_combo.currentText(),
                self.note_input.text(),
            )
        )

        # Update invoice status
        cursor.execute("SELECT SUM(amount) FROM payments WHERE invoice_id = ?", (self.invoice_id,))
        total_paid = cursor.fetchone()[0] or 0
        cursor.execute("SELECT amount FROM invoices WHERE id = ?", (self.invoice_id,))
        inv_amount = cursor.fetchone()[0] or 0

        if total_paid >= inv_amount:
            new_status = "Paid"
        elif total_paid > 0:
            new_status = "Partial"
        else:
            new_status = "Unpaid"

        cursor.execute("UPDATE invoices SET status = ? WHERE id = ?", (new_status, self.invoice_id))
        conn.commit()
        conn.close()
        self.accept()
