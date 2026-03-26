"""
Générateur PDF – ELECTRONIC SOMBA SARL
Reproduit fidèlement la mise en page de la facture modèle 101/11/2025.
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Table, TableStyle, Paragraph,
    Spacer, HRFlowable, KeepTogether
)
from reportlab.pdfgen import canvas as rl_canvas
from datetime import datetime
import os
import locale

PAGE_W, PAGE_H = A4          # 595 x 842 pts
MARGIN_L = 1.5 * cm
MARGIN_R = 1.5 * cm
MARGIN_T = 1.5 * cm
MARGIN_B = 2.0 * cm

# ── Colors ──────────────────────────────────────────────────────
C_DARK   = colors.HexColor("#1a1a2e")
C_BLUE   = colors.HexColor("#003087")
C_GREY   = colors.HexColor("#555555")
C_LIGHT  = colors.HexColor("#f0f4ff")
C_WHITE  = colors.white
C_BLACK  = colors.black
C_HEADER_BG = colors.HexColor("#003087")   # bleu foncé pour header table


def _num_to_words_fr(n: float) -> str:
    """Conversion simple d'un montant en lettres (USD)."""
    ones = ["", "un", "deux", "trois", "quatre", "cinq", "six", "sept",
            "huit", "neuf", "dix", "onze", "douze", "treize", "quatorze",
            "quinze", "seize", "dix-sept", "dix-huit", "dix-neuf"]
    tens = ["", "", "vingt", "trente", "quarante", "cinquante",
            "soixante", "soixante-dix", "quatre-vingt", "quatre-vingt-dix"]

    def below_1000(x):
        if x == 0:
            return ""
        elif x < 20:
            return ones[x]
        elif x < 100:
            t, o = divmod(x, 10)
            if t == 7:
                return "soixante-" + ones[10 + o]
            elif t == 9:
                return "quatre-vingt-" + ones[o] if o else "quatre-vingt-dix"
            elif t == 8:
                return "quatre-vingts" if o == 0 else "quatre-vingt-" + ones[o]
            return tens[t] + ("-" + ones[o] if o else "")
        else:
            h, r = divmod(x, 100)
            return (ones[h] + " cent" + ("s" if r == 0 and h > 1 else "")) + \
                   (" " + below_1000(r) if r else "")

    total = int(round(n))
    if total == 0:
        return "zéro dollar américain"
    cents = int(round((n - total) * 100))
    if total < 1000:
        w = below_1000(total)
    elif total < 1_000_000:
        m, r = divmod(total, 1000)
        w = below_1000(m) + " mille" + (" " + below_1000(r) if r else "")
    else:
        return f"{total} dollars américains"

    result = w + " dollar" + ("s" if total > 1 else "") + " américain" + ("s" if total > 1 else "")
    if cents:
        result += f" et {below_1000(cents)} cent" + ("s" if cents > 1 else "")
    return result


