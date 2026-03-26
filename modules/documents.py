from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTableWidget,
    QTableWidgetItem, QHeaderView, QPushButton, QLineEdit,
    QLabel, QMessageBox, QFrame, QComboBox, QStyle, QSizePolicy
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont
import os
from database import get_db_connection


class Documents(QWidget):
    def __init__(self):
        super().__init__()
        self.setObjectName("DocumentsPage")
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 20)
        layout.setSpacing(20)

        # ── Stats Bar ──────────────────────────────────────────────
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(16)

        self.card_total     = self._make_stat_card("Total Documents", "0", "#3b82f6")
        self.card_amount    = self._make_stat_card("Montant Total", "0 €", "#10b981")
        self.card_unpaid    = self._make_stat_card("Impayées", "0", "#ef4444")

        for card in [self.card_total, self.card_amount, self.card_unpaid]:
            stats_layout.addWidget(card)

        layout.addLayout(stats_layout)

        # ── Filters Bar ────────────────────────────────────────────
        filters_layout = QHBoxLayout()
        filters_layout.setSpacing(12)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍  Rechercher par client ou type...")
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

        self.filter_type = QComboBox()
        self.filter_type.addItems(["Tous les types", "Facture", "Contrat", "Devis"])
        self.filter_type.setFixedHeight(42)
        self.filter_type.setMinimumWidth(170)
        self.filter_type.currentIndexChanged.connect(self.load_data)

        self.filter_status = QComboBox()
        self.filter_status.addItems(["Tous les statuts", "Payé", "Partiel", "Impayé"])
        self.filter_status.setFixedHeight(42)
        self.filter_status.setMinimumWidth(170)
        self.filter_status.currentIndexChanged.connect(self.load_data)

        self.refresh_btn = QPushButton("  ↻  Actualiser")
        self.refresh_btn.setObjectName("SecondaryButton")
        self.refresh_btn.setFixedHeight(42)
        self.refresh_btn.setMinimumWidth(140)
        self.refresh_btn.clicked.connect(self.load_data)

        filters_layout.addWidget(self.search_input, stretch=1)
        filters_layout.addWidget(self.filter_type)
        filters_layout.addWidget(self.filter_status)
        filters_layout.addWidget(self.refresh_btn)
        layout.addLayout(filters_layout)

        # ── Documents Table ────────────────────────────────────────
        self.table = QTableWidget()
        self.table.setObjectName("DocTable")
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "N°", "Date", "Type", "Client", "Montant", "Statut", "Actions"
        ])

        # Column sizing
        hh = self.table.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.Fixed)              # N°
        hh.setSectionResizeMode(1, QHeaderView.Fixed)              # Date
        hh.setSectionResizeMode(2, QHeaderView.Fixed)              # Type
        hh.setSectionResizeMode(3, QHeaderView.Stretch)            # Client
        hh.setSectionResizeMode(4, QHeaderView.Fixed)              # Montant
        hh.setSectionResizeMode(5, QHeaderView.Fixed)              # Statut
        hh.setSectionResizeMode(6, QHeaderView.Fixed)              # Actions
        self.table.setColumnWidth(0, 50)    # N°
        self.table.setColumnWidth(1, 110)   # Date
        self.table.setColumnWidth(2, 110)   # Type
        self.table.setColumnWidth(4, 120)   # Montant
        self.table.setColumnWidth(5, 120)   # Statut
        self.table.setColumnWidth(6, 160)   # Actions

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

    # ── Helpers ───────────────────────────────────────────────────

    def _make_stat_card(self, title: str, value: str, accent: str) -> QFrame:
        card = QFrame()
        card.setObjectName("DocStatCard")
        card.setStyleSheet(f"""
            QFrame#DocStatCard {{
                background-color: white;
                border-radius: 12px;
                border: 1px solid #e2e8f0;
            }}
        """)
        card.setFixedHeight(90)
        card.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        inner = QVBoxLayout(card)
        inner.setContentsMargins(18, 12, 18, 12)
        inner.setSpacing(4)

        title_lbl = QLabel(title)
        title_lbl.setStyleSheet("color: #64748b; font-size: 12px; font-weight: 600; background: transparent; border: none;")

        value_lbl = QLabel(value)
        value_lbl.setStyleSheet(f"color: {accent}; font-size: 26px; font-weight: bold; background: transparent; border: none;")
        value_lbl.setObjectName(f"statValue_{title}")

        inner.addWidget(title_lbl)
        inner.addWidget(value_lbl)

        # Store reference for later update
        card._value_label = value_lbl
        return card

    def _make_type_badge(self, doc_type: str) -> QLabel:
        colors = {
            "Facture": ("#eff6ff", "#2563eb"),
            "Contrat": ("#f0fdf4", "#16a34a"),
            "Devis":   ("#fef3c7", "#d97706"),
        }
        bg, fg = colors.get(doc_type, ("#f1f5f9", "#475569"))
        badge = QLabel(doc_type)
        badge.setAlignment(Qt.AlignCenter)
        badge.setStyleSheet(f"""
            QLabel {{
                background-color: {bg};
                color: {fg};
                padding: 3px 10px;
                border-radius: 6px;
                font-size: 12px;
                font-weight: 700;
            }}
        """)
        return badge

    def _make_status_badge(self, status: str) -> QLabel:
        styles = {
            "Payé":   ("#dcfce7", "#166534", "✔ Payé"),
            "Partiel":("#fef9c3", "#92400e", "⬤ Partiel"),
            "Impayé": ("#fee2e2", "#991b1b", "✖ Impayé"),
        }
        bg, fg, label_text = styles.get(status, ("#f1f5f9", "#475569", status))
        badge = QLabel(label_text)
        badge.setAlignment(Qt.AlignCenter)
        badge.setStyleSheet(f"""
            QLabel {{
                background-color: {bg};
                color: {fg};
                padding: 3px 10px;
                border-radius: 6px;
                font-size: 12px;
                font-weight: 700;
            }}
        """)
        return badge

    def _compute_status(self, invoice_id: int, amount: float) -> str:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT COALESCE(SUM(amount), 0) FROM payments WHERE invoice_id = ?",
            (invoice_id,)
        )
        paid = cursor.fetchone()[0]
        conn.close()
        if paid >= amount:
            return "Payé"
        elif paid > 0:
            return "Partiel"
        return "Impayé"

    # ── Data loading ──────────────────────────────────────────────

    def load_data(self, *args):
        search_text  = self.search_input.text().strip()
        type_filter  = self.filter_type.currentText()
        stat_filter  = self.filter_status.currentText()

        conn   = get_db_connection()
        cursor = conn.cursor()

        query  = """
            SELECT i.id, i.date, i.type, c.name AS client_name,
                   i.amount, i.filepath, i.status
            FROM   invoices i
            JOIN   clients  c ON i.client_id = c.id
            WHERE  1=1
        """
        params = []

        if search_text:
            query += " AND (c.name LIKE ? OR i.type LIKE ?)"
            params += [f"%{search_text}%", f"%{search_text}%"]

        if type_filter and type_filter != "Tous les types":
            query += " AND i.type = ?"
            params.append(type_filter)

        query += " ORDER BY i.date DESC"

        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()

        # Filter by status after computing (requires payments lookup)
        all_rows = []
        for row in rows:
            row_dict = dict(row)
            computed = self._compute_status(row_dict["id"], row_dict["amount"])
            row_dict["_computed_status"] = computed
            all_rows.append(row_dict)

        if stat_filter and stat_filter != "Tous les statuts":
            all_rows = [r for r in all_rows if r["_computed_status"] == stat_filter]

        # Update stat cards
        total_amount = sum(r["amount"] for r in all_rows)
        unpaid_count = sum(1 for r in all_rows if r["_computed_status"] == "Impayé")
        self.card_total._value_label.setText(str(len(all_rows)))
        self.card_amount._value_label.setText(f"{total_amount:,.0f} €")
        self.card_unpaid._value_label.setText(str(unpaid_count))

        # Populate table
        self.table.setRowCount(0)
        for row_idx, row_data in enumerate(all_rows):
            self.table.insertRow(row_idx)
            self.table.setRowHeight(row_idx, 60)

            # 0 · N°
            num_item = QTableWidgetItem(f"#{row_data['id']}")
            num_item.setTextAlignment(Qt.AlignCenter)
            num_item.setForeground(QColor("#94a3b8"))
            self.table.setItem(row_idx, 0, num_item)

            # 1 · Date
            date_item = QTableWidgetItem(str(row_data["date"]))
            date_item.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(row_idx, 1, date_item)

            # 2 · Type (badge widget)
            type_widget = QWidget()
            tl = QHBoxLayout(type_widget)
            tl.setContentsMargins(6, 0, 6, 0)
            tl.setAlignment(Qt.AlignCenter)
            tl.addWidget(self._make_type_badge(str(row_data["type"])))
            self.table.setCellWidget(row_idx, 2, type_widget)

            # 3 · Client
            self.table.setItem(row_idx, 3, QTableWidgetItem(str(row_data["client_name"])))

            # 4 · Montant
            amount_item = QTableWidgetItem(f"{row_data['amount']:,.0f} €")
            amount_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            amount_item.setForeground(QColor("#10b981"))
            f = QFont()
            f.setBold(True)
            amount_item.setFont(f)
            self.table.setItem(row_idx, 4, amount_item)

            # 5 · Statut (badge widget)
            status_widget = QWidget()
            sl = QHBoxLayout(status_widget)
            sl.setContentsMargins(6, 0, 6, 0)
            sl.setAlignment(Qt.AlignCenter)
            sl.addWidget(self._make_status_badge(row_data["_computed_status"]))
            self.table.setCellWidget(row_idx, 5, status_widget)

            # 6 · Actions
            actions_widget = QWidget()
            al = QHBoxLayout(actions_widget)
            al.setContentsMargins(6, 0, 6, 0)
            al.setSpacing(6)
            al.setAlignment(Qt.AlignCenter)

            open_btn = QPushButton("Ouvrir")
            open_btn.setToolTip("Ouvrir le fichier")
            open_btn.setFixedHeight(34)
            open_btn.setMinimumWidth(68)
            open_btn.setStyleSheet("""
                QPushButton {
                    background-color: #eff6ff;
                    color: #2563eb;
                    border: 1px solid #bfdbfe;
                    border-radius: 7px;
                    font-size: 12px;
                    font-weight: bold;
                    padding: 0 10px;
                }
                QPushButton:hover { background-color: #dbeafe; }
                QPushButton:pressed { background-color: #bfdbfe; }
            """)
            open_btn.clicked.connect(
                lambda _, fp=row_data["filepath"]: self.open_file_path(fp)
            )

            del_btn = QPushButton("Suppr.")
            del_btn.setToolTip("Supprimer ce document")
            del_btn.setFixedHeight(34)
            del_btn.setMinimumWidth(68)
            del_btn.setStyleSheet("""
                QPushButton {
                    background-color: #fff1f2;
                    color: #dc2626;
                    border: 1px solid #fecdd3;
                    border-radius: 7px;
                    font-size: 12px;
                    font-weight: bold;
                    padding: 0 10px;
                }
                QPushButton:hover { background-color: #ffe4e6; }
                QPushButton:pressed { background-color: #fecdd3; }
            """)
            del_btn.clicked.connect(
                lambda _, doc_id=row_data["id"]: self.delete_document(doc_id)
            )

            al.addWidget(open_btn)
            al.addWidget(del_btn)
            self.table.setCellWidget(row_idx, 6, actions_widget)

    # ── Actions ───────────────────────────────────────────────────

    def open_file_path(self, filepath):
        if not filepath:
            QMessageBox.warning(self, "Fichier manquant", "Aucun fichier associé à ce document.")
            return
        if os.path.exists(filepath):
            try:
                os.startfile(filepath)
            except Exception as e:
                QMessageBox.critical(self, "Erreur", f"Impossible d'ouvrir : {str(e)}")
        else:
            QMessageBox.warning(self, "Introuvable",
                                f"Le fichier n'existe pas :\n{filepath}")

    def delete_document(self, doc_id: int):
        reply = QMessageBox.question(
            self, "Confirmer la suppression",
            f"Supprimer le document #{doc_id} ?\nCette action est irréversible.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM payments WHERE invoice_id = ?", (doc_id,))
            cursor.execute("DELETE FROM invoices WHERE id = ?", (doc_id,))
            conn.commit()
            conn.close()
            self.load_data()
