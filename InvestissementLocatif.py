import matplotlib.pyplot as plt
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors

# =========================
# Informations du bien
# =========================
bien = {
    "Nom": "Appartement Créteil",
    "Prix achat": 150000,
    "Frais acquisition": 10000,
    "Loyer_mensuel": 1300,
    "Loyer_Garage": 130,
    "Charges_mensuelles": 160,          # charges courantes
    "Assurance_mensuelle": 50,
    "Electricité": 80,
    "Eau": 45,
    "Gaz": 70,
    "Entretien Annuel": 150,
    "Travaux_annuels": 200,
    "Taxe_fonciere_annuelle": 1200,
    "Frais_gestion_annuels": 0,
    "Valeur_mobilier": 5000             # mobilier à amortir
}

# =========================
# Paramètres fiscaux et amortissements
# =========================
taux_impot = 30  # %
duree_amort_bien = 25   # ans
duree_amort_mobilier = 7  # ans
Annee = 1
# =========================
# Paramètres crédit
# =========================
capital = bien["Prix achat"]
taux_annuel = 0.029       # 2.9%
duree_annees = 25
n_mois = duree_annees*12

# =========================
# Fonction
# =========================

def jauge_cashflow(val):
    blocks = int(max(min((val + 300) / 800 * 10, 10), 0))
    bar = "█" * blocks + "░" * (10 - blocks)
    return bar

def indicateur_cashflow(cashflow_mensuel):
    if cashflow_mensuel >= 500:
        return Text("🟢 Cashflow exceptionnel", style="bold green4")
    elif cashflow_mensuel >= 300:
        return Text("🟢 Cashflow très confortable", style="bold green3")
    elif cashflow_mensuel >= 150:
        return Text("🟢 Cashflow confortable", style="bold green")
    elif cashflow_mensuel >= 50:
        return Text("🟢 Léger excédent de trésorerie", style="bold green1")
    elif cashflow_mensuel >= 0:
        return Text("🟡 Équilibre de trésorerie", style="bold yellow")
    elif cashflow_mensuel >= -50:
        return Text("🟠 Très léger effort d’épargne", style="bold yellow3")
    elif cashflow_mensuel >= -150:
        return Text("🟠 Effort d’épargne modéré", style="bold orange3")
    elif cashflow_mensuel >= -300:
        return Text("🔴 Effort d’épargne significatif", style="bold orange4")
    else:
        return Text("🔴 Effort d’épargne lourd", style="bold red")

def indicateur_dscr(dscr):
    if dscr >= 1.50:
        return Text("DSCR excellent", style="bold green4")
    elif dscr >= 1.30:
        return Text("DSCR très bon", style="bold green3")
    elif dscr >= 1.20:
        return Text("DSCR bon", style="bold green")
    elif dscr >= 1.10:
        return Text("DSCR correct", style="bold yellow")
    elif dscr >= 1.00:
        return Text("DSCR limite", style="bold orange3")
    else:
        return Text("DSCR insuffisant", style="bold red")
    
# Calcul mensualité exacte
mensualite_credit = capital * (taux_annuel/12) / (1 - (1 + taux_annuel/12)**(-n_mois))
bien["Mensualite_credit"] = mensualite_credit

# =========================
# Calcul intérêts annuels année par année
# =========================
capital_restant = capital
interets_annuels = []
for annee in range(duree_annees):
    interet_annee = 0
    for mois in range(12):
        interet_mois = capital_restant * (taux_annuel/12)
        interet_annee += interet_mois
        capital_restant -= mensualite_credit - interet_mois
    interets_annuels.append(interet_annee)

# On prend uniquement la première année pour l’histogramme
interets_annuelle = interets_annuels[Annee - 1]

# =========================
# Amortissements LMNP
# =========================
amortissement_bien = bien["Prix achat"] / duree_amort_bien
amortissement_mobilier = bien["Valeur_mobilier"] / duree_amort_mobilier
amortissement_total = amortissement_bien + amortissement_mobilier

