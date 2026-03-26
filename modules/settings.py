from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLineEdit,
                               QPushButton, QLabel, QMessageBox, QFrame, QStyle,
                               QGraphicsDropShadowEffect, QFileDialog, QScrollArea)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QColor, QIcon
from database import get_db_connection, DB_NAME
import shutil
import datetime
import os

class Settings(QWidget):
    def __init__(self, main_window=None):
        super().__init__()
        self.main_window = main_window
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        self.setObjectName("SettingsPage")
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        
        # Scroll Area for Responsiveness
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet("QScrollArea { border: none; background-color: #f5f6fa; }")
        
        self.container = QWidget()
        self.container.setStyleSheet("background-color: #f5f6fa;")
        self.main_layout = QVBoxLayout(self.container)
        self.main_layout.setContentsMargins(30, 20, 30, 30)
        self.main_layout.setSpacing(25)
        
        # --- HEADER ---
        header_layout = QHBoxLayout()
        self.page_title = QLabel("Paramètres")
        self.page_title.setStyleSheet("font-size: 24px; font-weight: bold; color: #1e293b;")
        header_layout.addWidget(self.page_title)
        header_layout.addStretch()
        
        icon_btn_style = "background: white; border-radius: 8px; border: 1px solid #e2e8f0; padding: 5px;"
        btn_search = QPushButton()
        btn_search.setIcon(self.style().standardIcon(QStyle.SP_FileDialogContentsView))
        btn_search.setFixedSize(40, 40)
        btn_search.setStyleSheet(icon_btn_style)
        header_layout.addWidget(btn_search)
        
        btn_user = QPushButton()
        btn_user.setIcon(self.style().standardIcon(QStyle.SP_FileDialogNewFolder))
        btn_user.setFixedSize(40, 40)
        btn_user.setStyleSheet(icon_btn_style)
        header_layout.addWidget(btn_user)
        
        self.main_layout.addLayout(header_layout)
        
        # --- 1. COMPANY INFO CARD ---
        self.info_card = QFrame()
        self.info_card.setObjectName("WhiteCard")
        self.info_card.setStyleSheet("background-color: white; border-radius: 12px;")
        info_layout = QVBoxLayout(self.info_card)
        info_layout.setContentsMargins(25, 25, 25, 25)
        info_layout.setSpacing(20)
        
        info_title = QLabel("Informations sur l'entreprise")
        info_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1e293b;")
        info_layout.addWidget(info_title)
        
        grid = QGridLayout()
        grid.setSpacing(15)
        
        label_style = "color: #1e293b; font-weight: 600; font-size: 15px;"
        input_style = "border-radius: 8px; border: 1px solid #e2e8f0; padding: 10px; background: #f8fafc;"
        
        # Row 1
        l1 = QLabel("Nom de l'entreprise")
        l1.setStyleSheet(label_style)
        self.company_name = QLineEdit()
        self.company_name.setPlaceholderText("Auto Pro SA")
        self.company_name.setStyleSheet(input_style)
        grid.addWidget(l1, 0, 0)
        grid.addWidget(self.company_name, 1, 0)
        
        l2 = QLabel("Adresse email")
        l2.setStyleSheet(label_style)
        self.company_email = QLineEdit()
        self.company_email.setPlaceholderText("contact@exemple.com")
        self.company_email.setStyleSheet(input_style)
        grid.addWidget(l2, 0, 1)
        grid.addWidget(self.company_email, 1, 1)
        
        # Row 2
        l3 = QLabel("Téléphone")
        l3.setStyleSheet(label_style)
        self.company_phone = QLineEdit()
        self.company_phone.setPlaceholderText("0123456789")
        self.company_phone.setStyleSheet(input_style)
        grid.addWidget(l3, 2, 0)
        grid.addWidget(self.company_phone, 3, 0)
        
        l4 = QLabel("Logo")
        l4.setStyleSheet(label_style)
        logo_layout = QHBoxLayout()
        self.company_logo_path = QLineEdit()
        self.company_logo_path.setPlaceholderText("Chemin du logo...")
        self.company_logo_path.setStyleSheet(input_style)
        self.btn_change_logo = QPushButton("Changer...")
        self.btn_change_logo.setStyleSheet("background: #f1f5f9; border-radius: 8px; padding: 10px 15px; font-weight: bold;")
        self.btn_change_logo.clicked.connect(self.select_logo)
        logo_layout.addWidget(self.company_logo_path)
        logo_layout.addWidget(self.btn_change_logo)
        grid.addWidget(l4, 2, 1)
        grid.addLayout(logo_layout, 3, 1)
        
        # Row 3 (New fields)
        l5 = QLabel("Adresse Physique")
        l5.setStyleSheet(label_style)
        self.company_address = QLineEdit()
        self.company_address.setPlaceholderText("123 Rue de l'Auto, Ville")
        self.company_address.setStyleSheet(input_style)
        grid.addWidget(l5, 4, 0)
        grid.addWidget(self.company_address, 5, 0)
        
        l6 = QLabel("RNC / Matricule Fiscale")
        l6.setStyleSheet(label_style)
        self.company_rnc = QLineEdit()
        self.company_rnc.setPlaceholderText("123456789-A")
        self.company_rnc.setStyleSheet(input_style)
        grid.addWidget(l6, 4, 1)
        grid.addWidget(self.company_rnc, 5, 1)
        
        info_layout.addLayout(grid)
        self._add_shadow(self.info_card)
        self.main_layout.addWidget(self.info_card)

        # --- 2. LEGAL INFO CARD ---
        self.legal_card = self._make_card("Informations légales & Document")
        legal_grid = QGridLayout()
        legal_grid.setSpacing(15)

        fields_legal = [
            ("Slogan / Activité",      "company_slogan",   "Achat & vente en ligne - sous-traitance - logistique"),
            ("Site web",               "company_website",  "www.e-somba.com"),
            ("Délai de paiement",      "payment_delay",    "30 Jours"),
            ("ID NAT",                 "id_nat",           "01-F4300-N63698W"),
            ("RCCM",                   "rccm",             "KNG/RCCM/20-B-01455"),
            ("N° IMPÔT",               "impot",            "A2032516T"),
        ]
        self._legal_fields = {}
        for i, (label, key, placeholder) in enumerate(fields_legal):
            row, col = divmod(i, 2)
            lbl = QLabel(label)
            lbl.setStyleSheet(label_style)
            inp = QLineEdit()
            inp.setPlaceholderText(placeholder)
            inp.setStyleSheet(input_style)
            legal_grid.addWidget(lbl, row * 2,     col)
            legal_grid.addWidget(inp, row * 2 + 1, col)
            self._legal_fields[key] = inp

        self.legal_card.layout().addLayout(legal_grid)
        self.main_layout.addWidget(self.legal_card)

        # --- 3. BANKS CARD ---
        self.banks_card = self._make_card("Coordonnées Bancaires (pour les factures)")
        banks_grid = QGridLayout()
        banks_grid.setSpacing(15)

        bank_fields = [
            # (Label, key, placeholder, col)
            ("Banque 1 — Nom",      "bank1_name",     "Trust Merchant Bank (TMB)",    0),
            ("Banque 2 — Nom",      "bank2_name",     "Equitybcdc",                    1),
            ("Intitulé 1",          "bank1_intitule", "ESOMBA SARL",                   0),
            ("Intitulé 2",          "bank2_intitule", "ESOMBA SARL",                   1),
            ("N° Compte 1",         "bank1_compte",   "00017-24100-39173890001-31 USD",0),
            ("N° Compte 2",         "bank2_compte",   "00011-15063-32000897879-46 USD",1),
            ("Code Swift 1",        "bank1_swift",    "TRMSCD3L",                      0),
            ("Code Swift 2",        "bank2_swift",    "BCDCCDKI",                      1),
            ("Adresse Banque 1",    "bank1_adresse",  "177 Blvrd de libération, Bunia",0),
            ("Adresse Banque 2",    "bank2_adresse",  "15 Blvd du 30 juin, Kinshasa",  1),
        ]
        self._bank_fields = {}
        for i, (label, key, placeholder, col) in enumerate(bank_fields):
            row_base = (i // 2) * 2
            lbl = QLabel(label)
            lbl.setStyleSheet(label_style)
            inp = QLineEdit()
            inp.setPlaceholderText(placeholder)
            inp.setStyleSheet(input_style)
            banks_grid.addWidget(lbl, row_base,     col)
            banks_grid.addWidget(inp, row_base + 1, col)
            self._bank_fields[key] = inp

        self.banks_card.layout().addLayout(banks_grid)
        self.main_layout.addWidget(self.banks_card)

        # --- 4. SIGNATORIES CARD ---
        self.sig_card = self._make_card("Signataires des Documents")
        sig_grid = QGridLayout()
        sig_grid.setSpacing(15)

        sig_fields = [
            ("Nom Signataire 1",   "sig1_name",  "Samuel BEDIDJO",         0),
            ("Nom Signataire 2",   "sig2_name",  "Amani NDUNGO",           1),
            ("Titre Signataire 1", "sig1_title", "Administrateur Général", 0),
            ("Titre Signataire 2", "sig2_title", "Comptable",              1),
        ]
        self._sig_fields = {}
        for i, (label, key, placeholder, col) in enumerate(sig_fields):
            row_base = (i // 2) * 2
            lbl = QLabel(label)
            lbl.setStyleSheet(label_style)
            inp = QLineEdit()
            inp.setPlaceholderText(placeholder)
            inp.setStyleSheet(input_style)
            sig_grid.addWidget(lbl, row_base,     col)
            sig_grid.addWidget(inp, row_base + 1, col)
            self._sig_fields[key] = inp

        self.sig_card.layout().addLayout(sig_grid)
        self.main_layout.addWidget(self.sig_card)
        mid_layout = QHBoxLayout()
        mid_layout.setSpacing(25)
        
        # Affichage Card
        self.display_card = QFrame()
        self.display_card.setStyleSheet("background-color: white; border-radius: 12px;")
        self.display_card.setMinimumWidth(250)
        disp_layout = QVBoxLayout(self.display_card)
        disp_layout.setContentsMargins(25, 25, 25, 25)
        
        disp_title = QLabel("Affichage")
        disp_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1e293b; margin-bottom: 10px;")
        disp_layout.addWidget(disp_title)
        
        self.btn_dark_mode = QPushButton("  activer le mode sombre")
        self.btn_dark_mode.setIcon(self.style().standardIcon(QStyle.SP_DialogApplyButton)) 
        self.btn_dark_mode.setCheckable(True)
        self.btn_dark_mode.setFixedHeight(40)
        self.btn_dark_mode.setStyleSheet("""
            QPushButton { 
                background: #3b82f6; color: white; border-radius: 6px; 
                text-align: left; padding-left: 10px; font-weight: bold;
            }
            QPushButton:unchecked { background: #e2e8f0; color: #64748b; }
        """)
        disp_layout.addWidget(self.btn_dark_mode)
        disp_layout.addStretch()
        
        self._add_shadow(self.display_card)
        mid_layout.addWidget(self.display_card, 1)
        
        # TVA Card
        self.tva_card = QFrame()
        self.tva_card.setStyleSheet("background-color: white; border-radius: 12px;")
        self.tva_card.setMinimumWidth(250)
        tva_layout = QVBoxLayout(self.tva_card)
        tva_layout.setContentsMargins(25, 25, 25, 25)
        
        tva_title = QLabel("Fiscalité")
        tva_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1e293b; margin-bottom: 10px;")
        tva_layout.addWidget(tva_title)
        
        l_tva = QLabel("Taux TVA (%)")
        l_tva.setStyleSheet(label_style)
        self.tva_rate = QLineEdit()
        self.tva_rate.setStyleSheet(input_style)
        tva_layout.addWidget(l_tva)
        tva_layout.addWidget(self.tva_rate)
        tva_layout.addStretch()
        
        self._add_shadow(self.tva_card)
        mid_layout.addWidget(self.tva_card, 1)
        
        # DB Actions Card
        self.db_card = QFrame()
        self.db_card.setStyleSheet("background-color: white; border-radius: 12px;")
        self.db_card.setMinimumWidth(250)
        db_layout = QVBoxLayout(self.db_card)
        db_layout.setContentsMargins(25, 25, 25, 25)
        db_layout.setSpacing(15)
        
        db_title = QLabel("Maintenance")
        db_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1e293b; text-align: center;")
        db_layout.addWidget(db_title)
        
        self.btn_backup = QPushButton("Sauvegarder la Base")
        self.btn_backup.setFixedHeight(45)
        self.btn_backup.setStyleSheet("""
            QPushButton { background: #007bff; color: white; border-radius: 8px; font-weight: bold; }
            QPushButton:hover { background: #0056b3; }
        """)
        self.btn_backup.clicked.connect(self.backup_database)
        db_layout.addWidget(self.btn_backup)
        
        self.btn_reset = QPushButton("  Réinitialiser")
        self.btn_reset.setIcon(self.style().standardIcon(QStyle.SP_BrowserReload))
        self.btn_reset.setFixedHeight(45)
        self.btn_reset.setStyleSheet("""
            QPushButton { background: #f8fafc; color: #1e293b; border: 1px solid #e2e8f0; border-radius: 8px; font-weight: bold; }
            QPushButton:hover { background: #f1f5f9; }
        """)
        db_layout.addWidget(self.btn_reset)
        
        self._add_shadow(self.db_card)
        mid_layout.addWidget(self.db_card, 1)
        
        self.main_layout.addLayout(mid_layout)
        
        # --- SAVE BUTTON ---
        footer_layout = QHBoxLayout()
        footer_layout.addStretch()
        self.save_btn = QPushButton("Sauvegarder les Paramètres")
        self.save_btn.setObjectName("PrimaryButton")
        self.save_btn.setFixedHeight(50)
        self.save_btn.setMinimumWidth(300)
        self.save_btn.clicked.connect(self.save_settings)
        footer_layout.addWidget(self.save_btn)
        self.main_layout.addLayout(footer_layout)
        
        self.main_layout.addStretch()
        
        self.scroll.setWidget(self.container)
        outer_layout.addWidget(self.scroll)

    def _make_card(self, title: str) -> QFrame:
        """Crée une carte blanche avec titre et retourne le frame."""
        card = QFrame()
        card.setObjectName("WhiteCard")
        card.setStyleSheet("background-color: white; border-radius: 12px;")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)
        t = QLabel(title)
        t.setStyleSheet("font-size: 16px; font-weight: bold; color: #1e293b;")
        layout.addWidget(t)
        self._add_shadow(card)
        return card

    def _add_shadow(self, widget):
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setXOffset(0)
        shadow.setYOffset(4)
        shadow.setColor(QColor(0, 0, 0, 15))
        widget.setGraphicsEffect(shadow)

    def select_logo(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Choisir le logo", "", "Images (*.png *.jpg *.jpeg)")
        if file_path:
            self.company_logo_path.setText(file_path)

    def load_data(self, *args):
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT key, value FROM settings")
        s = {row['key']: row['value'] for row in cursor.fetchall()}
        conn.close()

        # Company
        if 'company_name'    in s: self.company_name.setText(s['company_name'])
        if 'company_email'   in s: self.company_email.setText(s['company_email'])
        if 'company_phone'   in s: self.company_phone.setText(s['company_phone'])
        if 'company_address' in s: self.company_address.setText(s['company_address'])
        if 'company_rnc'     in s: self.company_rnc.setText(s['company_rnc'])
        if 'company_logo'    in s: self.company_logo_path.setText(s['company_logo'])
        if 'tva_rate'        in s: self.tva_rate.setText(s['tva_rate'])
        if 'dark_mode'       in s: self.btn_dark_mode.setChecked(s['dark_mode'] == 'True')

        # Legal
        for key, inp in self._legal_fields.items():
            if key in s:
                inp.setText(s[key])

        # Banks
        for key, inp in self._bank_fields.items():
            if key in s:
                inp.setText(s[key])

        # Signatories
        for key, inp in self._sig_fields.items():
            if key in s:
                inp.setText(s[key])

    def save_settings(self):
        try:
            print("DEBUG: Sauvegarde des paramètres lancée...")
            conn = get_db_connection()
            cursor = conn.cursor()

            data = [
                ('company_name',    self.company_name.text()),
                ('company_email',   self.company_email.text()),
                ('company_phone',   self.company_phone.text()),
                ('company_address', self.company_address.text()),
                ('company_rnc',     self.company_rnc.text()),
                ('company_logo',    self.company_logo_path.text()),
                ('tva_rate',        self.tva_rate.text()),
                ('dark_mode',       str(self.btn_dark_mode.isChecked())),
            ]

            # Legal fields
            for key, inp in self._legal_fields.items():
                data.append((key, inp.text()))

            # Bank fields
            for key, inp in self._bank_fields.items():
                data.append((key, inp.text()))

            # Signatory fields
            for key, inp in self._sig_fields.items():
                data.append((key, inp.text()))

            for key, value in data:
                cursor.execute(
                    "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
                    (key, value)
                )

            conn.commit()
            conn.close()

            if self.main_window:
                try:
                    self.main_window.refresh_all()
                except Exception as e:
                    print(f"DEBUG Error in refresh_all: {e}")

            QMessageBox.information(self, "Succès", "Paramètres enregistrés avec succès.")
            print("DEBUG: Sauvegarde terminée avec succès.")

        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"DEBUG Error in save_settings:\n{error_details}")
            QMessageBox.critical(self, "Erreur",
                                 f"Erreur lors de la sauvegarde :\n{str(e)}\n\nDétails :\n{error_details}")

    def backup_database(self):
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_name = f"backup_{DB_NAME}_{timestamp}.db"
        try:
            shutil.copy(DB_NAME, backup_name)
            QMessageBox.information(self, "Succès", f"Sauvegarde créée : {backup_name}")
        except Exception as e:
            QMessageBox.critical(self, "Erreur", f"Erreur lors de la sauvegarde : {str(e)}")
