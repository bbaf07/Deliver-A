import os
from docx import Document
from docx.shared import Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH

import sys
OUT = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(OUT, exist_ok=True)
GREEN = RGBColor(0x15, 0x33, 0x7F)  # bleu royal de la charte v2

def new(title, subtitle):
    d = Document()
    st = d.styles["Normal"]; st.font.name = "Calibri"; st.font.size = Pt(11)
    for n in ("Heading 1", "Heading 2"):
        d.styles[n].font.color.rgb = GREEN
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Deliver-A"); r.bold = True; r.font.size = Pt(14); r.font.color.rgb = GREEN
    p = d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(title); r.bold = True; r.font.size = Pt(24)
    p = d.add_paragraph(subtitle); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = d.add_paragraph("Version 2.0 — 22 décembre 2026 — Document de travail à valider"); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    return d

def build(d, items):
    for it in items:
        k = it[0]
        if k == "h1": d.add_heading(it[1], 1)
        elif k == "h2": d.add_heading(it[1], 2)
        elif k == "p": d.add_paragraph(it[1])
        elif k == "b":
            for x in it[1]: d.add_paragraph(x, style="List Bullet")
        elif k == "n":
            for x in it[1]: d.add_paragraph(x, style="List Number")
        elif k == "t":
            rows = it[1]; t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Light Grid Accent 1"
            for i, row in enumerate(rows):
                for j, c in enumerate(row):
                    cell = t.cell(i, j); cell.text = str(c)
                    if i == 0:
                        for r in cell.paragraphs[0].runs: r.bold = True
            # largeurs de colonnes proportionnelles au contenu (total 16 cm)
            t.autofit = False
            w = [max(6, min(60, max(len(str(r[j])) for r in rows))) ** 0.7 for j in range(len(rows[0]))]
            tot = sum(w)
            for j, col in enumerate(t.columns):
                col.width = Cm(16 * w[j] / tot)
                for c in col.cells: c.width = Cm(16 * w[j] / tot)
            d.add_paragraph()

def save(d, name):
    d.save(os.path.join(OUT, name)); print("ok", name)

V2 = ("p", "Version 2.0 : ce document intègre les décisions du 22 décembre 2026 — approche Supabase et site installable, connexion par e-mail et mot de passe, espèces encaissées par les livreurs, identité visuelle bleue, 17 maquettes (dossier maquettes/ et page des maquettes).")
ASSUME = ("p", "Les points marqués « À CONFIRMER » sont des hypothèses de travail. Aucun chiffre financier n'est inventé : les montants sont laissés à renseigner par le porteur du projet.")

