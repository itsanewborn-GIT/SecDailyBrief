# Mémoire d’audit — règles, correctifs et risques acceptés

Les rapports d’audit datés ont été retirés du dépôt actif le 26 décembre 2026. Cette page
conserve ce qui reste utile: les règles de jugement, les correctifs à ne pas régresser et les
risques acceptés par le propriétaire. Elle ne remplace ni les tests ni les règles de
[RELEASE.md](RELEASE.md).

## Règles de tri qui restent

1. Lire un rapport entier et vérifier chaque affirmation, numéro et référence sur l’arbre courant.
   Un rapport qui cite un ancien paquet est daté, pas accepté sur parole.
2. Classer chaque point: **accepté et corrigé** avec un test, **accepté autrement** si le fait est
   réel mais qu’un autre traitement a été choisi, ou **refusé** avec la preuve ou la doc qui le
   réfute. Un simple message de tri n’est pas une clôture.
3. Mesurer une nouvelle limite sur la charge réelle: un plafond doit avoir sa mesure et un test
   plancher. Ne pas inventer un seuil confortable.
4. Un correctif de sécurité se fait dans la couche responsable; le vendor se ré-épingle depuis le
   commit moteur, jamais par édition manuelle.
5. Mettre à jour les compteurs et documents concernés, rejouer les suites, le lint, le cliquet de
   revue et la cohérence de version. Un test rouge sans correctif n’est pas livré.
6. Garder la trace décisionnelle dans le handover ou le registre d’audit; ne pas faire d’une
   suggestion non validée une décision retenue.
7. Protéger les secrets et données personnelles avant toute publication; vérifier l’historique,
   pas seulement l’arbre.
8. Déclarer comme non exécuté ce qui n’a pas tourné (CodeQL sans GHAS, réseau, envoi réel,
   release). Ne pas transformer une absence de preuve en feu vert.
9. Ne clore qu’avec la liste de ce qui est corrigé, refusé, et encore en attente, avec preuves.

## Correctifs de sécurité et d’intégrité à préserver

- **XSS social**: `html.escape(candidat.titre)` avant toute insertion d’un titre tiers dans le
  rapport. Un test hostile vérifie la neutralisation. Les titres et attributs HTML du rapport
  restent échappés; seules les URL `http/https` deviennent cliquables.
- **CVEListV5**: ne pas le transformer en source d’alertes. Option désactivée par défaut; le
  delta officiel est téléchargé avec contrôle du SHA-256 publié; ZIP et JSON sont bornés en
  nombre, taille et compression (STORED/DEFLATED seulement; lecture réelle plafonnée, sans
  croire `file_size`). Le comptage des sources se fait avant le regroupement des articles.
  Seule une description absente d’une CVE déjà portée par deux sources distinctes est comblée,
  sans changer le score ni créer de ligne. La politique de comparaison des versions de mise à
  jour reste à décider par le propriétaire.
- **F1/F2**: lors de la migration d’une clé héritée, une valeur vide du coffre ne supprime pas la
  clé de config.json; le README nuance l’exception de compatibilité pré-1.7.9. Ne pas réécrire
  les clés dans config.json en dehors de cette migration documentée.
- **Fenêtre d’alerte**: le moteur relit au moins `max(8 h, cadence + 1 h)`; un passage plus
  espacé ne doit pas laisser un trou sans relecture. La déduplication par historique est conservée.
- **Budget de collecte**: l’enveloppe globale (600 s par défaut) doit être testée avant chaque
  nouvel essai HTTP; une source épuisée est marquée non tentée et le run est dégradé. Le pool
  API est borné (4 fils), garde l’ordre des collecteurs, avec une session par fil.
- **Score fantôme**: les preuves CIRCL d’exploitation opérateur et de PoC ne modifient que les
  mesures d’étude; le score réel, la gravité et les seuils restent inchangés. La corroboration
  indépendante regroupe les sources d’un même éditeur. Ne pas confondre mesure et décision.
- **OSV-Scanner**: version et SHA-256 du binaire épinglés en CI; l’exception
  `GHSA-rr9w-vmjp-9cg9` (Pillow ImageMath non utilisé) porte une échéance, filtrée et vérifiée
  par test. Toute autre vulnérabilité doit échouer. Le job gitleaks exige `pull-requests: read`
  sur les PR. Sur un dépôt privé sans GHAS, CodeQL est skippé explicitement.
- **Dépôt privé**: `fetch_engine` envoie le jeton pour l’API Contents en mode brut et pour le
  contrôle d’ascendance; l’API publique `raw` a renvoyé 404 avec le PAT granulaire. Le secret
  `ENGINE_TOKEN` donne à la CI application un accès lecture au dépôt moteur privé. Les dépôts
  sont privés; l’API GitHub de protection de branche exige GitHub Pro ou un dépôt public.
- **Bluesky**: le poids pondéré reste ≤300 caractères; après le renommage du compte au 19
  décembre le message pèse 295. Ne pas revenir à un seuil sans test de longueur réelle.

## Risques ou limites acceptés explicitement, non bloquants

- **Pin local**: le contrôle SHA protège les octets exécutés; `--verify --reseau` est exigé au
  build/release. Un écrivain qui peut modifier à la fois `vendor/veille.py` et son verrou
  contrôle déjà l’installation; le dépôt privé et l’accès GitHub ne sont pas une signature
  d’origine. Ne pas prétendre qu’un contrôle purement local authentifie la provenance.
- **Stockage Linux**: sans trousseau disponible, le fichier `secret.dpapi` contient le secret en
  base64 lisible par le compte, mode 0600; c’est documenté et le diagnostic avertit. Ne pas
  présenter ce mode comme chiffré.
- **Webhooks HTTP**: refusés par défaut; un utilisateur peut consentir explicitement à du HTTP
  pour un réseau de confiance. L’URL du webhook est un secret à ne pas journaliser.
- **Redirections**: un seul `allow_redirects=True` subsistait dans le diagnostic
  `check_country_links` vers des liens publics statiques, sans en-tête d’authentification. Les
  requêtes authentifiées refusent les redirections; ne pas ajouter de secret à la requête de ce
  diagnostic.
- **Reproductibilité**: Windows a été mesuré en double; Linux n’a pas encore été mesuré. Le
  plafond glibc de build protège les distributions plus anciennes. Les archives SLSA/SHA256SUMS
  restent la preuve publiée.
- **Pillow 13.0.0**: aucune version corrigée publiée pour l’avis `GHSA-rr9w-vmjp-9cg9`; le code
  d’application ne fait que dessiner ses pages avec `Image.new`, `ImageDraw`, `ImageFont` et
  n’appelle pas `ImageMath`. À rouvrir à chaque nouvelle version ou nouvel usage de l’image.
- **Données et contenus tiers**: les titres, descriptions et indicateurs distants ne sont pas
  fiables; ne pas transformer un nom de famille malware ou une simple mention en attribution.
  Les fournisseurs de flux peuvent retarder, limiter ou retirer un service; le rapport doit
  rester produit sans celui-ci.

## Mémoire du nettoyage

Les archives détaillées (rapports datés, briefs et journaux chronologiques) ne sont plus dans
le dépôt actif. Si une décision historique reste contestée, la vérifier dans le commit Git
antérieur approprié plutôt que de la reconstituer de mémoire. Les faits ci-dessus et les tests
sont la référence de travail.
