# AvantageMax · Monetisation Lab (4 tests)

**Démonstrations fonctionnelles, sans frais fixes, données fictives et sans backend.** Ce dossier est autonome et ne modifie aucun autre projet du dépôt.

## Tester les 4 idées

| Test | Produit / prestation envisagé(e) | Lien local | Acheteur hypothétique | Ce qu'il faut mesurer |
| --- | --- | --- | --- | --- |
| 01 Kit Alternance | Kit numérique (CSV, planning, budget) | [Ouvrir](kit-alternance/index.html) | Étudiants / alternants | 3 essais réels et une volonté de l'utiliser |
| 02 Tableau associatif | Fichier de données propre + 3 graphiques | [Ouvrir](data-dashboard/index.html) | Association / petite structure | 2 besoins concrets d'analyses de données |
| 03 Pré-diagnostic visibilité | Rapport ponctuel non technique | [Ouvrir](audit-presence/index.html) | Activité locale / indépendant | Intérêt pour un rapport limité aux données publiques |
| 04 Simulateur | Test de prix et d'effort | [Ouvrir](simulateur/index.html) | Usage personnel | Éviter les dépenses avant signaux d'intérêt |

Le **site d'accueil** est [index.html](index.html).

## Connecteurs utilisés

- **GitHub :** héberge les prototypes et leur code versionné dans ce dossier.
- **Notion :** une page de démonstration privée « Kit Alternance » a été créée dans l'espace connecté ; l'URL privée n'est pas ajoutée à ce dépôt public.
- **Render :** peut publier ce dossier comme site statique, sans base Supabase ni Appwrite ; tout comportement est entièrement local au navigateur.

## Comment déployer un site statique sur Render

- Source Git : ce dépôt, branche `main`.
- Build command : `echo "Static site - no build"`.
- Publish path : `monetisation-lab`.
- Ne pas créer de service web applicatif, ni base de données, ni clé API.

## Sécurité, données, limites

- Exemples 100 % fictifs. Ne pas saisir de données personnelles sensibles ou de secrets.
- `localStorage` est utilisé uniquement pour le planning du kit, sur l'appareil local.
- Pas de paiement intégré ni d'envoi automatique d'emails.
- Le pré-diagnostic n'est **pas** un audit technique, de cybersécurité, RGPD ou de conformité.
- Aucune estimation de revenus ne constitue une promesse de résultat.
- **Hypothèse commerciale du projet :** avant toute vraie vente, contrôler les licences de chaque outil, les droits sur les données, ton statut pour facturer, ton contrat d'alternance et les règles de déclaration des revenus.