# ============ 1. DOCUMENT VISION ============
d = new("Document de vision", "Pourquoi Deliver-A existe et où il va")
build(d, [
 ("h1", "1. Énoncé du problème"),
 ("p", "À Douala, acheter un produit courant coûte du temps et de l'énergie. Le plan de projet initial identifie quatre difficultés :"),
 ("b", ["Impossibilité de circuler : embouteillages et état des routes rendent les déplacements longs et incertains.",
        "Longues files d'attente dans les commerces, supermarchés et hypermarchés.",
        "Manque de temps pour les acheteurs actifs.",
        "Imprévus : retards, ruptures, produits indisponibles découverts sur place."]),
 ("h1", "2. Vision"),
 ("p", "Faire de Deliver-A la façon la plus simple et la plus fiable d'acheter auprès des commerçants de Douala et de se faire livrer dans un délai maximum annoncé, avec paiement en ligne et suivi du livreur."),
 ("h1", "3. Proposition de valeur"),
 ("t", [["Pour", "Ce que Deliver-A apporte"],
   ["Acheteur", "Commander sans se déplacer ni faire la queue, payer en ligne ou en espèces à la livraison ; suivre la position du livreur ; délai maximum annoncé."],
   ["Vendeur (particulier, détaillant, supermarché)", "Nouveaux clients, vitrine en ligne, gestion de ses produits et prix, suivi de ses encaissements, sans gérer la livraison."],
   ["Livreur", "Courses régulières, revenus identifiables, itinéraires clairs, suivi de ses gains ; encaisse les espèces des commandes payées à la livraison et les reverse (caisse visible)."],
   ["Propriétaire", "Vue statistique des livraisons, encaissement centralisé des paiements, contrôle des espèces détenues par les livreurs, pilotage de la qualité de service."]]),
 ("h1", "4. Utilisateurs cibles"),
 ("b", ["Acheteurs : habitants de Douala équipés d'un smartphone, payant par mobile money (Orange Money, MTN MoMo), par carte ou en espèces à la livraison.",
        "Vendeurs : personnes physiques et morales, détaillants, supermarchés et hypermarchés (parties prenantes du plan de projet).",
        "Livreurs : indépendants disposant d'une moto ou d'un véhicule et d'un smartphone.",
        "Propriétaire / gestionnaire de la plateforme, qui gère aussi la solution de paiement."]),
 ("h1", "5. Fonctionnalités clés (vue d'ensemble)"),
 ("b", ["Catalogue produits et prix par vendeur, recherche.",
        "Commande et paiement en ligne (mobile money, carte) ou en espèces à la livraison, sous plafond.",
        "Connexion par e-mail et mot de passe (connexion par SMS plus tard).",
        "Validation de la commande et mise à disposition par le vendeur.",
        "Attribution à un livreur, suivi de position en direct par l'acheteur.",
        "Garantie de délai maximum et alerte de retard.",
        "Tableau de bord du propriétaire : statistiques, encaissements, performances.",
        "Caisse du livreur et contrôle des espèces par le propriétaire.",
        "Notifications dans l'application ; SMS et WhatsApp à confirmer selon le prestataire."]),
 ("h1", "6. Différenciation"),
 ("b", ["Conçu pour Douala : zones, quartiers, repères d'adresse locaux, mobile money en premier.",
        "Engagement de délai maximum visible, avec suivi des retards.",
        "Plusieurs types de vendeurs sur la même plateforme (du détaillant à l'hypermarché), avec import de catalogue en masse.",
        "Espèces à la livraison encadrées : plafond par livreur, solde visible, versement du vendeur après reversement.",
        "Tableau de bord propriétaire complet : encaissements, espèces, qualité de service."]),
 ("h1", "6 bis. Positionnement face à l'existant"),
 ("p", "Spreeloop propose déjà à Douala trois applications (acheteur, commerçant, livreur) avec mobile money et suivi. Deliver-A ne cherche pas à gagner sur les fonctions de base mais sur les supermarchés et détaillants, le délai maximum garanti par zone et le pilotage du propriétaire. Ce positionnement est une proposition, non validée. L'étude complète figure dans la page des maquettes (section Étude de l'existant)."),
 ("h1", "6 ter. Identité visuelle"),
 ("p", "Logo : carré bleu nuit avec un D vert vif et une flèche. Le bleu est dominant dans l'application (fond bleu royal #15337F, barres bleu nuit #0E2260) ; le vert vif #00E672 est réservé à l'action principale, au temps restant et à l'onglet actif. Police : Bricolage Grotesque. Détails dans maquettes/DESIGN.md."),
 ("h1", "7. Indicateurs de succès (cibles à confirmer)"),
 ("t", [["Indicateur", "Définition", "Cible"],
   ["Livraisons dans les délais", "% de commandes livrées avant le délai maximum", "À CONFIRMER (proposition : ≥ 90 %)"],
   ["Délai moyen de livraison", "Minutes entre paiement et remise", "À CONFIRMER"],
   ["Taux d'annulation", "% de commandes refusées ou annulées", "À CONFIRMER (proposition : ≤ 8 %)"],
   ["Vendeurs actifs", "Vendeurs avec ≥ 1 commande par semaine", "À CONFIRMER"],
   ["Rétention acheteurs", "% d'acheteurs recommandant sous 30 jours", "À CONFIRMER"]]),
 ("h1", "8. Hors périmètre de la vision (pour l'instant)"),
 ("b", ["Livraison hors de Douala.", "Livraison de produits réglementés ou périssables sensibles (à étudier plus tard).", "Marketplace internationale."]),
 ("h1", "9. Risques stratégiques"),
 ("b", ["Difficulté à recruter simultanément vendeurs, livreurs et acheteurs (problème de l'œuf et de la poule).",
        "Circulation imprévisible pouvant rendre le délai garanti intenable : le délai doit dépendre de la zone.",
        "Confiance dans le paiement en ligne.",
        "Vol ou retard de reversement des espèces par les livreurs : atténué par un plafond, un solde visible et une échéance (valeurs à fixer).",
        "Cadre légal et fiscal des plateformes de livraison au Cameroun, à vérifier avec un conseil juridique."]),
 V2, ASSUME])
save(d, "01_Document_de_vision.docx")

