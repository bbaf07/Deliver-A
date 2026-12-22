# Deliver-A v2 — conception (approche B : Supabase + site installable)

Statut : **à approuver**. Branche : `v2`. Date : 22 décembre 2026.

## 1. Intention et pourquoi

Faire passer Deliver-A du prototype (fichier JSON, paiement simulé) à une plateforme
utilisable en **pilote réel dans 2 à 3 quartiers de Douala** (Akwa, Bonanjo, Bonapriso),
avec le moins de travail possible. Le plan de projet initial reste la base : quatre rôles
(vendeur, acheteur, livreur, propriétaire), commande et paiement en ligne, suivi du livreur,
délai maximum, statistiques et suivi des performances.

L'étude de l'existant montre que **Spreeloop** offre déjà à Douala trois applications
équivalentes (acheteur, commerçant, livreur) avec mobile money et suivi. Deliver-A ne gagnera
pas sur les fonctions de base : il se différencie par (1) les **supermarchés, hypermarchés et
détaillants** (import de catalogue en masse), (2) un **délai maximum garanti par zone**
avec alerte de retard, (3) un **tableau de bord propriétaire** complet (encaissements,
reversements, qualité de service). *Ce positionnement est ma proposition ; il n'a pas été validé.*

## 2. Objectifs, non-objectifs, contre-objectifs

**Objectifs (pilote)**
- Parcours complet réel : inscription, catalogue, commande, paiement, validation vendeur,
  livraison avec suivi, code de remise, statistiques.
- Paiement en ligne réel (mobile money) et paiement à la livraison avec plafond.
- Délai maximum par zone, retards détectés et visibles du propriétaire.
- Fonctionner correctement sur Android d'entrée de gamme et connexion faible.

**Non-objectifs (v2)**
- Applications natives dans les magasins ; livraison hors Douala ; fidélité et promotions ;
  attribution automatique au livreur le plus proche (prévue ensuite) ; plusieurs langues
  (français seulement).

**Contre-objectifs (échec même si ça « marche »)**
- Un paiement confirmé sans commande, ou une commande livrée non payée sans trace.
- Un utilisateur qui voit les commandes ou données d'un autre.
- Une application inutilisable sans bonne connexion.

## 3. Approches envisagées

| | Approche | Compromis |
|---|---|---|
| A | API Node.js et PostgreSQL gérés par l'équipe | Contrôle total, mais authentification, temps réel et files à construire |
| **B** | **Supabase (PostgreSQL, Auth, Realtime, Edge Functions, Storage) + site installable** | Le plus rapide pour un pilote ; schéma en SQL standard donc migrable ; dépendance à un service |
| C | Trois applications natives | Meilleure expérience, trois fois plus de travail, passage par les magasins |

**Choix de l'utilisateur : B** (décision du 22 décembre 2026).

## 4. Architecture

- **Client :** un site installable (PWA) en TypeScript. *Mon choix : React avec Vite et
  l'extension PWA* ; un seul code pour acheteur, vendeur, livreur ; tableau de bord propriétaire
  sur ordinateur dans la même base de code. Carte : MapLibre avec OpenStreetMap.
- **Base :** PostgreSQL de Supabase. Toutes les règles d'accès sont des politiques **RLS**
  (Row Level Security) sur chaque table ; le client n'utilise jamais la clé secrète.
- **Logique serveur :** fonctions SQL (`security definer`) pour les transitions de commande ;
  **Edge Functions** pour le paiement et les notifications.
- **Temps réel :** statut des commandes par *Postgres Changes* (filtré par RLS, suffisant
  pour un pilote) ; **position du livreur par Broadcast**, un canal par commande.
  La documentation Supabase recommande Broadcast pour la montée en charge, car Postgres Changes
  vérifie les droits de chaque abonné pour chaque changement.
