# Veille AvantageMax (sources publiques)

## Où voir les résultats

- Site : https://avantage-max-etudiant-2026.onrender.com
- Nouvelles pistes : [decouvertes.csv](../decouvertes.csv)
- Dernier passage : [etat.json](etat.json)
- Sources interrogées : [sources.json](sources.json)
- Workflow : [avantage-max-veille.yml](../../.github/workflows/avantage-max-veille.yml)

## Automatisation

GitHub Actions lance `collecte.py` **le lundi et le jeudi à 07:37 UTC** avec le déclencheur `schedule`. Le bouton **Run workflow** dans Actions permet aussi un lancement manuel. Il est également exécuté lorsque la configuration ou le collecteur change sur la branche principale. Aucun serveur ni abonnement supplémentaire n'est nécessaire.

La routine :

1. Lit les README de répertoires GitHub publics par l'API GitHub ; ne copie pas leurs descriptions intégrales.
2. Tente de lire les flux Atom/RSS publics de communautés Reddit. Si Reddit refuse l'accès ou le robots.txt l'interdit, la source est ignorée sans contournement.
3. Détecte uniquement les liens HTTPS, normalise les URLs, élimine les doublons (catalogue existant + découvertes).
4. Ajoute **au maximum 30 nouvelles pistes par passage** (600 maximum dans l'historique) avec le statut **Non vérifié**. Aucun coupon, paiement ou engagement n'est déclenché.
5. Enregistre le compte-rendu et la date dans `etat.json`. Si des fichiers changent, le bot pousse un commit ; Render redéploie la page publique avec les nouvelles lignes.

## Important : validation de la fiabilité

**Ce détecteur ne garantit ni la gratuité, ni la validité, ni l'éligibilité en France.** Les listes GitHub sont parfois américaines, périmées, ou orientées vers l'affiliation. Les commentaires Reddit ne confirment pas une promotion. L'interface sépare les fiches « Veille auto — non vérifié » des six premières offres relues sur les pages officielles.

Les plateformes UNiDAYS, Student Beans, France Student et ISIC figurent dans `sources.json` comme **répertoires à consulter manuellement**. Le robot ne se connecte pas à tes comptes et ne contourne pas leurs protections. Un outil de scraping privé serait inadapté sans accord explicite et respect des conditions d'utilisation.

## Maintien dans le temps

- Dans GitHub : Settings → Actions → General, vérifier que les Actions sont autorisées et que le token du dépôt peut écrire les contenus si le bot ne parvient pas à pousser.
- GitHub peut **retarder** les planifications ; pour les dépôts publics sans activité durant **60 jours**, le workflow peut être désactivé automatiquement. Vérifier la page Actions et utiliser **Run workflow** si nécessaire.
- Tu peux mettre à jour les listes dans `sources.json`, mais uniquement avec des répertoires publics et des flux RSS autorisés. Le script ne suit pas les liens à travers un site ni ne valide le prix chez le marchand.
- L'export « Tout exporter, y compris les nouveautés » fournit un CSV actualisé directement depuis le site, importable dans Excel. Le classeur XLSX historique reste une photographie antérieure.

## Lancer localement

```sh
python avantage-max-unifie/veille/collecte.py --self-test
python avantage-max-unifie/veille/collecte.py --dry-run
python avantage-max-unifie/veille/collecte.py
```

Python 3.12+ (bibliothèque standard, réseau requis sauf auto-test). Les contenus ou données des comptes utilisateurs ne sont jamais envoyés aux sources.
