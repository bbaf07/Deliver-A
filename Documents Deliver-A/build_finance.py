# Génère 08_Budget.docx et 09_Business_plan.docx à partir de finance_data.json
# (résultats du modèle 08_Budget_et_business_plan.xlsx : scénarios 0,5 / 1 / 1,5).
import os, sys, json
from docx import Document
from docx.shared import Pt, RGBColor, Cm
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
SC = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "finance_data.json"), encoding="utf8"))
BLUE = RGBColor(0x15, 0x33, 0x7F)
def f(x): return f"{round(x):,}".replace(",", " ")
def M(x): return f"{x / 1e6:.1f}".replace(".", ",") + " M"
NEED = "Besoin de financement maximal (creux de trésorerie)"
CUM = "Trésorerie cumulée fin 2029"
B, P, O = SC["1"], SC["0.5"], SC["1.5"]

def new():
    d = Document(); st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
    for n in ("Heading 1", "Heading 2"): d.styles[n].font.color.rgb = BLUE
    for t in ("Deliver-A", "Titre", "Sous-titre", "Version 2.0"): d.add_paragraph(t)  # remplacé par cover.py
    return d
def build(d, items):
    for it in items:
        k = it[0]
        if k == "h1": d.add_heading(it[1], 1)
        elif k == "p": d.add_paragraph(it[1])
        elif k == "b":
            for x in it[1]: d.add_paragraph(x, style="List Bullet")
        elif k == "t":
            rows = it[1]; t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Light Grid Accent 1"
            for i, row in enumerate(rows):
                for j, c in enumerate(row):
                    cell = t.cell(i, j); cell.text = str(c)
                    if i == 0:
                        for r in cell.paragraphs[0].runs: r.bold = True
            t.autofit = False
            w = [max(6, min(60, max(len(str(r[j])) for r in rows))) ** 0.7 for j in range(len(rows[0]))]
            tot = sum(w)
            for j, col in enumerate(t.columns):
                col.width = Cm(16 * w[j] / tot)
                for c in col.cells: c.width = Cm(16 * w[j] / tot)
            d.add_paragraph()
HYP = ("p", "Attention : tous les chiffres de ce document sont des HYPOTHÈSES DE TRAVAIL du 22 décembre 2026, pas des données validées. Les salaires, les frais du prestataire de paiement et les volumes de commandes n'ont pas pu être confirmés par des sources publiques fiables. Ils sont à remplacer par vos chiffres dans le fichier Excel 08_Budget_et_business_plan.xlsx (onglet Hypotheses, cellules jaunes), qui recalcule tout.")

BUDGET = [("Chef de projet (12 mois)", 7200000), ("Développeur principal (11 mois)", 6600000), ("Développeur front (11 mois)", 5500000),
 ("Designer UX/UI à 50 % (4 mois)", 800000), ("Testeur à 50 % (5 mois)", 750000), ("Responsable opérations (6 mois)", 2100000),
 ("Charges patronales (15 %, hypothèse)", 3442500), ("Services en ligne (Supabase, surveillance, outils)", 1061400), ("Bureau et connexion", 1200000),
 ("Conseil juridique et fiscal (forfait)", 1500000), ("Création de la structure, formalités", 1000000),
 ("Matériel (2 ordinateurs, 3 téléphones de test)", 1500000), ("Formation et supports vendeurs et livreurs", 1500000), ("Marketing de lancement", 3000000)]
SUB = sum(v for _, v in BUDGET); IMP = SUB * 0.125; TOT = SUB + IMP
assert abs(TOT - B["Budget 2027 (jan.–déc.), imprévus inclus"]) < 1, (TOT, B)