# ============ 2. CHARTE DU PROJET ============
d = new("Charte du projet", "Autorisation, périmètre, gouvernance et engagements")
build(d, [
 ("h1", "1. Identification"),
 ("t", [["Élément", "Valeur"],
   ["Nom du projet", "Deliver-A"],
   ["Objectif général", "Mettre en service une plateforme de livraison à Douala reliant vendeurs, acheteurs et livreurs, avec paiement en ligne et suivi de position."],
   ["Sponsor / propriétaire", "À CONFIRMER (nom et fonction)"],
   ["Chef de projet", "À CONFIRMER"],
   ["Date de démarrage de la phase de conception", "Janvier 2027 (le lancement du 15 décembre prévu au plan initial est dépassé)"],
   ["Date de lancement pilote visée", "Voir le plan du projet (hypothèse : T3 2027)"],
   ["Budget", "À renseigner par le sponsor"]]),
 ("h1", "2. Justification"),
 ("p", "Les habitants de Douala perdent du temps en déplacements et en files d'attente pour leurs achats. La plateforme réduit ce temps et ouvre de nouveaux canaux de vente aux commerçants."),
 ("h1", "3. Objectifs mesurables"),
 ("n", ["Livrer au moins 90 % des commandes dans le délai maximum annoncé dans les zones ouvertes (cible à confirmer).",
        "Mettre en service un paiement en ligne par mobile money et carte, avec rapprochement quotidien, et le paiement en espèces à la livraison avec reversement contrôlé.",
        "Offrir à l'acheteur le suivi de position du livreur pour 100 % des livraisons.",
        "Fournir au propriétaire un tableau de bord statistique des livraisons et des encaissements.",
        "Suivre en continu les performances de l'application (disponibilité, temps de réponse, erreurs), comme prévu au plan initial."]),
 ("h1", "4. Périmètre"),
 ("h2", "Inclus"),
 ("b", ["Application acheteur, vendeur et livreur (site installable sur téléphone, une seule base de code pour les quatre rôles).",
        "Tableau de bord du propriétaire.",
        "Paiement en ligne et paiement en espèces à la livraison encaissé par les livreurs, notifications, suivi de position, statistiques.",
        "Pilote sur quelques quartiers de Douala."]),
 ("h2", "Exclu (phase 1)"),
 ("b", ["Livraison hors de Douala.", "Application native sur les magasins d'applications.", "Programme de fidélité et promotions avancées.", "Entrepôts et stock géré par la plateforme."]),
 ("h1", "5. Parties prenantes et rôles"),
 ("t", [["Partie prenante", "Rôle dans le projet"],
   ["Propriétaire / sponsor", "Décide, finance, suit les statistiques, encaisse les paiements."],
   ["Chef de projet", "Planifie, coordonne, rend compte du risque et de l'avancement."],
   ["Équipe technique", "Conçoit et développe la plateforme."],
   ["Vendeurs (physiques, moraux, supermarchés, détaillants)", "Publient produits et prix, valident les achats, mettent les produits à disposition."],
   ["Acheteurs", "Se connectent, achètent, suivent la livraison."],
   ["Livreurs", "Se connectent, prennent les courses, livrent."],
   ["Prestataire de paiement", "Fournit la solution de paiement (mobile money, carte)."],
   ["Hébergeur de la plateforme (Supabase)", "Base de données, authentification, temps réel ; dépendance à un service géré, avec un schéma en SQL standard donc migrable."]]),
 ("h1", "6. Gouvernance"),
 ("b", ["Comité de pilotage : sponsor, chef de projet, un représentant vendeurs, un représentant livreurs ; réunion mensuelle.",
        "Point d'avancement hebdomadaire de l'équipe projet.",
        "Toute modification de périmètre, de délai ou de budget est soumise au sponsor par demande de changement écrite.",
        "Décisions et risques consignés dans un registre tenu par le chef de projet."]),
 ("h1", "7. Hypothèses"),
 ("b", ["Les vendeurs acceptent de gérer leur catalogue et de préparer les commandes dans un délai court.",
        "Un nombre suffisant de livreurs indépendants peut être recruté dans les quartiers pilotes.",
        "Un prestataire agréé de mobile money est disponible pour le Cameroun.",
        "Les smartphones et la connexion mobile des utilisateurs permettent une application légère.",
        "Les livreurs acceptent d'encaisser les espèces puis de les reverser selon un plafond et une échéance."]),
 ("h1", "8. Contraintes"),
 ("b", ["Circulation et état des routes de Douala.", "Qualité variable de la connexion mobile.", "Cadre légal et fiscal local.", "Budget et date de lancement à fixer par le sponsor."]),
 ("h1", "9. Risques principaux"),
 ("t", [["Risque", "Probabilité", "Impact", "Réponse"],
   ["Pas assez de livreurs ou de vendeurs au lancement", "Moyenne", "Élevé", "Pilote par quartiers ; recrutement avant ouverture."],
   ["Retards dus à la circulation", "Élevée", "Élevé", "Délai calculé par zone ; alertes ; livreurs à moto."],
   ["Échec ou fraude de paiement", "Moyenne", "Élevé", "Prestataire agréé ; rapprochement quotidien ; limites de montant."],
   ["Non-conformité légale / fiscale", "Moyenne", "Élevé", "Avis juridique avant lancement."],
   ["Vol ou retard de reversement des espèces", "Moyenne", "Élevé", "Plafond d'espèces par livreur ; solde visible ; échéance ; part du vendeur versée après reversement ; suspension possible."],
   ["Dépendance au service Supabase", "Faible", "Moyen", "Schéma SQL standard et migrations versionnées dans le dépôt."],
   ["Dépassement de budget", "Moyenne", "Moyen", "Priorisation par lots ; revue mensuelle."]]),
 ("h1", "10. Critères de réussite et de clôture"),
 ("b", ["Pilote ouvert dans les quartiers prévus avec l'ensemble des rôles opérationnels.", "Indicateurs de la vision mesurés pendant au moins 4 semaines.", "Revue de clôture signée par le sponsor."]),
 ("h1", "11. Approbation"),
 ("t", [["Rôle", "Nom", "Signature", "Date"], ["Sponsor / propriétaire", "", "", ""], ["Chef de projet", "", "", ""]]),
 ("h1", "12. Décisions prises le 22 décembre 2026"),
 ("t", [["Sujet", "Décision"],
   ["Approche technique", "Supabase (PostgreSQL, authentification, temps réel, fonctions) et site installable (PWA)."],
   ["Connexion", "E-mail et mot de passe d'abord ; connexion par SMS plus tard."],
   ["Espèces", "Les livreurs encaissent eux-mêmes les espèces puis les reversent. Lieu, délai, plafond et caution restent à décider."],
   ["Identité visuelle", "Logo fourni ; le bleu est dominant dans l'application."],
   ["Branche de travail", "v2 (la branche main garde la première version)."]]),
 V2, ASSUME])
save(d, "02_Charte_du_projet.docx")

