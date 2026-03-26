from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QFrame, QGridLayout)
from PySide6.QtCore import Qt, QMargins, QSize
from PySide6.QtGui import QPainter
from PySide6.QtCharts import QChart, QChartView, QBarSeries, QBarSet, QBarCategoryAxis, QValueAxis, QLegend
from database import get_db_connection
from datetime import datetime, timedelta

class Dashboard(QWidget):
    def __init__(self):
        super().__init__()
        self.kpi_widgets = {}
        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(30, 20, 30, 30)
        self.main_layout.setSpacing(25)
        
        # KPI Cards Section
        self.kpi_layout = QHBoxLayout()
        self.kpi_layout.setSpacing(20)
        
        # Placeholders for KPIs (Title, Value, Theme Color)
        # Based on user request
        kpi_configs = [
            ("NET_PROFIT", "Bénéfice Net (Mois)", "€ 0", "#8e44ad"), # Violet pour la rentabilité
            ("UNPAID_TOTAL", "Total Impayés", "€ 0", "#e74c3c"),
            ("CA_MONTH", "CA Encaissé (Mois)", "€ 0", "#2ecc71"),
            ("PENDING_QUOTES", "Devis en attente", "0", "#f39c12")
        ]
        
        for key, title, value, color in kpi_configs:
            # First card is wider as per reference (Bénéfice Net)
            is_large = (key == "NET_PROFIT")
            card, value_label = self.create_kpi_card(title, value, color, is_large)
            self.kpi_layout.addWidget(card)
            if is_large:
                self.kpi_layout.setStretchFactor(card, 3)
            else:
                self.kpi_layout.setStretchFactor(card, 2)
            self.kpi_widgets[key] = value_label
            
        self.main_layout.addLayout(self.kpi_layout)
        
        # Middle Section (Charts + Notifications)
        middle_layout = QHBoxLayout()
        middle_layout.setSpacing(25)
        
        # Left: Revenue Chart
        self.chart_frame = QFrame()
        self.chart_frame.setObjectName("Card")
        self.chart_container = QVBoxLayout(self.chart_frame)
        middle_layout.addWidget(self.chart_frame, 2)
        
        # Right: Notifications
        self.notif_frame = QFrame()
        self.notif_frame.setObjectName("Card")
        notif_layout = QVBoxLayout(self.notif_frame)
        notif_layout.setContentsMargins(20, 20, 20, 20)
        
        notif_title = QLabel("Notifications")
        notif_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1e272e; margin-bottom: 10px;")
        notif_layout.addWidget(notif_title)
        
        self.notif_list = QVBoxLayout()
        notif_layout.addLayout(self.notif_list)
        
        notif_layout.addStretch()
        middle_layout.addWidget(self.notif_frame, 1)
        
        self.main_layout.addLayout(middle_layout)
        self.main_layout.addStretch()

    def load_data(self, *args):
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # 1. Total Impayés
        cursor.execute('''
            SELECT SUM(i.amount - IFNULL((SELECT SUM(amount) FROM payments WHERE invoice_id = i.id), 0)) as unpaid_total 
            FROM invoices i WHERE status IN ('Unpaid', 'Partial')
        ''')
        unpaid_row = cursor.fetchone()
        unpaid_total = unpaid_row['unpaid_total'] if unpaid_row and unpaid_row['unpaid_total'] else 0
        self.kpi_widgets["UNPAID_TOTAL"].setText(f"€ {unpaid_total:,.0f}".replace(",", "."))

        # 2. CA du mois (Actual payments)
        current_month = datetime.now().strftime("%Y-%m")
        cursor.execute("SELECT SUM(amount) as total FROM payments WHERE date LIKE ?", (f"{current_month}%",))
        ca_m_row = cursor.fetchone()
        ca_m = ca_m_row['total'] if ca_m_row and ca_m_row['total'] else 0
        self.kpi_widgets["CA_MONTH"].setText(f"€ {ca_m:,.0f}".replace(",", "."))

        # 3. Devis en attente
        cursor.execute("SELECT COUNT(*) as count FROM rentals WHERE status IN ('En attente', 'Devis', 'Brouillon')")
        pending_row = cursor.fetchone()
        pending_quotes = pending_row['count'] if pending_row and pending_row['count'] else 0
        self.kpi_widgets["PENDING_QUOTES"].setText(str(pending_quotes))

        # 4. Bénéfice Net (Mois)
        cursor.execute("SELECT SUM(amount) as total FROM expenses WHERE date LIKE ?", (f"{current_month}%",))
        exp_m_row = cursor.fetchone()
        exp_m = exp_m_row['total'] if exp_m_row and exp_m_row['total'] else 0
        net_profit = ca_m - exp_m
        self.kpi_widgets["NET_PROFIT"].setText(f"€ {net_profit:,.0f}".replace(",", "."))

        # Update Notifications (Dynamic)
        self.update_notifications(cursor)

        # Update Chart
        self.update_chart(cursor)
        
        conn.close()

    def update_notifications(self, cursor):
        # Clear current list
        for i in reversed(range(self.notif_list.count())): 
            item = self.notif_list.takeAt(i)
            widget = item.widget()
            if widget:
                widget.setParent(None)

        # 1. Insurance Alerts (Next 30 days)
        today = datetime.now().strftime("%Y-%m-%d")
        next_month = (datetime.now() + timedelta(days=30)).strftime("%Y-%m-%d")
        cursor.execute("SELECT brand, model, insurance_expiry FROM vehicles WHERE insurance_expiry BETWEEN ? AND ?", (today, next_month))
        for row in cursor.fetchall():
            self.add_notification(f"Assurance expire : {row['brand']} {row['model']} ({row['insurance_expiry']})", self.notif_list)

        # 2. Maintenance Alerts (Next 15 days)
        next_fortnight = (datetime.now() + timedelta(days=15)).strftime("%Y-%m-%d")
        cursor.execute("SELECT brand, model, maintenance_due FROM vehicles WHERE maintenance_due BETWEEN ? AND ?", (today, next_fortnight))
        for row in cursor.fetchall():
            self.add_notification(f"Entretien requis : {row['brand']} {row['model']} ({row['maintenance_due']})", self.notif_list)

        # 3. Unpaid Invoices
        cursor.execute("SELECT amount, date FROM invoices WHERE status='Unpaid' LIMIT 3")
        for row in cursor.fetchall():
            self.add_notification(f"Impayé : {row['amount']}€ du {row['date']}", self.notif_list)

        if self.notif_list.count() == 0:
            self.add_notification("Aucune alerte en attente", self.notif_list)

    def create_kpi_card(self, title, value, color, is_large=False):
        card = QFrame()
        card.setObjectName("Card")
        card.setFixedHeight(160 if is_large else 160)
        card.setStyleSheet("""
            QFrame#Card {
                background-color: white;
                border-radius: 15px;
                padding: 20px;
            }
        """)
        
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(10)
        
        title_label = QLabel(title)
        title_label.setWordWrap(True)
        title_label.setStyleSheet("color: #1e272e; font-size: 16px; font-weight: 500;")
        
        value_label = QLabel(value)
        if is_large:
            value_label.setStyleSheet(f"color: {color}; font-size: 42px; font-weight: bold; margin-top: 10px;")
        else:
            value_label.setStyleSheet(f"color: {color}; font-size: 36px; font-weight: bold;")
            value_label.setAlignment(Qt.AlignCenter)
            title_label.setAlignment(Qt.AlignCenter)
        
        card_layout.addWidget(title_label)
        card_layout.addWidget(value_label)
        card_layout.addStretch()
        
        return card, value_label

    def add_notification(self, text, layout):
        item = QWidget()
        item_layout = QVBoxLayout(item)
        item_layout.setContentsMargins(0, 10, 0, 10)
        
        lbl = QLabel(text)
        lbl.setStyleSheet("font-size: 14px; color: #1e272e;")
        item_layout.addWidget(lbl)
        
        line = QFrame()
        line.setFrameShape(QFrame.HLine)
        line.setStyleSheet("background-color: #f1f2f6;")
        item_layout.addWidget(line)
        
        layout.addWidget(item)

    def update_chart(self, cursor):
        # Clear previous chart
        for i in reversed(range(self.chart_container.count())): 
            widget = self.chart_container.itemAt(i).widget()
            if widget:
                widget.setParent(None)

        # Title for the chart area
        title_lbl = QLabel("Revenus mensuels")
        title_lbl.setStyleSheet("font-size: 18px; font-weight: bold; color: #1e272e; margin-bottom: 5px;")
        self.chart_container.addWidget(title_lbl)

        # Fetch data for last 6 months
        months = []
        sales_data = []
        rentals_data = []
        
        import datetime as dt
        now = dt.datetime.now()
        # Ensure we always show 6 items as in the reference
        for i in range(5, -1, -1):
            target_date = now - dt.timedelta(days=i*30)
            month_str = target_date.strftime("%Y-%m")
            months.append(target_date.strftime("%b"))
            
            # Actual payments received this month
            cursor.execute("SELECT SUM(amount) as total FROM payments WHERE date LIKE ?", (f"{month_str}%",))
            sales_data.append((cursor.fetchone()['total'] or 0) / 1000.0) # Using sales_data for all payments to simplify
            rentals_data.append(0) # We'll just show one bar per month for payments for now, or distinguish by type if needed

        # Create Bar Series
        set_sales = QBarSet("Ventes")
        set_rentals = QBarSet("Location")
        
        # Colors matching reference
        set_sales.setColor("#2e86de") # Vivid blue
        set_rentals.setColor("#74b9ff") # Light blue
        
        set_sales.append(sales_data)
        set_rentals.append(rentals_data)
        
        series = QBarSeries()
        series.append(set_rentals) # Light first to match reference visual order
        series.append(set_sales)
        
        # Create Chart
        chart = QChart()
        chart.addSeries(series)
        chart.setAnimationOptions(QChart.SeriesAnimations)
        chart.setBackgroundVisible(False)
        chart.setMargins(QMargins(10, 10, 10, 10)) # Small margin to avoid label clipping
        chart.layout().setContentsMargins(0, 0, 0, 0)
        
        # Axes
        axis_x = QBarCategoryAxis()
        axis_x.append(months)
        chart.addAxis(axis_x, Qt.AlignBottom)
        series.attachAxis(axis_x)
        
        max_val = max(max(sales_data), max(rentals_data), 10) * 1.2
        axis_y = QValueAxis()
        axis_y.setRange(0, max_val)
        axis_y.setLabelFormat("%.0f k")
        chart.addAxis(axis_y, Qt.AlignLeft)
        series.attachAxis(axis_y)
        
        # Legend styling to match reference
        chart.legend().setVisible(True)
        chart.legend().setAlignment(Qt.AlignRight)
        chart.legend().setMarkerShape(QLegend.MarkerShapeCircle)
        
        chart_view = QChartView(chart)
        chart_view.setRenderHint(QPainter.Antialiasing)
        chart_view.setMinimumHeight(300)
        
        from PySide6.QtWidgets import QSizePolicy
        chart_view.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        
        self.chart_container.addWidget(chart_view)