# =========================
# Charges réelles annuelles (hors amortissement et intérêts)
# =========================
charges_reelles = (
    bien["Charges_mensuelles"]*12 +
    bien["Assurance_mensuelle"]*12 +
    bien["Travaux_annuels"] +
    bien["Taxe_fonciere_annuelle"] +
    bien["Frais_gestion_annuels"] +
    bien["Electricité"]*12 +
    bien["Gaz"]*12 +
    bien["Eau"]*12 +
    bien["Entretien Annuel"]
)

# =========================
# Ajustement de l'amortissement si > revenu brut
# =========================
revenu_annuel_brut = bien["Loyer_mensuel"]*12 + bien["Loyer_Garage"]*12
if charges_reelles + amortissement_total + interets_annuelle > revenu_annuel_brut:
    amortissement_total = max(0, revenu_annuel_brut - charges_reelles - interets_annuelle)

# Total charges pour calcul revenu net
charges_totales = charges_reelles + interets_annuelle
charges_totales_amortissement = charges_reelles + amortissement_total + interets_annuelle
revenu_net_imposable = max(revenu_annuel_brut - charges_totales_amortissement, 0)
revenu_apres_impot = max(revenu_net_imposable * (1 - taux_impot/100), 0)
revenu_annuel_ap_charges_reelle = revenu_annuel_brut - charges_reelles

# Rentabilités
prix_total = bien["Prix achat"] + bien["Frais acquisition"]
rentabilite_brute = (revenu_annuel_brut / prix_total) * 100
rentabilite_nette = ((revenu_annuel_brut - charges_reelles) / prix_total) * 100
loyer_mensuel_apres_charges = revenu_annuel_ap_charges_reelle/12
loyer_mensuel_brut = bien["Loyer_mensuel"] + bien["Loyer_Garage"]


def euro(val):
    return f"{val:,.2f} €".replace(",", " ")


console = Console()

def pourcent(val):
    return f"{val:.2f} %"

##
##  TABLE 1 INFORMATION DU BIEN
##

table_bien = Table(title="🏠 Informations du bien", title_style="bold cyan")

table_bien.add_column("Indicateur", style="white")
table_bien.add_column("Valeur", justify="right", style="bold")

table_bien.add_row("Nom du bien", bien["Nom"])
table_bien.add_row("Prix total (achat + frais)", euro(prix_total))

console.print(table_bien)


##
##  TABLE 2 REVENU LOCATIFS
##

table_revenus = Table(title="💰 Revenus locatifs", title_style="bold green")

table_revenus.add_column("Type de revenu", style="white")
table_revenus.add_column("Montant", justify="right", style="green")

table_revenus.add_row("Revenu annuel brut", euro(revenu_annuel_brut))
table_revenus.add_row("Revenu annuel après charges réelles", euro(revenu_annuel_ap_charges_reelle))
table_revenus.add_row("Loyer mensuel brut", euro(loyer_mensuel_brut))
table_revenus.add_row("Loyer mensuel net après charges", euro(loyer_mensuel_apres_charges))

console.print(table_revenus)

##
##  TABLE 3 CHARGES & AMORTISSEMENTS
##

table_charges = Table(title="📉 Charges & amortissements", title_style="bold red")

table_charges.add_column("Charge", style="white")
table_charges.add_column("Montant annuel", justify="right", style="red")

table_charges.add_row("Charges réelles annuelles", euro(charges_reelles))
table_charges.add_row("Intérêts crédit (1ère année)", euro(interets_annuelle))
table_charges.add_row("Charges réelles + intérêt crédit", euro(charges_totales))
table_charges.add_row("Amortissement total ajusté", euro(amortissement_total))
table_charges.add_row("Charges totales", euro(charges_totales_amortissement))

console.print(table_charges)