# ============ 3. CAHIER DES CHARGES ============
d = new("Cahier des charges", "Besoins fonctionnels et non fonctionnels")
build(d, [
 ("h1", "1. Contexte et objet"),
 ("p", "Ce cahier des charges décrit ce que doit faire la plateforme Deliver-A. Version 2 : il intègre le paiement en espèces à la livraison et la connexion par e-mail. Il découle du plan de projet de livraison : difficultés (circulation, files d'attente, manque de temps, imprévus), solutions (livraison dans un délai maximum, commande et règlement en ligne, vérification de la position du livreur) et rôles (vendeur, acheteur, livreur, propriétaire)."),
 ("h1", "2. Acteurs"),
 ("t", [["Acteur", "Capacités principales"],
   ["Vendeur", "Connexion ; positionnement des produits et des prix ; validation des achats ; mise à disposition des produits."],
   ["Acheteur", "Connexion ; achat de produits ; suivi de la position ; réception du paiement (reçu et remboursement le cas échéant)."],
   ["Livreur", "Connexion ; suivi des achats en ligne ; prise en charge et livraison."],
   ["Propriétaire", "Suivi statistique des livraisons ; encaissement des paiements ; suivi des performances de l'application."]]),
 ("h1", "3. Exigences fonctionnelles"),
 ("p", "Priorités : M = indispensable, S = souhaitable, C = pourra venir plus tard."),
 ("h2", "3.1 Comptes et connexion"),
 ("t", [["Réf.", "Exigence", "Priorité"],
   ["F-01", "Inscription par e-mail et mot de passe, avec choix du rôle (acheteur, vendeur, livreur) ; le téléphone est demandé comme contact, non vérifié.", "M"],
   ["F-02", "Connexion sécurisée et déconnexion ; récupération de mot de passe.", "M"],
   ["F-03", "Compte propriétaire créé par l'administration uniquement.", "M"],
   ["F-04", "Connexion et vérification du téléphone par code SMS (après essai d'acheminement vers les opérateurs camerounais).", "C"],
   ["F-05", "Profil vendeur : nom de la boutique, adresse, quartier, horaires, pièces justificatives.", "M"],
   ["F-06", "Profil livreur : pièce d'identité, type de véhicule, validation par le propriétaire avant activation.", "M"]]),
 ("h2", "3.2 Vendeur"),
 ("t", [["Réf.", "Exigence", "Priorité"],
   ["F-10", "Créer, modifier, masquer un produit (nom, prix, stock, photo, catégorie).", "M"],
   ["F-11", "Recevoir une alerte à chaque nouvelle commande payée.", "M"],
   ["F-12", "Valider ou refuser une commande ; un refus déclenche le remboursement et remet le stock.", "M"],
   ["F-13", "Marquer la commande « prête » pour la mise à disposition au livreur.", "M"],
   ["F-14", "Consulter ses encaissements : brut, commission, net, historique ; la part d'une commande payée en espèces est versée après le reversement des espèces par le livreur.", "M"],
   ["F-15", "Import de catalogue en masse (fichier) pour supermarchés et hypermarchés.", "S"]]),
 ("h2", "3.3 Acheteur"),
 ("t", [["Réf.", "Exigence", "Priorité"],
   ["F-20", "Parcourir et rechercher les produits par nom, catégorie, vendeur.", "M"],
   ["F-21", "Panier multi-vendeurs ; une commande par vendeur.", "M"],
   ["F-22", "Saisir l'adresse de livraison : quartier, repère, position sur la carte.", "M"],
   ["F-23", "Voir avant paiement les frais de livraison et le délai maximum annoncé.", "M"],
   ["F-24", "Payer en ligne : Orange Money, MTN MoMo, carte bancaire.", "M"],
   ["F-29", "Payer en espèces à la livraison, dans la limite d'un plafond ; si le vendeur refuse, la commande est annulée et il n'y a rien à rembourser.", "M"],
   ["F-25", "Suivre la commande en temps réel : statut et position du livreur sur la carte.", "M"],
   ["F-26", "Recevoir un reçu et, si besoin, un remboursement.", "M"],
   ["F-27", "Noter la livraison et signaler un problème.", "S"],
   ["F-28", "Commandes favorites et recommande en un clic.", "C"]]),
 ("h2", "3.4 Livreur"),
 ("t", [["Réf.", "Exigence", "Priorité"],
   ["F-30", "Voir les courses disponibles à proximité (commandes prêtes).", "M"],
   ["F-31", "Prendre une course ; seul le premier livreur la reçoit.", "M"],
   ["F-32", "Envoi automatique de la position GPS pendant la livraison.", "M"],
   ["F-33", "Marquer la remise ; preuve de livraison par code remis à l'acheteur.", "M"],
   ["F-34", "Consulter ses gains et l'historique de ses courses.", "S"],
   ["F-35", "Attribution automatique de la course au livreur le plus proche.", "S"],
   ["F-36", "Commande payée en espèces : à la remise, saisir le code puis le montant reçu (jamais inférieur au total).", "M"],
   ["F-37", "Caisse : solde d'espèces à reverser, plafond, échéance, liste des encaissements ; au-delà du plafond, les courses en espèces sont bloquées.", "M"]]),
 ("h2", "3.5 Propriétaire"),
 ("t", [["Réf.", "Exigence", "Priorité"],
   ["F-40", "Tableau de bord : commandes, livrées, en cours, en retard, taux de livraison dans les délais, délai moyen.", "M"],
   ["F-41", "Suivi des encaissements, commissions, reversements aux vendeurs et paiements aux livreurs.", "M"],
   ["F-42", "Validation des vendeurs et des livreurs ; suspension de comptes.", "M"],
   ["F-43", "Paramétrage : délai maximum par zone, commission, frais de livraison.", "M"],
   ["F-44", "Suivi des performances techniques de l'application (disponibilité, erreurs, temps de réponse).", "M"],
   ["F-45", "Export des données (tableur) pour la comptabilité.", "S"],
   ["F-46", "Suivi des espèces : solde et ancienneté par livreur, retards de reversement, marquer une collecte reversée, suspendre un livreur.", "M"]]),
 ("h2", "3.6 Cycle de vie d'une commande"),
 ("p", "Paiement en cours (paiement en ligne seulement) → en attente du vendeur → validée → prête → en livraison → livrée. Une commande payée en espèces commence directement en attente du vendeur. Une commande peut être annulée (refus du vendeur) tant qu'elle n'est pas prise par un livreur. Toute commande non livrée dans le délai maximum est signalée comme « en retard » au propriétaire."),
 ("h1", "4. Exigences non fonctionnelles"),
 ("t", [["Réf.", "Domaine", "Exigence"],
   ["NF-01", "Performance", "Pages principales utilisables en moins de 3 secondes sur une connexion mobile moyenne ; application légère."],
   ["NF-02", "Disponibilité", "Disponibilité mensuelle visée de 99,5 % (à confirmer) ; sauvegardes quotidiennes."],
   ["NF-03", "Sécurité", "Authentification gérée par le service ; échanges chiffrés (HTTPS) ; contrôle d'accès par rôle et par ligne sur chaque table ; le client ne modifie jamais le statut d'une commande ; journal des actions sensibles."],
   ["NF-04", "Paiement", "Aucune donnée de carte stockée par la plateforme ; passage par un prestataire de paiement agréé."],
   ["NF-05", "Données personnelles", "Collecte limitée au nécessaire ; consentement ; droit de suppression ; conformité à la réglementation camerounaise applicable (à vérifier avec un juriste)."],
   ["NF-06", "Compatibilité", "Smartphones Android et iPhone récents, navigateurs courants ; ordinateur pour vendeurs et propriétaire."],
   ["NF-07", "Langues", "Français en priorité ; anglais ensuite."],
   ["NF-08", "Connexion faible", "Fonctionnement dégradé acceptable hors ligne temporaire ; reprise automatique."],
   ["NF-09", "Évolutivité", "Supporter l'ouverture de nouveaux quartiers sans refonte."],
   ["NF-10", "Observabilité", "Journaux, alertes et métriques pour suivre les performances."],
   ["NF-11", "Argent", "Un paiement confirmé crée toujours sa commande ; un webhook invalide ou en double ne change rien ; aucune écriture d'argent par le client."]]),
 ("h1", "5. Règles de gestion"),
 ("b", ["Le prix payé est celui affiché au moment de la commande.", "Le stock est réservé à la commande et restitué en cas de refus.",
        "La commission de la plateforme est un pourcentage du montant des produits (valeur à fixer ; 10 % pris en exemple, stocké dans les paramètres et non dans le code).",
        "Espèces : plafond d'espèces détenues par livreur (exemple : 50 000 FCFA), reversement le jour même (exemple), à confirmer.",
        "La part du vendeur d'une commande en espèces est versée après le reversement de ces espèces.",
        "Le remboursement est automatique en cas de refus du vendeur.", "Le délai maximum est calculé par zone (valeur à fixer ; 60 minutes utilisé dans le prototype).",
        "Un livreur ne peut avoir qu'un nombre limité de courses simultanées (à fixer)."]),
 ("h1", "6. Interfaces externes"),
 ("b", ["Prestataire de paiement mobile money et carte.", "Service de cartographie et de géolocalisation.", "Service de SMS / WhatsApp pour notifications (à confirmer ; au pilote, connexion par e-mail et notifications dans l'application).",
        "Au démarrage, un prestataire de paiement simulé permet de tester le parcours avant le choix du vrai prestataire."]),
 ("h1", "7. Livrables"),
 ("b", ["Plateforme en production pour le pilote.", "Documentation technique et manuel d'utilisation par rôle.", "Formation des vendeurs, livreurs et du propriétaire.", "Rapport de recette et de performances.",
        "17 maquettes de référence (dossier maquettes/) et charte visuelle (maquettes/DESIGN.md)."]),
 ("h1", "8. Critères de recette"),
 ("b", ["Toutes les exigences M sont démontrées sur un jeu de scénarios de bout en bout.", "Un paiement réel de test passe par chaque moyen de paiement.", "Aucun défaut bloquant ouvert ; tests de charge réussis sur le volume cible du pilote."]),
 ("h1", "9. Questions ouvertes"),
 ("b", ["Quel délai maximum engager (le plan initial laisse la valeur en blanc) ?", "Espèces : où et quand le livreur reverse-t-il (bureau, mobile money) ? Quel plafond ? Une caution du livreur ?",
        "Quel prestataire de paiement mobile money et quel fournisseur de SMS ?",
        "Frais de livraison : fixes, par zone ou selon la distance ?", "Les livreurs sont-ils salariés, indépendants ou partenaires ?", "Quels produits sont interdits ?"]),
 V2, ASSUME])