class EsombaInvoicePDF:
    """Génère une facture au format ELECTRONIC SOMBA SARL."""

    def __init__(self, output_dir: str = "documents"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    # ── Public entry points ─────────────────────────────────────

    def generate_rental_invoice(self, invoice_data: dict, client_data: dict,
                                vehicle_data: dict, rental_data: dict,
                                company_settings: dict, doc_type: str = "CONTRAT") -> str:
        """Génère un contrat (ou devis) de location."""
        inv_num = invoice_data.get("id", "000")
        date_str = invoice_data.get("date", datetime.now().strftime("%Y-%m-%d"))
        prefix = "Devis" if doc_type.upper() == "DEVIS" else "Contrat"
        filename = f"{prefix}_Location_{inv_num}_{datetime.now().strftime('%Y%m%d')}.pdf"
        filepath = os.path.join(self.output_dir, filename)

        # Build line items
        qty = rental_data.get("duration_days", 1) or 1
        brand = vehicle_data.get("brand", "")
        model = vehicle_data.get("model", "")
        reg   = vehicle_data.get("registration", "")
        start = rental_data.get("start_date", "")
        end   = rental_data.get("end_date", "")
        pu    = invoice_data.get("amount", 0) / qty if qty else invoice_data.get("amount", 0)
        total = invoice_data.get("amount", 0)

        objet = (f"Location véhicule {brand} {model} – "
                 f"du {start} au {end}")

        lines = [{
            "qty": qty,
            "immat": reg,
            "marque": f"{brand} {model}",
            "debut": start,
            "fin": end,
            "unite": "jour",
            "pu": pu,
            "montant": total,
        }]

        self._build(filepath, invoice_data, client_data, company_settings,
                    objet, lines, doc_type=doc_type)
        return filepath

    def generate_sale_invoice(self, invoice_data: dict, client_data: dict,
                              vehicle_data: dict, company_settings: dict, doc_type: str = "FACTURE") -> str:
        """Génère une facture ou un devis de vente."""
        inv_num = invoice_data.get("id", "000")
        prefix = "Devis" if doc_type.upper() == "DEVIS" else "Facture"
        filename = f"{prefix}_Vente_{inv_num}_{datetime.now().strftime('%Y%m%d')}.pdf"
        filepath = os.path.join(self.output_dir, filename)

        brand = vehicle_data.get("brand", "")
        model = vehicle_data.get("model", "")
        reg   = vehicle_data.get("registration", "")
        total = invoice_data.get("amount", invoice_data.get("price", 0))

        objet = f"Vente véhicule {brand} {model} – immat. {reg}"
        lines = [{
            "qty": 1,
            "immat": reg,
            "marque": f"{brand} {model}",
            "debut": invoice_data.get("date", ""),
            "fin": "",
            "unite": "unité",
            "pu": total,
            "montant": total,
        }]

        self._build(filepath, invoice_data, client_data, company_settings,
                    objet, lines, doc_type=doc_type)
        return filepath

    # ── Core builder ─────────────────────────────────────────────

    def _build(self, filepath: str, invoice_data: dict, client_data: dict,
               company_settings: dict, objet: str, lines: list, doc_type: str = "FACTURE"):

        doc = SimpleDocTemplate(
            filepath, pagesize=A4,
            leftMargin=MARGIN_L, rightMargin=MARGIN_R,
            topMargin=MARGIN_T, bottomMargin=MARGIN_B,
        )

        story = []
        styles = getSampleStyleSheet()

        def para(text, size=10, bold=False, color=C_BLACK,
                 align=TA_LEFT, leading=None):
            style = ParagraphStyle(
                "custom",
                fontName="Helvetica-Bold" if bold else "Helvetica",
                fontSize=size,
                textColor=color,
                alignment=align,
                leading=leading or size * 1.35,
            )
            return Paragraph(str(text), style)

        # ── 1. HEADER ─────────────────────────────────────────
        co   = company_settings
        name = co.get("company_name", "ELECTRONIC SOMBA SARL")
        slogan = co.get("company_slogan",
                        "Achat & vente en ligne - sous-traitance - logistique")
        addr = co.get("company_address",
                      "Quartier bankoko, Avenue de la justice n°13, en ville de Bunia")
        logo_path = co.get("logo_path", "")

        # Left: company info | Right: "FACTURE" label
        if logo_path and os.path.exists(logo_path):
            from reportlab.platypus import Image as RLImage
            logo = RLImage(logo_path, width=3*cm, height=2*cm)
            left_top = logo
        else:
            left_top = para(name, size=14, bold=True, color=C_BLUE)

        header_table = Table(
            [[left_top,
              para(doc_type.upper(), size=28, bold=True,
                   color=C_BLUE, align=TA_RIGHT)]],
            colWidths=["60%", "40%"]
        )
        header_table.setStyle(TableStyle([
            ("VALIGN",  (0, 0), (-1, -1), "TOP"),
            ("ALIGN",   (1, 0), (1, 0), "RIGHT"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(header_table)
        story.append(Spacer(1, 0.15*cm))

        # Company subtitle under logo
        story.append(para(slogan, size=9, color=C_GREY))
        story.append(para(addr,   size=9, color=C_GREY))
        story.append(Spacer(1, 0.3*cm))
        story.append(HRFlowable(width="100%", thickness=1.5,
                                color=C_BLUE, spaceAfter=0.3*cm))

        # ── 2. INFO BOX ──────────────────────────────────────────
        inv_id    = invoice_data.get("id", "")
        inv_date  = invoice_data.get("date",
                                     datetime.now().strftime("%d-%b-%Y"))
        inv_num   = f"{inv_id}/11/2025"
        cli_id    = client_data.get("id", "")
        delai     = co.get("payment_delay", "30 Jours")

        cli_name  = (client_data.get("first_name", "") + " " +
                     client_data.get("name", "")).strip()
        cli_addr  = client_data.get("address", "")
        cli_phone = client_data.get("phone", "")

        if doc_type.upper() == "DEVIS":
            doc_label = "DEVIS N°"
        elif doc_type.upper() == "CONTRAT":
            doc_label = "CONTRAT N°"
        else:
            doc_label = "FACTURE N°"
            
        # Right info table (Date, N° Facture, N° Client, Délai)
        info_data = [
            [para("DATE",        size=9, bold=True, color=C_WHITE),
             para(str(inv_date), size=9, color=C_WHITE)],
            [para(doc_label,     size=9, bold=True, color=C_WHITE),
             para(str(inv_num),  size=9, color=C_WHITE)],
            [para("N° CLIENT",   size=9, bold=True, color=C_WHITE),
             para(str(cli_id),   size=9, color=C_WHITE)],
            [para("DELAI DE PYT",size=9, bold=True, color=C_WHITE),
             para(str(delai),    size=9, color=C_WHITE)],
        ]
        info_table = Table(info_data, colWidths=[3.5*cm, 4.5*cm])
        info_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), C_HEADER_BG),
            ("ROWBACKGROUNDS", (0, 0), (-1, -1),
             [C_HEADER_BG, colors.HexColor("#1a4fa0")]),
            ("GRID",      (0, 0), (-1, -1), 0.5, colors.HexColor("#5577cc")),
            ("VALIGN",    (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING",    (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING",   (0, 0), (-1, -1), 6),
        ]))

        # Left client table
        client_data_rows = [
            [para("CLIENT", size=10, bold=True,
                  color=C_WHITE)],
        ]
        client_header = Table(client_data_rows, colWidths=["100%"])
        client_header.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), C_HEADER_BG),
            ("TOPPADDING",    (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING",   (0, 0), (-1, -1), 8),
        ]))

        client_info_rows = [
            [para("Nom :",     size=9, bold=True),
             para(cli_name,   size=9)],
            [para("Adresse :", size=9, bold=True),
             para(cli_addr,   size=9)],
            [para("Contact :", size=9, bold=True),
             para(cli_phone,  size=9)],
        ]
        client_info = Table(client_info_rows, colWidths=[2.2*cm, 6.8*cm])
        client_info.setStyle(TableStyle([
            ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING",    (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("LEFTPADDING",   (0, 0), (-1, -1), 8),
            ("BACKGROUND",    (0, 0), (-1, -1), C_LIGHT),
            ("BOX",           (0, 0), (-1, -1), 0.5, C_BLUE),
        ]))

        left_block = [client_header, client_info]
        from reportlab.platypus import KeepInFrame
        left_table_wrap = Table(
            [[left_block[0]], [left_block[1]]],
            colWidths=["100%"]
        )

        two_col = Table(
            [[left_table_wrap, info_table]],
            colWidths=["55%", "45%"]
        )
        two_col.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("RIGHTPADDING", (0, 0), (0, -1), 12),
        ]))
        story.append(two_col)
        story.append(Spacer(1, 0.4*cm))

        # ── 3. OBJET ─────────────────────────────────────────────
        story.append(para(f"Objet: {objet}", size=9, bold=True))
        story.append(Spacer(1, 0.3*cm))

        # ── 4. LINES TABLE ───────────────────────────────────────
        col_w = [1.2*cm, 2.3*cm, 3.2*cm, 2.3*cm, 2.3*cm, 1.4*cm, 2.1*cm, 2.4*cm]

        def th(t):
            return para(t, size=8, bold=True, color=C_WHITE, align=TA_CENTER)

        lines_header = [
            [th("Qté"), th("Immatric."), th("Marque"),
             th("Date début"), th("Date de fin"),
             th("Unité"), th("P.U en $"), th("MONTANT $")]
        ]
        for item in lines:
            def tc(v, align=TA_CENTER, bold=False):
                return para(str(v), size=9, align=align, bold=bold)
            lines_header.append([
                tc(item.get("qty",    "")),
                tc(item.get("immat",  "")),
                tc(item.get("marque", "")),
                tc(item.get("debut",  "")),
                tc(item.get("fin",    "")),
                tc(item.get("unite",  "")),
                tc(f"{item.get('pu', 0):,.2f}", align=TA_RIGHT),
                tc(f"{item.get('montant', 0):,.2f}", align=TA_RIGHT, bold=True),
            ])

        lines_table = Table(lines_header, colWidths=col_w, repeatRows=1)
        lines_table.setStyle(TableStyle([
            # Header row
            ("BACKGROUND",    (0, 0), (-1, 0), C_HEADER_BG),
            ("TEXTCOLOR",     (0, 0), (-1, 0), C_WHITE),
            # Data rows alternating
            ("ROWBACKGROUNDS", (0, 1), (-1, -1),
             [C_WHITE, C_LIGHT]),
            ("GRID",          (0, 0), (-1, -1), 0.5,
             colors.HexColor("#cccccc")),
            ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING",    (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(lines_table)
        story.append(Spacer(1, 0.3*cm))

        # ── 5. TERMS + TOTALS ────────────────────────────────────
        total_ht  = sum(l.get("montant", 0) for l in lines)
        tva_rate  = float(co.get("tva_rate", 0))
        tva_amt   = total_ht * tva_rate / 100
        reduction = 0.0
        total_due = total_ht + tva_amt - reduction
        words     = _num_to_words_fr(total_due)

        terms_text = (
            "TERMES ET CONDITIONS\n"
            "1. Le client sera facturé après prestation\n"
            "2. Le 100% du paiement sera effectué par le client "
            "après la présentation de la facture\n"
            "3. Les paiements sont en USD"
        )
        terms_style = ParagraphStyle(
            "terms", fontSize=8, textColor=C_GREY,
            leading=12, alignment=TA_LEFT
        )
        terms_para = Paragraph(terms_text.replace("\n", "<br/>"), terms_style)

        totals_data = [
            [para("Total $",       size=9, bold=True, align=TA_RIGHT),
             para(f"${total_ht:,.2f}", size=9, align=TA_RIGHT)],
            [para(f"TVA {tva_rate:.0f}%", size=9, align=TA_RIGHT),
             para(f"${tva_amt:,.2f}", size=9, align=TA_RIGHT)],
            [para("Réduction acc.", size=9, align=TA_RIGHT),
             para(f"${reduction:,.2f}", size=9, align=TA_RIGHT)],
            [para("Réduction acc.", size=9, align=TA_RIGHT),
             para(f"${reduction:,.2f}", size=9, align=TA_RIGHT)],
            [para("Total dû",      size=10, bold=True, color=C_BLUE,
                  align=TA_RIGHT),
             para(f"${total_due:,.2f}", size=10, bold=True,
                  color=C_BLUE, align=TA_RIGHT)],
        ]
        totals_table = Table(totals_data, colWidths=[3.5*cm, 3.5*cm])
        totals_table.setStyle(TableStyle([
            ("LINEABOVE",  (0, -1), (-1, -1), 1.5, C_BLUE),
            ("TOPPADDING", (0, 0),  (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("BACKGROUND", (0, -1), (-1, -1), C_LIGHT),
        ]))

        bottom_row = Table(
            [[terms_para, totals_table]],
            colWidths=["55%", "45%"]
        )
        bottom_row.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("RIGHTPADDING", (0, 0), (0, -1), 10),
        ]))
        story.append(bottom_row)
        story.append(Spacer(1, 0.2*cm))

        # Montant en lettres
        words_style = ParagraphStyle(
            "words", fontSize=8, fontName="Helvetica-Oblique",
            textColor=C_GREY, alignment=TA_CENTER, leading=11
        )
        story.append(Paragraph(f"nous disons {words}", words_style))
        story.append(Spacer(1, 0.4*cm))
        story.append(HRFlowable(width="100%", thickness=1.0,
                                color=C_BLUE, spaceAfter=0.3*cm))

        # ── 6. BANKING ───────────────────────────────────────────
        bank1 = co.get("bank1", {
            "name":    "Trust Merchant Bank (TMB)",
            "intitule": "ESOMBA SARL",
            "compte":  "00017-24100-39173890001-31 USD",
            "swift":   "TRMSCD3L",
            "adresse": "177 Blvrd de libération, Quartier Lumumba, Bunia, RDC",
        })
        bank2 = co.get("bank2", {
            "name":    "Equitybcdc",
            "intitule": "ESOMBA SARL",
            "compte":  "00011-15063-32000897879-46 USD",
            "swift":   "BCDCCDKI",
            "adresse": "15, Blvard du 30 juin, C/ Gombe, Kinshasa",
        })

        def bank_block(b: dict):
            rows = [
                [para("Banque :",    size=8, bold=True),
                 para(b["name"],     size=8)],
                [para("Intitulé :",  size=8, bold=True),
                 para(b["intitule"], size=8)],
                [para("N° Compte :", size=8, bold=True),
                 para(b["compte"],   size=8)],
                [para("Code Swift :",size=8, bold=True),
                 para(b["swift"],    size=8)],
                [para("Adresse :",   size=8, bold=True),
                 para(b["adresse"],  size=8)],
            ]
            t = Table(rows, colWidths=[2.2*cm, 6.0*cm])
            t.setStyle(TableStyle([
                ("TOPPADDING",    (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                ("LEFTPADDING",   (0, 0), (-1, -1), 4),
            ]))
            return t

        pay_title = para("CONDITIONS ET MODALITÉS DE PAIEMENT",
                         size=9, bold=True, color=C_WHITE)
        pay_title_row = Table([[pay_title]], colWidths=["100%"])
        pay_title_row.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), C_HEADER_BG),
            ("TOPPADDING",    (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING",   (0, 0), (-1, -1), 8),
        ]))
        story.append(pay_title_row)

        pay_sub = para(
            "Payer par cash, chèque ou dans l'un des comptes ci-après:",
            size=8, color=C_GREY
        )
        story.append(pay_sub)
        story.append(Spacer(1, 0.15*cm))

        banks_table = Table(
            [[bank_block(bank1), bank_block(bank2)]],
            colWidths=["50%", "50%"]
        )
        banks_table.setStyle(TableStyle([
            ("BOX",    (0, 0), (-1, -1), 0.5, colors.HexColor("#aaaaaa")),
            ("LINEBEFORE", (1, 0), (1, -1), 0.5, colors.HexColor("#aaaaaa")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        story.append(banks_table)
        story.append(Spacer(1, 0.5*cm))

        # ── 7. SIGNATURES ────────────────────────────────────────
        sig_name1  = co.get("sig1_name",  "Samuel BEDIDJO")
        sig_title1 = co.get("sig1_title", "Administrateur Général")
        sig_name2  = co.get("sig2_name",  "Amani NDUNGO")
        sig_title2 = co.get("sig2_title", "Comptable")

        sig_table = Table(
            [[para(sig_name1,  size=9, bold=True, align=TA_LEFT),
              para(sig_name2,  size=9, bold=True, align=TA_RIGHT)],
             [para(sig_title1, size=8, color=C_GREY, align=TA_LEFT),
              para(sig_title2, size=8, color=C_GREY, align=TA_RIGHT)]],
            colWidths=["50%", "50%"]
        )
        sig_table.setStyle(TableStyle([
            ("TOPPADDING",    (0, 0), (-1, -1), 3),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]))
        story.append(sig_table)
        story.append(Spacer(1, 0.3*cm))
        story.append(HRFlowable(width="100%", thickness=0.8,
                                color=C_BLUE, spaceAfter=0.15*cm))

        # ── 8. FOOTER ────────────────────────────────────────────
        id_nat = co.get("id_nat", "01-F4300-N63698W")
        rccm   = co.get("rccm",   "KNG/RCCM/20-B-01455")
        impot  = co.get("impot",  "A2032516T")
        phone  = co.get("company_phone", "+243822799472 - +243825115810")
        email  = co.get("company_email", "info@e-somba.com")
        website= co.get("company_website", "www.e-somba.com")

        footer_style = ParagraphStyle(
            "footer", fontSize=7.5, textColor=C_GREY,
            alignment=TA_CENTER, leading=11
        )
        story.append(Paragraph(
            f"ID NAT.: {id_nat};  RCCM: {rccm};  IMPOT: {impot}",
            footer_style
        ))
        story.append(Paragraph(addr, footer_style))
        story.append(Paragraph(
            f"{phone}  –  {email}  –  {website}",
            footer_style
        ))

        doc.build(story)
        return filepath

    # ── Backward-compat wrappers for existing calls ───────────────

    def generate_invoice(self, invoice_data, client_data,
                         vehicle_data, company_settings):
        """Wrapper – vente."""
        return self.generate_sale_invoice(
            invoice_data, client_data, vehicle_data, company_settings
        )

    def generate_contract(self, rental_data, client_data,
                          vehicle_data, company_settings):
        """Wrapper – location (contrat = facture de location)."""
        invoice_data = {
            "id":     rental_data.get("id"),
            "date":   rental_data.get("start_date"),
            "amount": rental_data.get("total_price", 0),
        }
        return self.generate_rental_invoice(
            invoice_data, client_data, vehicle_data,
            rental_data, company_settings
        )

    def generate_estimate(self, estimate_data, client_data,
                          vehicle_data, company_settings):
        """Wrapper – devis."""
        return self.generate_sale_invoice(
            estimate_data, client_data, vehicle_data, company_settings
        )


# ── Keep old class name available ──────────────────────────────
PDFGenerator = EsombaInvoicePDF