##
##  TABLE 4 RESULTAT FISCAL
##

table_fiscal = Table(
    title="🧾 Résultat fiscal",
    title_style="bold cyan"
)

table_fiscal.add_column("Indicateur", style="white")
table_fiscal.add_column("Valeur", justify="right", style="bold cyan")

table_fiscal.add_row("Revenu net imposable", euro(revenu_net_imposable))
table_fiscal.add_row(f"Revenu après impôt ({taux_impot}%)", euro(revenu_apres_impot))

console.print(table_fiscal)

##
##  TABLE 6 CASHFLOW
##

cashflow_mensuel = loyer_mensuel_apres_charges - mensualite_credit
cashflow_annuel = cashflow_mensuel * 12

# Couleur dynamique selon le cashflow
style_cf = "bold green" if cashflow_mensuel >= 0 else "bold red"

table_cashflow = Table(
    title="💸 Cashflow",
    title_style="bold magenta"
)

table_cashflow.add_column("Période", style="white")
table_cashflow.add_column("Montant", justify="right", style=style_cf)

table_cashflow.add_row(
    "Cashflow mensuel",
    f"{cashflow_mensuel:,.0f} € / mois".replace(",", " ")
)

table_cashflow.add_row(
    "Cashflow annuel",
    f"{cashflow_annuel:,.0f} € / an".replace(",", " ")
)

console.print(table_cashflow)


# Affichage
msg = indicateur_cashflow(cashflow_mensuel)
console.print(Panel(msg, title="📌 Analyse du cashflow", expand=False))

msg = Text(
    f"Jauge : {jauge_cashflow(cashflow_mensuel)}",
    style=indicateur_cashflow(cashflow_mensuel).style
)

console.print(Panel(msg, title="📊 Indicateur visuel", expand=False))

##
##  TABLE DSCR
##

# DSCR = Revenu net d'exploitation / Annuité de crédit annuelle
# Revenu net d'exploitation = loyers nets annuels - charges annuelles réelles
annuite_credit = mensualite_credit * 12

revenu_net_exploitation = revenu_annuel_ap_charges_reelle  # loyers - charges
dscr = revenu_net_exploitation / annuite_credit

table_dscr = Table(
    title="📊 DSCR",
    title_style="bold magenta"
)

table_dscr.add_column("Indicateur", style="white")
table_dscr.add_column("Valeur", justify="right", style="bold magenta")

table_dscr.add_row("DSCR", f"{dscr:.2f}")
table_dscr.add_row("Interprétation", indicateur_dscr(dscr))

console.print(table_dscr)

##
##  TABLE 5 RENTABILITE DE L'INVESTISSEMENT
##

table_rentabilite = Table(
    title="📊 Rentabilité de l’investissement",
    title_style="bold yellow"
)

table_rentabilite.add_column("Type de rentabilité", style="white")
table_rentabilite.add_column("Valeur", justify="right", style="bold yellow")

table_rentabilite.add_row("Rentabilité brute", pourcent(rentabilite_brute))
table_rentabilite.add_row("Rentabilité nette", pourcent(rentabilite_nette))

console.print(table_rentabilite)

##
##  INDICATEUR DE RENTABILITE
##

if rentabilite_nette >= 6:
    decision = Text("🟢 EXCELLENT INVESTISSEMENT", style="bold green")
elif rentabilite_nette >= 4:
    decision = Text("🟠 INVESTISSEMENT CORRECT", style="bold yellow")
else:
    decision = Text("🔴 INVESTISSEMENT PEU RENTABLE", style="bold red")

console.print(Panel(decision, title="📌 Analyse rapide", expand=False))

##
##  INTERET ANNUELS DU CREDIT
##

table_interets = Table(title="💳 Intérêts annuels du crédit", title_style="bold magenta")

table_interets.add_column("Année", justify="center")
table_interets.add_column("Intérêts", justify="right", style="magenta")