# ===================== 08 BUDGET =====================
d = new()
build(d, [
 ("h1", "1. Résumé"),
 ("p", f"Budget 2027 de l'équipe proposée au plan du projet (petite équipe payée), de janvier à décembre, du cadrage à l'extension, avec un pilote en août et septembre : {f(TOT)} FCFA, imprévus de 12,5 % inclus (environ {M(TOT)} FCFA). Les salaires et charges en représentent 63 %."),
 HYP,
 ("h1", "2. Budget 2027 par poste"),
 ("t", [["Poste", "Montant 2027 (FCFA)"]] + [[a, f(b)] for a, b in BUDGET] + [["Total avant imprévus", f(SUB)], ["Imprévus (12,5 %)", f(IMP)], ["TOTAL BUDGET 2027", f(TOT)]]),
 ("h1", "3. Hypothèses principales"),
 ("t", [["Élément", "Hypothèse", "Statut"],
   ["Chef de projet", "600 000 FCFA par mois", "Hypothèse"],
   ["Développeur principal et développeur front", "600 000 et 500 000 FCFA par mois", "Hypothèse"],
   ["Designer et testeur", "400 000 et 300 000 FCFA à plein temps, employés à 50 %", "Hypothèse"],
   ["Responsable opérations", "350 000 FCFA par mois, dès juillet", "Hypothèse"],
   ["Charges patronales", "15 % du salaire brut", "À vérifier avec un comptable"],
   ["Services en ligne", "145 USD par mois (dont Supabase Pro à 25 USD par projet et par mois plus usage, deux projets), à 610 FCFA le dollar", "Tarif Supabase public, reste estimé"],
   ["Imprévus", "12,5 % (le plan proposait 10 à 15 %)", "Hypothèse"]]),
 ("h1", "4. Ce que ce budget ne contient pas"),
 ("b", ["Les coûts de 2028 et 2029 : ils figurent dans le business plan (équipe réduite aux quatre postes fixes plus agents d'assistance).",
        "Les frais du prestataire de paiement : ils sont déduits des ventes dans le business plan.",
        "Un salaire de direction, l'impôt sur les sociétés, la TVA : à voir avec un comptable.",
        "Les motos et équipements des livreurs : ils sont indépendants et utilisent leur propre véhicule (hypothèse du plan)."]),
 ("h1", "5. Besoin de financement"),
 ("p", f"Le budget 2027 rapporte peu : les commandes ne démarrent qu'en août. En tenant compte des revenus des premiers mois, le besoin maximal de trésorerie du scénario de base est de {f(B[NEED])} FCFA (environ {M(B[NEED])} FCFA), atteint en {B['Mois du creux de trésorerie']} (voir le business plan)."),
 ("h1", "6. À confirmer par le sponsor"),
 ("b", ["Salaires réels ou tarifs des prestataires (développeurs indépendants, agence).", "Montant et origine du financement (fonds propres, prêt, investisseur).", "Charges sociales et fiscalité applicables.", "Prestataire de paiement et frais exacts."]),
])
d.save(os.path.join(OUT, "08_Budget.docx")); print("ok 08")

