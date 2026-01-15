import matplotlib.pyplot as plt
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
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

# Calcul mensualité exacte
mensualite = capital * (taux_annuel/12) / (1 - (1 + taux_annuel/12)**(-n_mois))
bien["Mensualite_credit"] = mensualite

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
        capital_restant -= mensualite - interet_mois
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

#def ligne(label, value):
#    print(f"│ {label:<45} {value:>12}")

#def separateur():
#    print("├" + "─"*60 + "┤")

#def titre(txt):
#    print("\n┌" + "─"*60 + "┐")
#    print(f"│ {txt.center(58)} │")
#    print("├" + "─"*60 + "┤")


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
##  TABLE 6 INTERET ANNUELS DU CREDIT
##

table_interets = Table(title="💳 Intérêts annuels du crédit", title_style="bold magenta")

table_interets.add_column("Année", justify="center")
table_interets.add_column("Intérêts", justify="right", style="magenta")

for an, interet in enumerate(interets_annuels, start=1):
    table_interets.add_row(str(an), euro(interet))

console.print(table_interets)


# =========================
# Graphique - Histogramme empilé (texte ajusté)
# =========================
categories = ["Revenu brut"]
valeurs_charges = charges_reelles
valeurs_interets = interets_annuelle
valeurs_amort_total = amortissement_total
valeurs_revenu_net = revenu_net_imposable

plt.figure(figsize=(8,5))
plt.bar(categories, valeurs_charges, color='salmon', label="Charges réelles")
plt.bar(categories, valeurs_interets, bottom=valeurs_charges, color='skyblue', label="Intérêts crédit 1ère année")
plt.bar(categories, valeurs_amort_total, bottom=valeurs_charges+valeurs_interets, color='orange', label="Amortissement total")
plt.bar(categories, valeurs_revenu_net, bottom=charges_totales, color='lightgreen', label="Revenu net")

# Affichage des valeurs au centre de chaque bloc (descendues légèrement)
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

# Décalage vertical pour descendre légèrement le texte
decalage = [-0.5, -0.2, -0.05, -0.05]  # proportion du bloc

for y, label, d in zip(y_positions, labels, decalage):
    plt.text(0, y*(1+d), label, ha='center', color='black', fontweight='bold')

plt.title(f"Récapitulatif LMNP réel - {bien['Nom']}")
plt.ylabel("Montant annuel (€)")
plt.legend()
plt.ylim(0, revenu_annuel_brut*1.5)
plt.show()