for an, interet in enumerate(interets_annuels, start=1):
    table_interets.add_row(str(an), euro(interet))

console.print(table_interets)


import io
import os
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.platypus import Table, TableStyle, SimpleDocTemplate, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet

# =========================
# Création PDF
# =========================

file_path = "rapport_lmnp_pro.pdf"

if os.path.exists("rapport_lmnp_pro.pdf"):
    os.remove("rapport_lmnp_pro.pdf")


doc = SimpleDocTemplate(file_path, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=30)

elements = []

styles = getSampleStyleSheet()

style_title = styles["Heading1"]
style_section = styles["Heading2"]
style_normal = styles["Normal"]

# TITRE
elements.append(Paragraph(f"Récapitulatif LMNP - {bien['Nom']}", style_title))
elements.append(Spacer(1, 20))

# -------------------------
# Table 1 : Informations du bien
# -------------------------
elements.append(Paragraph("🏠 Informations du bien", style_section))
data = [
    ["Indicateur", "Valeur"],
    ["Nom du bien", bien["Nom"]],
    ["Prix total (achat + frais)", euro(prix_total)]
]

t = Table(data, colWidths=[200, 200])
t.setStyle(TableStyle([
    ('BACKGROUND',(0,0),(1,0), colors.teal),
    ('TEXTCOLOR',(0,0),(1,0), colors.white),
    ('ALIGN',(1,1),(-1,-1),'RIGHT'),
    ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),
    ('BOTTOMPADDING',(0,0),(-1,0),6),
    ('GRID',(0,0),(-1,-1),0.5,colors.grey)
]))

elements.append(t)
elements.append(Spacer(1, 15))

# -------------------------
# Table 2 : Revenus locatifs
# -------------------------
elements.append(Paragraph("💰 Revenus locatifs", style_section))
data = [
    ["Type de revenu", "Montant"],
    ["Revenu annuel brut", euro(revenu_annuel_brut)],
    ["Revenu annuel après charges réelles", euro(revenu_annuel_brut - charges_reelles)],
    ["Loyer mensuel brut", euro(loyer_mensuel_apres_charges + charges_reelles/12)],
    ["Loyer mensuel net après charges", euro(loyer_mensuel_apres_charges)]
]
t = Table(data, colWidths=[250, 150])
t.setStyle(TableStyle([
    ('BACKGROUND',(0,0),(1,0), colors.seagreen),
    ('TEXTCOLOR',(0,0),(1,0), colors.white),
    ('ALIGN',(1,1),(-1,-1),'RIGHT'),
    ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),
    ('GRID',(0,0),(-1,-1),0.5,colors.grey)
]))
elements.append(t)
elements.append(Spacer(1,15))

# -------------------------
# Table 3 : Charges & Amortissements
# -------------------------
elements.append(Paragraph("📉 Charges & amortissements", style_section))
data = [
    ["Charge", "Montant annuel"],
    ["Charges réelles annuelles", euro(charges_reelles)],
    ["Intérêts crédit (1ère année)", euro(interets_annuelle)],
    ["Amortissement total ajusté", euro(amortissement_total)],
    ["Charges totales", euro(charges_totales_amortissement)]
]
t = Table(data, colWidths=[250,150])
t.setStyle(TableStyle([
    ('BACKGROUND',(0,0),(1,0), colors.firebrick),
    ('TEXTCOLOR',(0,0),(1,0), colors.white),
    ('ALIGN',(1,1),(-1,-1),'RIGHT'),
    ('GRID',(0,0),(-1,-1),0.5,colors.grey)
]))
elements.append(t)
elements.append(Spacer(1,15))

# -------------------------
# Table 4 : Résultat fiscal
# -------------------------
elements.append(Paragraph("🧾 Résultat fiscal", style_section))
data = [
    ["Indicateur", "Valeur"],
    ["Revenu net imposable", euro(revenu_net_imposable)],
    [f"Revenu après impôt ({taux_impot}%)", euro(revenu_apres_impot)]
]