# ===================== 09 BUSINESS PLAN =====================
d = new()
def trio(fn): return [fn(P), fn(B), fn(O)]
build(d, [
 ("h1", "1. Résumé"),
 ("p", f"Deliver-A est une plateforme de livraison à Douala qui relie vendeurs, acheteurs et livreurs, avec un délai maximum annoncé et un paiement en ligne ou en espèces à la livraison. La plateforme gagne une commission sur les produits vendus ; les frais de livraison reviennent au livreur. Dans le scénario de base, le résultat mensuel devient positif en {B['premier_mois_rentable']}, mais la trésorerie cumulée reste négative à fin 2029 : il faut financer environ {M(B[NEED])} FCFA avant d'atteindre l'équilibre."),
 HYP,
 ("h1", "2. Problème et solution"),
 ("p", "À Douala, acheter un produit courant coûte du temps : circulation, files d'attente, imprévus. Deliver-A permet de commander à un vendeur (détaillant, supermarché, hypermarché), de payer en ligne ou à la livraison, et de suivre le livreur. Voir le document de vision pour le détail."),
 ("h1", "3. Concurrence et positionnement"),
 ("p", "Spreeloop propose déjà à Douala des applications acheteur, commerçant et livreur avec mobile money et suivi, d'après notre étude des pages publiques. Les livraisons informelles par WhatsApp et les grandes places de marché (Jumia) existent aussi. Deliver-A se différencie par les supermarchés et détaillants (import de catalogue en masse), un délai maximum garanti par zone avec alerte de retard, et un tableau de bord propriétaire complet. Ce positionnement est une proposition, pas une validation de marché. Aucune taille de marché n'est chiffrée ici : elle reste à mesurer."),
 ("h1", "4. Modèle de revenus"),
 ("t", [["Élément", "Valeur (hypothèse)"],
   ["Panier moyen de produits", "10 000 FCFA"],
   ["Commission de la plateforme", "10 % des produits, soit 1 000 FCFA par commande"],
   ["Frais de livraison facturés à l'acheteur", "1 000 FCFA par commande, reversés au livreur : pas un revenu"],
   ["Paiements en ligne", "60 % des commandes, frais du prestataire estimés à 2,5 %"],
   ["Paiements en espèces", "40 % des commandes, perte estimée à 0,2 % du montant"],
   ["Marge par commande avant coûts fixes", "environ 776 FCFA après frais de paiement, coûts variables et pertes"]]),
 ("p", "Les livreurs sont indépendants et gardent les frais de livraison ; la plateforme ne porte pas leur salaire. D'autres revenus (publicité des vendeurs, abonnement, frais de service acheteur) sont possibles mais ne sont pas inclus."),
 ("h1", "5. Prévisions sur trois ans (scénario de base)"),
 ("p", "Volume supposé : 8 commandes par jour en août 2027, 45 en décembre 2027, 150 en décembre 2028 et 300 en décembre 2029. Ces volumes sont une hypothèse ; ils seront remplacés par les mesures du pilote."),
 ("t", [["FCFA", "2027", "2028", "2029"],
   ["Revenu (commission)"] + [f(x) for x in B["rev"]],
   ["Marge sur commandes"] + [f(x) for x in B["marge"]],
   ["Coûts fixes (équipe, services, marketing, imprévus)"] + [f(-x) for x in B["fixes"]],
   ["Résultat de l'année"] + [f(x) for x in B["res"]]]),
 ("p", f"Trésorerie cumulée à fin 2029 : {f(B[CUM])} FCFA. Volume d'affaires des vendeurs en 2029 : {f(B[chr(86)+'olume d' + chr(39) + 'affaires 2029 (ventes des vendeurs)'])} FCFA."),
 ("h1", "6. Trois scénarios"),
 ("t", [["", "Prudent (volumes × 0,5)", "Base", "Optimiste (volumes × 1,5)"],
   ["Commandes par jour en décembre 2029"] + trio(lambda s: f(s["cmd_dec2029"])),
   ["Revenu (commission) 2029"] + trio(lambda s: f(s["rev"][2])),
   ["Résultat 2029"] + trio(lambda s: f(s["res"][2])),
   ["Premier mois durablement rentable"] + trio(lambda s: s["premier_mois_rentable"]),
   ["Besoin de financement maximal"] + trio(lambda s: f(s[NEED])),
   ["Trésorerie cumulée fin 2029"] + trio(lambda s: f(s[CUM]))]),
 ("p", f"Lecture : le projet dépend du volume de commandes. Avec la moitié des volumes de base, il n'est durablement rentable qu'en {P['premier_mois_rentable']} et il faut financer environ {M(P[NEED])} FCFA ; avec une fois et demie les volumes, la trésorerie redevient positive en 2029."),
 ("h1", "7. Seuil de rentabilité"),
 ("p", "Avec une équipe fixe de quatre personnes, des services en ligne et du marketing continu, il faut environ 140 commandes par jour pour couvrir les coûts mensuels, agents d'assistance compris (calcul simplifié ; le fichier Excel donne le détail mois par mois). Le scénario de base atteint ce seuil fin 2028."),
 ("h1", "8. Besoin de financement"),
 ("p", f"Scénario de base : environ {M(B[NEED])} FCFA au plus bas ({B['Mois du creux de trésorerie']}). Tant que les volumes réels ne sont pas connus, il est prudent de prévoir de quoi tenir le scénario prudent, soit environ {M(P[NEED])} FCFA. Source de financement : à confirmer par le sponsor."),
 ("h1", "9. Risques financiers"),
 ("t", [["Risque", "Effet", "Réponse"],
   ["Volume de commandes inférieur aux hypothèses", "Rentabilité retardée, besoin de financement plus élevé", "Pilote limité à 2 ou 3 quartiers ; décision de généralisation après mesure."],
   ["Frais de paiement plus élevés que 2,5 %", "Marge par commande réduite", "Négocier avec deux prestataires ; ajuster la commission."],
   ["Vol ou retard de reversement des espèces", "Pertes, perte de confiance des vendeurs", "Plafond d'espèces, solde visible, échéance, suspension."],
   ["Concurrence (Spreeloop)", "Pression sur la commission", "Se concentrer sur supermarchés et détaillants, délai garanti."],
   ["Coûts de personnel sous-estimés", "Budget dépassé", "Confirmer les salaires ; imprévus de 12,5 %."],
   ["Cadre légal et fiscal", "Coûts ou restrictions imprévus", "Avis juridique avant le pilote."]]),
 ("h1", "10. Prochaines étapes"),
 ("b", ["Valider ou remplacer les hypothèses (salaires, panier moyen, commission, frais de paiement) dans le fichier Excel.", "Mesurer les volumes réels pendant le pilote d'août à septembre 2027 et refaire les prévisions.",
        "Obtenir deux devis de prestataires de paiement.", "Décider du mode de financement.", "Faire relire les chiffres par un comptable."]),
])
d.save(os.path.join(OUT, "09_Business_plan.docx")); print("ok 09")