save(d, "03_Cahier_des_charges.docx")

# ============ 4. DOCUMENT TECHNIQUE ============
d = new("Document technique", "Architecture, données, sécurité et exploitation (version 2)")
build(d, [
 ("h1", "1. Objet"),
 ("p", "Ce document décrit l'architecture retenue pour Deliver-A en version 2 (approche B, choisie le 22 décembre 2026) : Supabase et site installable. Le texte de référence détaillé est le document de conception docs/superpowers/specs/2026-12-22-deliver-a-v2-design.md ; le plan de réalisation est docs/superpowers/plans/2026-12-22-deliver-a-v2.md. Les points marqués « choix de l'équipe » sont des recommandations à valider."),
 ("h1", "2. État actuel : prototype (version 1)"),
 ("b", ["Serveur Node.js sans dépendance (server.js), interface web en une page (public/index.html), stockage dans un fichier JSON.",
        "Paiement et position du livreur simulés. Test de bout en bout du parcours (test.js).",
        "Limites : pas de vraie base de données, pas de paiement réel, pas de temps réel, un seul processus.",
        "Le prototype sera déplacé dans un dossier legacy/ ; il sert de scénario de test pour la v2."]),
 ("h1", "3. Architecture cible"),
 ("t", [["Couche", "Choix", "Pourquoi"],
   ["Client", "Site installable (PWA) en TypeScript, React et Vite (choix de l'équipe) ; une seule base de code pour acheteur, vendeur, livreur ; tableau de bord propriétaire sur ordinateur", "Pas de magasin d'applications, mise à jour instantanée, léger sur connexion faible."],
   ["Base de données", "PostgreSQL de Supabase, règles d'accès par ligne (RLS) sur chaque table", "Le client n'utilise jamais la clé secrète ; schéma en SQL standard donc migrable."],
   ["Authentification", "Supabase Auth, e-mail et mot de passe", "Aucun coût de SMS au pilote."],
   ["Logique serveur", "Fonctions SQL « security definer » pour les transitions de commande ; Edge Functions pour le paiement et les notifications", "Le statut d'une commande n'est écrit que par ces fonctions."],
   ["Temps réel", "Statut des commandes par Postgres Changes ; position du livreur par Broadcast (un canal par commande)", "Broadcast tient mieux la charge que Postgres Changes pour la position."],
   ["Stockage", "Photos produits dans Storage, réduites à l'envoi", "Connexion faible."],
   ["Cartographie", "MapLibre avec OpenStreetMap", "Sans coût de licence ; carte légère."],
   ["Tâche planifiée", "pg_cron : marquer les commandes en retard", "Alerte propriétaire ; à confirmer à l'implémentation."],
   ["Paiement", "Prestataire mobile money et carte à choisir ; en attendant, un fournisseur simulé (FakeProvider)", "Permet de tester tout le parcours avant le choix."],
   ["Environnements", "Deux projets Supabase (développement, production) ; migrations SQL versionnées dans le dépôt", "Reproductible."]]),
 ("h1", "4. Modèle de données (principales tables)"),
 ("t", [["Table", "Rôle"],
   ["profiles", "Rôle (vendeur, acheteur, livreur, propriétaire), nom, téléphone de contact, statut (en attente jusqu'à validation pour vendeurs et livreurs)."],
   ["vendors, couriers", "Boutique (adresse, quartier, position, horaires) ; livreur (véhicule, pièce d'identité, disponibilité)."],
   ["products", "Vendeur, nom, prix (entier en FCFA), stock, catégorie, photo, actif."],
   ["orders, order_items, order_events", "Commande, lignes avec nom et prix copiés à l'achat, historique des transitions."],
   ["payments", "Montant, méthode, référence unique du prestataire, statut."],
   ["cash_collections", "Une ligne par commande payée en espèces : montant reçu, livreur, états à_reverser puis reversée."],
   ["payouts", "Versements aux vendeurs et paiements aux livreurs par période."],
   ["courier_locations", "Dernière position de chaque livreur."],
   ["zones, settings", "Délai maximum et frais par zone ; commission, plafond d'espèces et échéance de reversement (paramètres, jamais en dur dans le code)."],
   ["audit_log", "Acteur, action, cible, date."]]),
 ("p", "Les montants sont des entiers en FCFA, sans décimale. Un index existe sur chaque clé étrangère."),
 ("h1", "5. Machine d'états d'une commande"),
 ("t", [["De", "Action (fonction SQL)", "Vers", "Qui"],
   ["(création, paiement en ligne)", "place_order", "paiement_en_cours", "acheteur"],
   ["(création, espèces)", "place_order", "en_attente", "acheteur"],
   ["paiement_en_cours", "webhook de paiement vérifié", "en_attente", "système"],
   ["en_attente", "valider_commande", "validee", "vendeur"],
   ["en_attente", "refuser_commande (remboursement si payée en ligne)", "annulee", "vendeur"],
   ["validee", "preparer_commande", "prete", "vendeur"],
   ["prete", "prendre_course (atomique : un seul livreur)", "en_livraison", "livreur"],
   ["en_livraison", "livrer_commande(code, montant reçu)", "livree", "livreur"]]),
 ("p", "Le client n'écrit jamais orders.status. Chaque fonction vérifie le rôle, la propriété et l'état, puis écrit le changement et son événement dans une seule transaction. Une commande non livrée dans le délai est marquée en retard par mark_late_orders()."),
 ("h1", "6. Paiement en ligne"),
 ("b", ["Une Edge Function crée la demande de paiement ; une seconde reçoit le webhook, déployée sans vérification de jeton car le prestataire n'en envoie pas, et vérifie la signature du prestataire avant de passer le paiement à payé.",
        "Idempotence par référence unique : un webhook en double ou invalide ne change rien.",
        "Rapprochement quotidien avec le relevé du prestataire. Aucune donnée de carte n'est stockée."]),
 ("h1", "7. Espèces encaissées par les livreurs"),
 ("b", ["À la remise, le livreur saisit le code de remise puis le montant reçu (jamais inférieur au total) : livrer_commande crée une ligne cash_collections à l'état à_reverser.",
        "Le solde d'espèces de chaque livreur est calculé ; au-delà du plafond (valeur à fixer), prendre_course refuse les nouvelles courses en espèces (plafond_especes_atteint).",
        "Le livreur reverse les espèces (lieu et délai à décider) ; le propriétaire marque la collecte reversée (reverser_especes).",
        "La part du vendeur (prix moins commission) n'est versée qu'après ce reversement (payer_vendeur).",
        "Risque principal : vol ou retard. Mesures : plafond, solde visible, échéance, écart signalé au tableau de bord, suspension du livreur."]),
 ("h1", "8. Suivi de position et délai garanti"),
 ("b", ["L'application du livreur envoie sa position toutes les 5 à 10 secondes pendant la livraison, avec économie de batterie ; reprise automatique en cas de coupure.",
        "L'acheteur reçoit la position en direct ; le statut passe par Postgres Changes.",
        "Le délai maximum est défini par zone ; le travail planifié marque les retards et le tableau de bord les affiche."]),
 ("h1", "9. Sécurité"),
 ("b", ["RLS sur toutes les tables, testée ; clé secrète uniquement dans les Edge Functions ; secrets du prestataire dans les variables d'environnement.",
        "Un utilisateur ne voit que ses propres commandes et données (risque d'accès à la donnée d'autrui testé explicitement).",
        "Limitation des essais de connexion ; journal d'audit ; HTTPS ; revue de sécurité avant le pilote.",
        "Risque accepté : beaucoup d'utilisateurs n'ont pas d'e-mail ; création de compte avec l'aide d'un agent pour les vendeurs."]),
 ("h1", "10. Performance et connexion faible"),
 ("b", ["Photos réduites, pages légères, états de chargement et d'erreur explicites, mode économie de données sans image.",
        "Pas d'écriture hors ligne complexe : les actions critiques exigent la connexion."]),
 ("h1", "11. Qualité et tests"),
 ("b", ["Tests SQL (pgTAP) des règles d'accès et des transitions de commande ; tests des Edge Functions de paiement (signature valide, invalide, doublon) ; tests Vitest du client.",
        "Parcours de bout en bout avec navigateur (acheteur, vendeur, livreur, propriétaire), en reprenant le scénario de test.js.",
        "Cas surveillés en priorité : dernier article commandé en même temps, webhook en double ou invalide, deux livreurs sur la même course, plafond d'espèces, accès à la donnée d'un autre.",
        "État au 22 décembre 2026 : aucun de ces tests n'est encore écrit ; seul le test du prototype passe."]),
 ("h1", "12. Exploitation"),
 ("b", ["Environnements développement et production ; migrations versionnées ; déploiement avec retour arrière.",
        "Indicateurs suivis : disponibilité, temps de réponse, taux d'erreur, paiements en échec, livraisons en retard, espèces non reversées.",
        "Sauvegardes quotidiennes ; test de restauration mensuel."]),
 ("h1", "13. Plan de réalisation"),
 ("p", "12 tâches en développement piloté par les tests : 1 projet et schéma avec RLS ; 2 tables de commande ; 3 fonctions de commande ; 4 espèces ; 5 Edge Functions de paiement ; 6 commandes en retard ; 7 fondations du client ; 8 acheteur ; 9 vendeur ; 10 livreur ; 11 tableau de bord propriétaire ; 12 parcours de bout en bout et revue de sécurité. Les tâches 3 à 5 manipulent de l'argent : une relecture indépendante est recommandée."),
 ("h1", "14. Décisions à valider"),
 ("b", ["Prestataire de paiement mobile money et ses frais ; fournisseur de SMS (après essai vers les opérateurs camerounais).",
        "Région Supabase (à mesurer depuis Douala).",
        "Espèces : lieu et délai de reversement, plafond, caution éventuelle.",
        "Valeurs de zone : délai maximum, frais, commission.",
        "Méthode d'exécution : tâche par tâche avec relecture indépendante, ou en direct."]),
 V2, ASSUME])