t = Table(data, colWidths=[250,150])
t.setStyle(TableStyle([
    ('BACKGROUND',(0,0),(1,0), colors.teal),
    ('TEXTCOLOR',(0,0),(1,0), colors.white),
    ('ALIGN',(1,1),(-1,-1),'RIGHT'),
    ('GRID',(0,0),(-1,-1),0.5,colors.grey)
]))

elements.append(t)
elements.append(Spacer(1,15))

# -------------------------
# Table 5 : Cashflow
# -------------------------
elements.append(Paragraph("💸 Cashflow", style_section))

# Récupérer le texte brut de Rich Text
cf_text = indicateur_cashflow(cashflow_mensuel).plain

data = [
    ["Période", "Montant"],
    ["Mensuel", f"{cashflow_mensuel:,.0f} € ({cf_text})"],
    ["Annuel", f"{cashflow_annuel:,.0f} €"]
]

t = Table(data, colWidths=[200,200])
t.setStyle(TableStyle([
    ('BACKGROUND',(0,0),(1,0), colors.purple),
    ('TEXTCOLOR',(0,0),(1,0), colors.white),
    ('ALIGN',(1,1),(-1,-1),'RIGHT'),
    ('GRID',(0,0),(-1,-1),0.5,colors.grey)
]))

elements.append(t)
elements.append(Spacer(1,15))

# -------------------------
# Table 6 : DSCR
# -------------------------
elements.append(Paragraph("📊 DSCR", style_section))

dscr_text = indicateur_dscr(dscr).plain

data = [
    ["Indicateur", "Valeur"],
    ["DSCR", f"{dscr:.2f} ({dscr_text})"]
]

t = Table(data, colWidths=[200,200])
t.setStyle(TableStyle([
    ('BACKGROUND',(0,0),(1,0), colors.purple),
    ('TEXTCOLOR',(0,0),(1,0), colors.white),
    ('ALIGN',(1,1),(-1,-1),'RIGHT'),
    ('GRID',(0,0),(-1,-1),0.5,colors.grey)
]))
elements.append(t)
elements.append(Spacer(1,15))

# -------------------------
# Table 7 : Rentabilité
# -------------------------
elements.append(Paragraph("📊 Rentabilité de l’investissement", style_section))

data = [
    ["Type de rentabilité", "Valeur"],
    ["Rentabilité brute", pourcent(rentabilite_brute)],
    ["Rentabilité nette", pourcent(rentabilite_nette)]
]

t = Table(data, colWidths=[200,200])
t.setStyle(TableStyle([
    ('BACKGROUND',(0,0),(1,0), colors.gold),
    ('TEXTCOLOR',(0,0),(1,0), colors.black),
    ('ALIGN',(1,1),(-1,-1),'RIGHT'),
    ('GRID',(0,0),(-1,-1),0.5,colors.grey)
]))

elements.append(t)
elements.append(Spacer(1,15))

# -------------------------
# Table 8 : Intérêts annuels
# -------------------------
elements.append(Paragraph("💳 Intérêts annuels du crédit", style_section))

data = [["Année", "Intérêts"]]

for i, val in enumerate(interets_annuels, start=1):
    data.append([str(i), euro(val)])

t = Table(data, colWidths=[100,150])
t.setStyle(TableStyle([
    ('BACKGROUND',(0,0),(1,0), colors.teal),
    ('TEXTCOLOR',(0,0),(1,0), colors.white),
    ('ALIGN',(1,1),(-1,-1),'RIGHT'),
    ('GRID',(0,0),(-1,-1),0.5,colors.grey)
]))

elements.append(t)

# =========================
# Graphiques à insérer dans le PDF
# =========================

elements.append(Paragraph("📊 Graphiques", style_section))
elements.append(Spacer(1, 10))