- **Stockage :** photos produits dans Storage, réduites à l'envoi (taille maximale et miniatures).
- **Tâche planifiée :** marquer les commandes en retard et alerter (extension `pg_cron` ou
  fonction planifiée ; *à confirmer à l'implémentation*).
- **Environnements :** deux projets Supabase (développement, production), migrations SQL
  versionnées dans le dépôt.

## 5. Connexion

**Décision du 22 décembre 2026 : email et mot de passe d'abord** (Supabase Auth, confirmation par email).
Aucun coût par SMS au pilote. Le numéro de téléphone est demandé à l'inscription comme simple
champ de contact (livreur et acheteur), non vérifié.
*Plus tard :* connexion par code SMS via le hook « Send SMS » de Supabase (Twilio, MessageBird,
Vonage ou fournisseur local), après essai d'acheminement vers les opérateurs camerounais.
*Risque à accepter :* beaucoup d'utilisateurs n'ont pas d'email ; prévoir la création d'un compte
avec aide d'un agent pour les vendeurs, et limiter les essais de connexion.

Rôles : table `profiles(role)` avec `vendeur`, `acheteur`, `livreur`, `proprietaire`.
Vendeurs et livreurs ont un statut `en_attente` jusqu'à validation par le propriétaire.

## 6. Données (principales tables)

`profiles`, `vendors`, `couriers`, `products`, `orders`, `order_items`, `order_events`,
`payments`, `cash_collections`, `payouts`, `courier_locations` (dernière position seulement),
`zones` (polygone, délai maximum, frais), `settings` (commission), `audit_log`.
Montants en **entiers FCFA**. Prix et noms copiés dans `order_items` à l'achat.
Index sur clés étrangères ; un seul schéma `public` avec RLS partout.

## 7. Commande, paiement, livraison

**États :** `paiement_en_cours` (paiement en ligne seulement) `→ en_attente → validee → prete → en_livraison → livree`, plus `annulee`.
Le client ne modifie jamais le statut directement : il appelle des fonctions
(`valider`, `refuser`, `preparer`, `prendre`, `livrer`) qui vérifient le rôle, la propriété
et l'état, puis écrivent le changement et son événement dans une seule transaction.
« Prendre » est atomique : un seul livreur obtient la course.

**Paiement en ligne :** une Edge Function crée la demande de paiement chez le prestataire ;
une seconde Edge Function reçoit le **webhook** (déployée sans vérification de jeton Supabase,
car le prestataire n'envoie pas de jeton) et **vérifie la signature du prestataire** avant
de passer le paiement à « payé » et la commande à `en_attente`. Une référence unique par
tentative garantit l'idempotence. Rapprochement quotidien avec le relevé du prestataire.

**Paiement à la livraison (décision du 22 décembre 2026) :** les livreurs **encaissent eux-mêmes
les espèces** puis les reversent. Autorisé sous un plafond (valeur à fixer). À la remise, le livreur
saisit le code de remise puis confirme le montant reçu (`cash_collections`, état `a_reverser`).
Le solde d'espèces non reversées de chaque livreur est calculé et visible du propriétaire.
**Reversement :** le livreur remet les espèces (au bureau ou par mobile money, *à décider*) ;
le propriétaire marque la collecte `reversee`. Un **plafond d'espèces détenues par livreur**
bloque la prise de nouvelles courses en espèces au-delà (valeur à fixer). La part du vendeur
(prix moins commission) est versée après le reversement des espèces de cette commande.
*Risque principal : vol ou retard de reversement. D'où le plafond, le solde visible, la date
limite de reversement et l'écart signalé dans le tableau de bord.*

**Remise :** code à 4 chiffres affiché à l'acheteur et exigé du livreur.
**Annulation par refus :** remboursement automatique, stock restitué.

## 8. Écrans

Les 17 écrans de `maquettes/index.html` (bleu dominant, voir `maquettes/DESIGN.md`) servent de référence, avec les ajustements issus
de l'étude (paiement à la livraison, adresse enregistrée, économie de données, sonnerie vendeur).

## 9. Performance et connexion faible

Photos réduites ; pages légères ; états de chargement et d'erreur explicites ; reprise
automatique de la position du livreur ; mode économie de données sans image.
Pas d'écriture hors ligne complexe en v2 : les actions critiques exigent la connexion.

## 10. Sécurité

RLS sur toutes les tables, testée ; clé secrète seulement dans les Edge Functions ;
secrets du prestataire dans les variables d'environnement Supabase ; journal d'audit ;
limitation des essais de connexion et de l'envoi de SMS ; aucune donnée de carte stockée.
Revue de sécurité avant le pilote.

## 11. Tests

Développement piloté par les tests : tests SQL des politiques RLS et des transitions de
commande ; tests des Edge Functions de paiement (signature valide, invalide, doublon) ;
parcours de bout en bout avec navigateur (acheteur → vendeur → livreur → propriétaire)
en reprenant le scénario de `test.js`.

## 12. Décisions qui sont les miennes (à contester)

- React, Vite et PWA ; MapLibre et OpenStreetMap.
- Broadcast pour la position du livreur.
- Statut de commande par Postgres Changes pour le pilote.
- Une seule base de code pour les quatre rôles.
- Positionnement (supermarchés, délai garanti, tableau de bord).

## 13. Laissé à l'équipe qui construit

Choix du prestataire de paiement et de SMS (après essai), région Supabase (à mesurer depuis
Douala), valeurs de zone, délai, frais et plafond d'espèces, design visuel final.

## 14. Questions encore ouvertes pour le propriétaire

1. ~~Espèces encaissées par les livreurs ?~~ **Oui** (22 décembre 2026). Reste à décider :
   lieu et délai du reversement, plafond d'espèces détenues, caution éventuelle du livreur.
2. ~~Connexion par SMS ou email ?~~ **Email et mot de passe d'abord** (22 décembre 2026).