save(d, "04_Document_technique.docx")

# ============ 5. PLAN DU PROJET ============
d = new("Plan du projet", "Phases, livrables, calendrier, équipe, risques et suivi")
build(d, [
 ("h1", "1. Rappel"),
 ("p", "Le plan initial prévoyait un lancement le 15 décembre. Cette date est dépassée : le prototype et les 17 maquettes sont disponibles, la conception v2 est approuvée, mais l'application complète reste à construire. Le calendrier ci-dessous repart de janvier 2027. Les durées sont des estimations à valider avec l'équipe réelle."),
 ("h1", "2. Phases et jalons"),
 ("t", [["Phase", "Période (hypothèse)", "Contenu", "Jalon / livrable"],
   ["0. Cadrage", "Janvier 2027 (4 semaines)", "Validation de la charte, du cahier des charges et de la vision ; décisions sur délai, commission, frais, statut des livreurs ; avis juridique ; choix du prestataire de paiement.", "Documents signés ; budget approuvé"],
   ["1. Conception", "Maquettes et conception faites le 22 décembre 2026 ; février 2027 pour la validation avec vendeurs et livreurs", "17 maquettes (acheteur, vendeur, livreur, propriétaire), charte visuelle, conception Supabase, plan de réalisation en 12 tâches ; choix de la région d'hébergement.", "Maquettes validées sur le terrain ; dossier d'architecture"],
   ["2. Développement lot 1 : socle", "Mars–avril 2027 (8 semaines)", "Projet Supabase et schéma avec règles d'accès, comptes et profils validés, catalogue, commandes et fonctions de transition, administration (tâches 1 à 3, 7 à 9 du plan).", "Version interne démontrable"],
   ["3. Développement lot 2 : paiement et livraison", "Mai–juin 2027 (8 semaines)", "Paiement réel et webhooks, espèces et reversements, commandes en retard, application livreur, position GPS en direct, tableau de bord propriétaire, parcours de bout en bout et revue de sécurité (tâches 4 à 6, 10 à 12).", "Version recette"],
   ["4. Recette et préparation du pilote", "Juillet 2027 (4 semaines)", "Tests de bout en bout, de charge, de sécurité ; formation ; recrutement vendeurs et livreurs.", "Recette signée ; équipes formées"],
   ["5. Pilote", "Août–septembre 2027 (8 semaines)", "Ouverture dans 2 à 3 quartiers (par exemple Akwa, Bonanjo, Bonapriso) ; suivi quotidien des indicateurs.", "Rapport de pilote"],
   ["6. Extension", "À partir d'octobre 2027", "Ouverture de nouveaux quartiers selon les résultats.", "Décision du comité de pilotage"]]),
 ("h1", "3. Livrables par phase"),
 ("b", ["Phase 0 : charte, cahier des charges, vision (ces documents), registre des risques.", "Phase 1 : 17 maquettes, charte visuelle, document de conception et plan de réalisation (faits), dossier technique.", "Phase 2–3 : code source, tests automatisés, documentation d'API.",
        "Phase 4 : plan de tests, rapport de recette, manuels et supports de formation.", "Phase 5 : tableau de bord des indicateurs, rapport de pilote."]),
 ("h1", "4. Équipe proposée"),
 ("t", [["Rôle", "Charge (hypothèse)"],
   ["Chef de projet", "Temps plein sur la durée"],
   ["Développeur(se) principal(e) (API, base de données)", "Temps plein, phases 2 à 5"],
   ["Développeur(se) front (site installable, tableau de bord)", "Temps plein, phases 1 à 5"],
   ["Designer UX/UI", "Temps partiel, phase 1 puis ajustements"],
   ["Testeur / qualité", "Temps partiel, phases 3 à 5"],
   ["Responsable opérations (vendeurs, livreurs, support)", "Dès la phase 3, temps plein au pilote"],
   ["Conseil juridique et fiscal", "Ponctuel, phase 0 et avant le pilote"]]),
 ("h1", "5. Budget"),
 ("p", "À renseigner par le sponsor. Postes à chiffrer :"),
 ("t", [["Poste", "Montant (FCFA)"], ["Équipe de développement et conception", "À renseigner"], ["Hébergement et services (cartes, SMS, WhatsApp)", "À renseigner"],
   ["Frais du prestataire de paiement", "À renseigner"], ["Conseil juridique", "À renseigner"], ["Recrutement et formation vendeurs et livreurs", "À renseigner"],
   ["Marketing de lancement", "À renseigner"], ["Imprévus (proposition : 10 à 15 %)", "À renseigner"]]),
 ("h1", "6. Risques et suivi"),
 ("t", [["Risque", "Réponse", "Responsable"],
   ["Prestataire de paiement tardif ou refusé", "Lancer la sélection dès la phase 0 ; deux prestataires en réserve.", "Chef de projet"],
   ["Manque de livreurs ou de vendeurs", "Recrutement en phase 3 ; pilote limité à quelques quartiers.", "Responsable opérations"],
   ["Délai de livraison intenable", "Délai fixé par zone après mesures du pilote.", "Sponsor"],
   ["Vol ou retard de reversement des espèces", "Plafond, solde visible, échéance, suspension ; valeurs à décider.", "Responsable opérations"],
   ["Dérive du périmètre", "Demandes de changement validées par le comité.", "Chef de projet"],
   ["Connexion mobile faible", "Application légère ; tests sur appareils d'entrée de gamme.", "Équipe technique"]]),
 ("h1", "7. Suivi des performances (étape prévue au plan initial)"),
 ("b", ["Hebdomadaire : avancement par rapport au calendrier, anomalies ouvertes, risques.", "Mensuel : comité de pilotage, budget, décisions.",
        "À partir du pilote : indicateurs du document de vision (livraisons dans les délais, délai moyen, annulations, vendeurs actifs, rétention) et indicateurs techniques (disponibilité, erreurs, temps de réponse).",
        "Revue de fin de pilote avec décision de généralisation."]),
 ("h1", "8. Prochaines actions immédiates"),
 ("n", ["Le sponsor valide ces cinq documents et complète les champs « À CONFIRMER ».", "Décider du délai maximum, de la commission et des frais de livraison.",
        "Consulter un juriste sur l'activité de plateforme, le paiement et la protection des données.", "Contacter deux prestataires de paiement mobile money.",
        "Décider des règles d'espèces : lieu et délai de reversement, plafond, caution.", "Constituer l'équipe et fixer le budget.", "Choisir la méthode d'exécution du code (tâche par tâche avec relecture, ou en direct), puis démarrer le lot 1."]),
 V2, ASSUME])
save(d, "05_Plan_du_projet.docx")