# --- Graphique 1 : Histogramme empilé LMNP ---
fig1 = plt.figure(figsize=(8,5))
categories = ["Revenu brut"]
valeurs_charges = charges_reelles
valeurs_interets = interets_annuelle
valeurs_amort_total = amortissement_total
valeurs_revenu_net = revenu_net_imposable

plt.bar(categories, valeurs_charges, color='salmon', label="Charges réelles")
plt.bar(categories, valeurs_interets, bottom=valeurs_charges, color='skyblue', label="Intérêts crédit 1ère année")
plt.bar(categories, valeurs_amort_total, bottom=valeurs_charges+valeurs_interets, color='orange', label="Amortissement total")
plt.bar(categories, valeurs_revenu_net, bottom=charges_totales, color='lightgreen', label="Revenu net")

# Labels à l'intérieur des blocs
y_positions = [
    valeurs_charges/2,
    valeurs_charges + valeurs_interets/2,
    valeurs_charges + valeurs_interets + valeurs_amort_total/2,
    charges_totales_amortissement + valeurs_revenu_net/2
]
labels = [
    f"Charges réelles\n{valeurs_charges:.0f} €",
    f"Intérêts crédit\n{valeurs_interets:.0f} €",
    f"Amortissement total\n{valeurs_amort_total:.0f} €",
    f"Revenu net avant Impôt\n{valeurs_revenu_net:.0f} €"
]
decalage = [-0.5, -0.2, -0.05, -0.05]

for y, label, d in zip(y_positions, labels, decalage):
    plt.text(0, y*(1+d), label, ha='center', color='black', fontweight='bold')

plt.title(f"Récapitulatif LMNP réel - {bien['Nom']}")
plt.ylabel("Montant annuel (€)")
plt.legend()
plt.ylim(0, revenu_annuel_brut*1.5)
plt.tight_layout()

# Sauvegarde dans buffer
buf1 = io.BytesIO()
fig1.savefig(buf1, format='PNG', bbox_inches='tight')
buf1.seek(0)
img1 = Image(buf1, width=450, height=300)
elements.append(img1)
elements.append(Spacer(1,15))
plt.close(fig1)

# --- Graphique 2 : Résultat fiscal ---
fig2 = plt.figure(figsize=(8,5))
revenu = revenu_annuel_brut
charges = charges_totales
resultat = revenu_net_imposable

plt.bar("Fiscal", revenu, color="lightgreen", label="Revenu brut")
plt.bar("Fiscal", -charges, color="salmon", label="Charges totales")
color_resultat = "green" if resultat >= 0 else "red"
plt.bar("Fiscal", resultat, bottom=0, color=color_resultat, label="Résultat fiscal")

plt.axhline(0, color="black", linewidth=1)

# Labels
if revenu > 0:
    plt.text(0, revenu/2, f"Revenu\n{revenu:.0f} €", ha="center", va="center", fontweight='bold')
if charges > 0:
    plt.text(0, -charges/2, f"Charges\n{charges:.0f} €", ha="center", va="center", fontweight='bold')
plt.text(0, resultat + (revenu*0.05 if resultat>=0 else -revenu*0.05),
         f"Résultat fiscal\n{resultat:.0f} €", ha='center', fontweight='bold')

plt.title(f"Résultat fiscal LMNP – {bien['Nom']}")
plt.ylabel("Montant annuel (€)")
plt.legend()
plt.tight_layout()

# Sauvegarde dans buffer
buf2 = io.BytesIO()
fig2.savefig(buf2, format='PNG', bbox_inches='tight')
buf2.seek(0)
img2 = Image(buf2, width=450, height=300)
elements.append(img2)
elements.append(Spacer(1,15))
plt.close(fig2)

# =========================
# Sauvegarde PDF
# =========================
doc.build(elements)
print(f"PDF créé : {file_path}")
