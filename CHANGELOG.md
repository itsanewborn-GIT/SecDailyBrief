# Changelog

## Unreleased

### Added

- **Le moteur publie une edition JSON versionnee : `archive/AAAA-MM-JJ.edition.json`.** Le
  moteur epingle passe au commit `638f0e6` (2 janvier 2027). Le fichier porte les compteurs,
  les priorites avec leur niveau de preuve, les sections dans l'ordre du courriel, le plafond
  et le nombre d'articles masques de chaque flux, et les regles d'ordre publiees avec les
  donnees ; `archive/editions.json` liste les jours disponibles. Il ne contient ni chemin
  local, ni etat de collecte, ni score fantome. C'est ce fichier, et non le `.txt` reparse,
  que lira la version lecteur de cette application : le format est documente cote moteur
  (`EDITION.md`) et sa version monte quand un champ disparait ou change de sens.
- **L'echelle de preuve d'exploitation est resserree au niveau 2.** Constat de l'apercu reel :
  trois des cinq priorites etaient des avis WordPress notes « corrobores » parce que deux
  redactions les avaient repris. Deux reprises sont une couverture, pas une exploitation ; le
  niveau 2 demande desormais un fait d'exploitation (revendication de rancongiciel, exploitation
  constatee par CIRCL ou Shadowserver, ou qualifiee comme telle).

- **Le moteur epingle passe au commit `2eec514` (2 janvier 2027).** Resynchronisation
  demandee par le proprietaire, apres un ecart mesure de **55 fonctions manquantes et 15
  divergentes** entre `vendor/veille.py` et le moteur vivant. La copie embarquee gagne l'ordre
  des priorites par preuve d'exploitation, les plafonds d'affichage par flux, la CVE List, le
  collecteur Patchstack, les fiches de fin de support, ThreatFox et HIBP. Catalogue suivi :
  **193 flux et 21 collecteurs d'API, 214 sources cataloguees, 212 tentees** (les deux flux
  volontairement desactives restent CERT Sante et NUKIB) ; README et valeurs epinglees des
  tests mis a jour en consequence.
- **Le moteur epingle corrige trois defauts trouves par le lint de l'application.** Ruff ne
  se contente pas du code de l'application : il verifie aussi `vendor/veille.py`, et c'est le
  seul endroit ou le moteur est relu par un autre que lui-meme. Trois signalements, corriges a
  la source dans le moteur (`d1e4149`) : `_eol_date` annotait son retour `date | None` sans
  importer `date`, latent parce que les annotations ne sont pas evaluees ; `_cve_list_article`
  calculait une chaine de gravite que personne ne lisait ; une boucle des revendications
  nommait sa variable `date` et masquait le type du module. Verrou et lien du README suivent.
- **Garde-fou d'ecart moteur : `python tools/fetch_engine.py --ecart`.** Le controle existant
  disait si le fichier local etait intact ; il ne disait pas s'il etait encore d'actualite,
  et un fichier parfaitement intact peut decrire un moteur de trois jours. Le nouveau mode
  compare le commit epingle a la tete de `main` du depot du moteur, nomme les fonctions
  presentes en amont et absentes ici, celles qui different, et donne la commande de
  resynchronisation. Le workflow `ecart-moteur.yml` le rejoue chaque jour a 06:00 UTC et a
  chaque poussee. Il reste **hors du workflow `tests`** : une CI principale rouge en
  permanence n'apprendrait plus rien, alors qu'ici le rouge veut dire une seule chose.

- **SEC EDGAR reads its filings over a date range.** The pinned engine replaces the
  `getcurrent` Atom feed with a collector, `collect_edgar_item_105`: EDGAR's full-text
  search accepts a date range (`q="Item 1.05"`, `forms=8-K`, `dateRange=custom`), returns
  the filings of the period and carries an `items` list, so a deposit is kept only when it
  declares 1.05 instead of guessing the item from a summary — Soluna Holdings (17 December
  2026, items 1.01/3.02/8.01/9.01) came back only because an exhibit mentions the item, and
  is dropped. The window is `EDGAR_DAYS` (7 days) and never narrower than the report window,
  so a Sunday filing reaches the Monday pass; the reported link is the filing's primary
  document under `/Archives/edgar/data/<cik>/<accession>/<file>`. The source name is
  unchanged, so weight 3, the displayed link and the alert ordering follow. `getcurrent`
  served 100 filings covering **1 h 28** (measured 1 January 2027): a daily pass missed
  everything outside that hour, and the previous keyword filter kept 0 of those 100.
  Catalogue counters follow: 190 RSS feeds and 18 API collectors, 208 catalogued and 206
  attempted unchanged.
- **Optional HTML validation with vnu.** The pinned engine adds the manual, non-blocking
  workflow `vnu.yml`: it downloads Nu Html Checker 26.12.22 (MIT) with a pinned SHA-256 and
  validates a representative report. The test is skipped unless `VNU_BIN` is set, needs no
  secret and is not a watch source.

### Fixed

- **The SEC 403 was an undeclared tool, not a network block.** The SEC refuses a client that
  does not declare its traffic in the `User-Agent`, and also refuses two declarations that
  look right: a `Mozilla/5.0 … Chrome/122` string answered 403, and so did
  `SecDailyBrief/1.0 (+https://github.com/…)` — the form RFC 9110 recommends. Only
  `SecDailyBrief/1.0 (contact@example.com)` answered **200** (same URL, same minute, five
  agents, measured 1 January 2027). The engine now declares that agent to `sec.gov` hosts
  only, builds the contact from the sender address the launcher already passes
  (`EMAIL_USER`, never written in a tracked file), tries no second agent on a 403 — SEC
  rejects both fallbacks — and reports `403 SEC: undeclared tool` instead of counting a
  network retry. Verified live rather than on a fixture: 200, 100 entries, 75 118 bytes.
- **HTML report declares its doctype.** `render_html()` now starts with `<!DOCTYPE html>`,
  the only vnu error found on the real report and preview. The application pins the engine
  merge `215e0be8b28b509039104da74ee3fe408dab5bb7` (564 335 bytes, SHA-256
  `1f45c5a6000b2a53fe32917cce10aaf957d08ecae1cc396ce8d2be10ae4eb28d`), with a
  compatibility test red before the repin and green after.

## 1.0.2, 29 December 2026

Version 1.0.2 du 29 décembre 2026. Elle succède à la version 1.0.1.

### Added

- **Official incident alert channel.** The pinned engine adds an alert channel for official
  incident disclosures from Google, Microsoft, AWS, Apple, OpenAI and the SEC EDGAR
  `getcurrent` Atom feed for Form 8-K Item 1.05 (keyword-filtered in the engine). Matching
  posts are flagged `incident_officiel`, pass the ordinary alert floor, are ordered ahead of
  other alerts within `ALERT_MAX`, and the official copy is kept when sources share a link
  in alert mode. Advice/training titles and negated EDGAR lines are excluded. Anthropic has
  no official RSS feed; SEC EDGAR answered HTTP 403 from the evaluation environment and is
  covered by an offline fixture only. Detection remains keyword-based. Engine audit: four
  rounds with the four reviewers (including Muse Ember 1.1) and all majors corrected;
  engine **590** tests passed / **4** skipped, Ruff clean.
- **BlueSky alert channel.** Settings and the setup wizard gain a BlueSky checkbox with an
  account identifier and an app password (both stored in the encrypted secret store, never in
  `config.json`), a **Tester Bluesky** button that sends only an explicit test message, and
  nine-language labels. The pinned engine gains a `bluesky` webhook target: AT Protocol
  session on `https://bsky.social`, deterministic TID derived from the text, `getRecord`
  before `putRecord`, 300-grapheme / 3,000-byte bound, no secret in logs or in the retry
  queue. Same text is never posted twice; an existing record with different text is refused.
  Engine **583** tests (Windows local 579 passed/4 skipped, CI 581 passed/2 skipped). The
  audit corrections align password trimming, replace the unreachable assertion by a clean
  fallback, and document the conservative local count and the retry of failed channels.
  No real send was made; activation remains a separate owner decision.

### Changed

- **Alert cap raised to 10.** `ALERT_MAX` now defaults to 10 (ordinary and Orca alerts),
  and the alert workflow sets 10; the rest still waits for the next pass. Official incident
  disclosures remain ordered first, so ten of them can fill the pass. Engine **591 passed,
  4 skipped** locally after the test-isolation fix; four-regards audit with two minor test
  findings corrected.
- **Alert and share hashtag.** Engine and Social alert headers become
  `🚨 New #Cybersecurity alerts`; the hashtag is in the header, with no final hashtag line.
  The mail “Partager sur” texts for X, BlueSky and Telegram are recomposed with the same
  template (up to three priorities or alerts, short `Details:` link) and fit the X 280 /
  BlueSky 300 limits. Discord becomes a plain text link, without its logo or a pre-filled
  message; Orca alerts
  keep their existing `AI security alert` format. Social **341** tests in CI; engine **566**
  tests in CI (564 passed/2 skipped on Linux) for the hashtag commit.

### Fixed

- **Scheduled tasks are no longer repointed silently to another valid build.** Opening the
  application migrates without asking only legacy console tasks or tasks whose executable
  is missing. A task that points to another valid `SecDailyBrief.exe` now triggers one
  confirmation dialog, in the nine interface languages, listing the old path, the new one
  and the tasks concerned; a refusal leaves them unchanged. The migration rewrites only the
  command and arguments of the announced existing tasks, does not create an absent task,
  and no longer removes orphan edition tasks at startup. The decision is written to the
  journal. Covered by tests for refusal, acceptance, legacy, missing executable, deleted
  task and unannounced task.
- **BlueSky app-password guide path.** The README, the revocation section and the
  nine-language help now give the current path: **Settings → Privacy & security → App
  passwords → Add App Password** (French: **Paramètres → Confidentialité et sécurité → Mots
  de passe d'application → Ajouter un mot de passe d'application**). The previous
  "Settings → App Passwords" shortcut did not match the interface shown by the owner.

### Tests

- 941 app tests: 916 passed and 25 skipped on Windows; 932 passed and 9 skipped under Linux
  in the release candidate CI (Windows local: 915 passed and 26 skipped). Moteur **591 passed,
  4 skipped**, Ruff vert ; Social **341** tests. Les quatre regards ont clos les audits des
  canaux, du plafond d'alertes, du garde-fou de migration et du candidat de release.

## 1.0.1, 25 December 2026

Version publiée le 29 décembre 2026 sous le tag `v1.0.1` et la release GitHub du même jour, après accord explicite du propriétaire. Le code est public depuis le 29 décembre 2026. Elle succède à la version unifiée 1.0.0. Complétée le 29 décembre 2026 par la clôture SOC-04 à SOC-08, les métadonnées PEP 639 et la correction des alertes CodeQL de qualité.

### Added

- **Clôture SOC-04 à SOC-08.** SOC-04 valide atomiquement les textes du digest social et rejette les scores non finis ou débordants ; SOC-05 et SOC-05b mémorisent un lot d'alertes et son texte exact pour une reprise Bluesky idempotente, les alertes nouvelles formant un lot séparé ; SOC-06 ajoute les verrous de build, SOC-07 les outils de sécurité déterministes et SOC-08 la vérification CSP réelle dans Chromium. PR sociales #5 à #10 fusionnées, CI verte, 287 tests sociaux au 29 décembre 2026.
- **Audit local allégé et modèles (29 décembre 2026).** Sur les changements sensibles, une Passe 1 à quatre regards avec diff et baseline préchargés et budget d'outils réduit ; la Passe 2 est réservée aux constats sérieux, les points mineurs étant tranchés par le lead. `openai/gpt-oss-20b` remplace Copilot comme regard Qualité, avec repli automatique sur le payant non encore utilisé le moins cher.
- **Audit local v2.5 — `evidence` en un seul extrait contigu et contrôlé.** Le prompt v2.5 exige un seul extrait contigu copié exactement du fichier nommé, sans étiquette, prose, ellipse ni plusieurs plages, avec exemple et contrôle avant envoi ; la règle est propagée dans `AUDIT-LOCAL-V2.md`, le journal et le handover. `tools/audit_local_v2.py valider` relit chaque fichier au commit cible via `git show`, normalise les fins de ligne et refuse une `evidence` qui n'est pas une sous-chaîne exacte. Test rouge avant le correctif (quatre formes non conformes), vert après.
- **Audit local v2.4 — cohérence des prompts.** Le lead vérifie `BASE`/`TETE`/`RUN`/`BASELINE` et joint le schéma applicable avant tout envoi ; un relecteur bloqué (paramètre manquant, SHA invérifiable) ne rend pas de JSON et répond en texte `BLOQUE: <motif>`, traité comme rapport manquant ; les consignes de format du tour 1 (schéma `constat-v2`, préfixes d'ID, maximum de trois constats) sont explicitement remplacées au tour 2 ; l'unicité des IDs est vérifiée par le lead/le validateur ; « maximum trois constats » vaut toutes sévérités confondues ; Ruff est lancé avec `--no-cache --no-fix` (ou `format --check --no-cache`), jamais `--fix` ni de cache dans le dépôt. La v2.4 porte aussi les six **Consignes au lead** pour chaque changement : comportement attendu décrit et validé avant de coder, étapes de vérification pour l'utilisateur, résultats réels des tests (« non vérifié » sinon), aucun test ou contrôle assoupli sans accord explicite, constats des relecteurs listés avec décision et motif (rejet `critical`/`major` soumis au propriétaire), clôture en « vérifié / non vérifié / ce qui pourrait mal tourner ». Aucun changement des schémas.
- **Audit local v2.3 — contrat resserré.** `docs/audit-local-v2/PROMPTS.md` exige le SHA complet pour `TETE`/`reviewed_revision`, des IDs d'au moins cinq caractères préfixés par rôle, explicite catégorie, type, sévérité et confiance, précise l'équivalence (même acteur, même périmètre), encadre les tests hors ligne/isolés et le masquage `[REDACTED]` des secrets, et exige dans le tour 2 `new_claim_type`/`new_severity` (non nuls seulement pour `REQUALIFIE`). Les schémas `constat-v2.schema.json` et `contre-expertise-v2.schema.json` portent ces règles ; `tools/audit_local_v2.py` et ses tests sont alignés (SHA complet, préfixes d'ID).
- **Audit local v2.2 — précisions des prompts.** `docs/audit-local-v2/PROMPTS.md` place la sonde dans `attack_path` ou `test_proposal` (jamais `evidence`, réservé à l'extrait exact du code), fixe le remplissage des champs obligatoires pour un constat hors sécurité, élargit la portée Sécurité aux échecs introduits, aggravés ou rendus atteignables ou exploitables par le changement, et définit le JSON strict du tour 2 via `docs/audit-local-v2/contre-expertise-v2.schema.json` (`target_id`, verdict `CONFIRME`/`REQUALIFIE`/`REFUTE`/`ABSTENTION`, preuve, justification). Aucun changement du schéma des constats v2 ni du validateur.
- **Audit local v2.1 — mémoire opérationnelle et prompts améliorés.** `docs/AUDIT-LOCAL-JOURNAL.md` consigne les modèles réellement utilisés, leurs rôles et limites, les règles de retrait, l'historique SOC-01 à SOC-03 et les points ouverts. Les prompts v2.1 imposent un JSON strict sans clé supplémentaire, rappellent qu'un durcissement documenté est un constat valable dans `findings`, interdisent de citer des lignes non relues et distinguent les instructions du lead des preuves du commit. Haiku est acté comme second avis payant ponctuel après test SOC-02 ; Lightning n'est pas retenu comme voix décisive et six modèles payants restent non qualifiés.
- **Audit local v2 — protocole durable, prompts et validateur.** `docs/AUDIT-LOCAL-V2.md` fixe les règles (preuves suivies uniquement, capacité nouvelle exigée pour la sécurité, contre-expertise, modèles qualifiés) ; `docs/audit-local-v2/PROMPTS.md` fournit les prompts par rôle et `constat-v2.schema.json` le contrat JSON strict. `tools/audit_local_v2.py preparer` fige diff, révisions, fichiers et empreinte ; `valider` rejette schéma, catégories, révision, fichiers non suivis, doublons et plus de trois constats, puis écrit `validation.json`. Trois tests ajoutés. Flint est retiré des routes de sous-agents ; quatre modèles OpenRouter gratuits sont ajoutés au profil Harness, seul Nemotron 3.5 Lightning réussit texte et lecture outillée (les autres restent non qualifiés après 429).
- **Telegram : mise en page structurée des alertes.** Moteur `5dba4f8` : le message Telegram détaille chaque alerte majeure (titre, CVE, produit, CVSS/EPSS/score, date, résumé factuel, sources et lien de notre page), en texte brut sans Markdown, longueur bornée à 4 096 caractères, mentions `@` neutralisées. Slack et Discord conservent le texte compact inchangé ; Orca garde son format actuel. 2 nouveaux tests moteur.\n
- **Chantier 3, étape A — mesure HTTP passive.** Moteur `b3a3ef1` : chaque requête du moteur passe par un adaptateur transparent qui agrège par hôte les requêtes, statuts, `304`, présence d’`ETag`/`Last-Modified`, octets annoncés, durée et concurrence maximale. L’historique local `http_metrics.json` est borné à 720 passages et ne contient ni URL complète, ni requête, ni secret. Limites par hôte et cache conditionnel restent désactivés jusqu’à l’analyse des mesures réelles. 2 nouveaux tests moteur.
- **Chantier 3 — empreintes d’endpoints et garde du futur cache.** Moteur `167d99e` : la mesure agrège aussi chaque endpoint par une empreinte SHA-256 tronquée de méthode+hôte+chemin, sans query ni secret. Garde non branché : seuls GET/200 avec `ETag` ou `Last-Modified`, taille bornée, sans `no-store`/`private`/`Vary *`, sont admissibles au futur cache. Aucune reponse n’est encore stockée ; 1 test moteur supplementaire.

- **Observabilité des sources et test des canaux (chantiers 1–2).** Moteur `50838fa` : schéma SQLite v4, table `source_runs` bornée à 720 passages (statut, tentatives, articles, octets, durée, cache, cause), requêtes d’historique et détecteur de sources silencieuses sur les derniers passages. Application : boutons « Tester Slack/Discord/Telegram » dans les réglages, message `TEST DE CANAL`, mêmes validations d’adresse que les alertes, aucun état ni historique consommé. 6 nouveaux tests application, dont `test_contrat_sqlite.py` (création par le moteur épinglé, relecture seule par `tendances.charger`) ; boutons de test des canaux validés en conditions réelles par le propriétaire le 27 décembre ; le cache HTTP conditionnel et les limites par hôte restent à concevoir. Moteur **559** tests (553 réussis/4 ignorés).
- **CVEListV5 — enrichissement de référence réservé aux CVE corroborées par au moins deux sources distinctes (moteur `c5410b1`, puis `67b2f09`).** L'option `CVE_LIST_V5_ENABLED`, désactivée par défaut, lit uniquement le delta de la dernière release GitHub cvelistV5 : empreinte SHA-256 publiée contrôlée, tailles du ZIP et du JSON plafonnées, entrées du delta strictement conformes, cache par tag. Elle ne crée aucun article et ne modifie aucun score : elle ne remplit une description absente que si la CVE est déjà corroborée par au moins deux sources distinctes du lot (plusieurs articles d'une même source ne comptent qu'une source). Mesure du delta du 25 décembre 14 h UTC : 356 fiches, 174 nouvelles, 182 mises à jour ; 169 nouvelles absentes du rapport. Les cinq CVE du rapport présentes dans le delta viennent toutes de CVEfeed seul : aucune n'est enrichie aujourd'hui. Ce n'est pas une source d'alertes ; l'option n'est pas encore proposée par l'interface de l'application.
- **OSV-Scanner v2.8.1 dans la CI locale.** L'application ajoute un job `dependances` à `.github/workflows/tests.yml` : binaire officiel épinglé et SHA-256 vérifié, scan de `requirements.txt` et `requirements-ci.lock` copiés en `requirements*.txt` (l'outil refuse les `.lock`). Une seule exception étroite dans `osv-scanner.toml`, `GHSA-rr9w-vmjp-9cg9` (Pillow 13.0.0, ImageMath non utilisé, risque déjà accepté autrement), expire le 31 janvier 2027 ; toute autre vulnérabilité fait échouer le job. Le moteur ajoute l'étape équivalente à `.github/workflows/verifier.yml`, sur ses dépendances CI et dev, sans exception. Validation locale : sortie 0 pour l'application après filtrage de l'avis Pillow, sortie 0 pour le moteur ; YAML et TOML valides ; 11 tests ciblés docs/workflow verts. Aucune dépendance d'exécution modifiée. Les workflows n'ont été ni poussés ni exécutés sur GitHub.
- **Guide « ajouter une source » (moteur).** Fichier ADDING-A-SOURCE.md du dépôt moteur (arbre RSS/API, licence, les six questions de sécurité, tests et commandes), modèle de PR source, lien depuis `CONTRIBUTING.md`. Aucun changement de comportement.
- **Registre des audits.** `docs/AUDITS.md` indexe les huit audits du 25 décembre 2026 (cible, verdict de clôture, renvoi au rapport) ; les rapports antérieurs restent en place.
- **Modèle de menace unifié.** `docs/THREAT-MODEL.md` : actifs protégés, six frontières de confiance, hypothèses hors périmètre, points de vigilance datés et volet compte privé ; lié depuis `SECURITY.md`.
- **Trois priorités visibles.** Le bandeau HTML d'aperçu, le bloc « AT A GLANCE » du PDF et le cadre de synthèse JPG affichent les trois priorités déjà extraites de `TOP PRIORITIES TODAY` (titre échappé, lien seulement http(s), mention « excerpt — the full report prevails »). Le HTML envoyé par le moteur reste son rendu d'origine.
- **Diagnostic sans écriture.** `--doctor` ajoute `Base d'historique` (SQLite en `mode=ro`, `user_version` comparée à `DB_SCHEMA_VERSION` du moteur épinglé, `quick_check`, taille, sauvegardes) et `Dernier passage` (statut, date, durée de `dernier_run.json`). `tendances.charger` ouvre aussi la base en `mode=ro`.
- **CI locale complétée.** `tests.yml` ajoute le job `secrets` (gitleaks épinglé, historique complet) et, côté Linux, ruff épinglé par `requirements-lint.lock` (wheel manylinux avec empreinte), `bump_version.py --check` ; `release.yml` rejoue OSV-Scanner et gitleaks dans `revue` sur le SHA taggé ; CodeQL du moteur passe à 4.39.7 ; le social reçoit une CI minimale (pytest sous empreintes et ruff). Les workflows n'ont pas tourné sur GitHub.

### Changed

- **Métadonnées de licence PEP 639.** `pyproject.toml` déclare `license = "Apache-2.0"` et `license-files = ["LICENSE", "NOTICE"]` ; la wheel 1.0.1 embarque les deux fichiers dans `.dist-info/licenses/` et se construit sans l'avertissement `project.license`. Test documentaire mis à jour ; smoke test dans un venv propre : version 1.0.1 et `--help` code 0.
- **Mise en forme du rapport HTML et de l’aperçu.** Le titre « 🛡️ Cyber security & OSINT watch » est centré. Les cadres « Source health » et « Silent sources » utilisent une police plus petite (`12px`) que le corps du rapport. Dans le bandeau d’aperçu, le libellé des trois priorités passe à `13px` et leurs lignes à `14px`, soit un cran au-dessus des `12.5px` précédents. Moteur ré-épinglé `bb75fff` (528 562 octets, SHA-256 `356f665f23d78db15cbb5f3415fe50aba0411c372a259b5559c49f9bc2abeda5`) ; moteur **554** tests (Windows 550 passed/4 skipped).
- **ReportLab 5.2.0 (mise à jour Dependabot reprise proprement).** `pyproject.toml`, `requirements.txt` et `requirements-ci.lock` sont mis à jour ensemble ; le verrou est régénéré avec `uv pip compile requirements-ci.in --python-version 3.12 --generate-hashes --universal --output-file requirements-ci.lock` et les deux empreintes SHA-256 du wheel 5.2.0 sont vérifiées par installation isolée. La suite complète passe avec cette version (902 tests ; Windows 876/26) et OSV ne remonte que l’avis Pillow déjà accepté et explicitement filtré. Aucune autre version de dépendance ne change.
- **Moteur épinglé : `b0ae6ab6b56573c589db928641ae2f487b44688a`.** `vendor/veille.py` passe aux octets bruts du blob (528 133 octets, SHA-256 `bba4383ec9e2156c77c3317b0ff2a4fd5b992f09ddb7e143dd6f721527514ba4`) ; `vendor/engine.json` et le lien SOURCES du README suivent. Deux tests de compatibilité couvrent l'option CVEListV5 désactivée par défaut et la règle des deux sources distinctes. Six exceptions ciblées sont ajoutées au cliquet `relire_tests` (plafonds CVEListV5, nom du cache, deux bornes JSON devenues suspectes). `fetch_engine --verify` est vert hors ligne ; `--verify --reseau` n'a pas pu être rejoué, le compte GitHub Hormerty étant suspendu.
- **Mises à jour et numérotation (règle du propriétaire, 26 décembre 2026).** `updates.plus_recente` compare désormais les trois nombres : `1.0.2`, `1.1.0` et `2.0.0` sont proposées depuis `1.0.1`, une version égale ou inférieure ne l’est jamais. La numérotation repart de zéro et suit **1.0.0 → 1.0.1 → 1.0.2** : seul le dernier chiffre monte, quelle que soit l’importance du changement, et **uniquement à la demande explicite du propriétaire**. Les commits, tests, CI et corrections locales ne changent jamais la version et ne créent pas de release ; le travail s’accumule localement. `tools/bump_version.py` refuse toujours `minor` et `major`. Tests `test_updates.py` et `test_livraison.py` mis à jour ; la règle est inscrite dans le README, RELEASE.md, le handover et le backlog.

### Fixed

- **Alertes CodeQL de qualité (29 décembre 2026).** L'adaptateur de mesure HTTP signale en debug un `Content-Length` illisible au lieu d'un `except` vide ; le cache CVEListV5 illisible est journalisé avant recalcul ; `CirclStats` compare aussi les CVE d'exploitation confirmées ; deux lambdas de test inutiles sont remplacées par `object`. L'audit local à quatre regards du 29 décembre a relevé que l'égalité mixte de `CirclStats` avec un `dict` n'était pas transitive ; corrigé dans le commit moteur `d171eef`, avec six tests ajoutés au total (568 tests : 564 passed/4 skipped ; CodeQL sans alerte ouverte). L'application est ré-épinglée sur `d171eef` (`vendor/veille.py` 543 515 octets, SHA-256 `20e268a748d747e990bc0b289b39d99b68ca777f82ad3283ce0442cf227d3d59`), lien SOURCES mis à jour.

- **HTML : TTP sur la ligne du détail.** Le bloc `<small>TTP …</small>` n’est plus précédé d’un `<br>` dans les entrées de la liste normale ni dans les top priorities ; il suit le résumé avec une simple espace, ce qui supprime une ligne et trois caractères HTML par entrée concernée. Le texte brut reste inchangé. Moteur ré-épinglé `72f18e0` (528 556 octets, SHA-256 `ac1bd28fcdac896f26a42b1aaa2b449647fa6f91d1d4cc6e4e6e879a5f16309c`) ; moteur **555** tests (Windows 551 passed/4 skipped).

- **Pool API : `ipv4_only()` sérialisé entre les fils.** Le lancement réel du 26 décembre a révélé deux échecs (`Ransomware.live (PRO TAXII)` et `RansomLook`) : le pool phase 2 appelait concurremment un contexte qui utilise un verrou non bloquant sur le patch DNS global. Les autres fils attendent maintenant leur tour ; un imbriquement dans le même fil reste refusé. Le test de pool reproduit trois collecteurs concurrents et exige trois résultats sans erreur. Moteur ré-épinglé `c5dd73e` (528 514 octets, SHA-256 `e5b34d95a68bc72e35749f13bd73d48fedf2681bfe4dd325c610beaef77e7d1e`) ; moteur **553** tests (Windows 549 passed/4 skipped).
- **Fenêtre de relecture des alertes alignée sur l'intervalle configuré.** Le moteur relit par défaut les 8 dernières heures (`ALERT_WINDOW_HOURS`) à chaque passage, mais l'application ne transmettait que l'intervalle de répétition de la tâche (`heures_alerte`). Un intervalle de 12 h ou 24 h laissait donc un trou de 4 h ou 16 h entre deux relectures. `runner.environnement` transmet désormais une fenêtre `max(8, heures_alerte + 1)` ; la déduplication existante par historique (`alertes_publiees.json`) évite les rejeux. Test `test_la_fenetre_d_alerte_couvre_l_intervalle_configure` rouge avant le correctif.
- **CVEListV5 : compter les sources avant le regroupement.** `group_articles` replie une seconde source dans `also_covered` ; `enrich_with_cvelistv5` ne comptait que les sources de `groups`, si bien que la règle des deux sources ne s'appliquait jamais après le vrai pipeline. La fonction accepte désormais `sources_par_cve` construit sur les résultats bruts, comme `apply_corroboration` ; les deux appelants (rapport et alerte) le transmettent. Test moteur `test_cvelistv5_compte_les_sources_avant_le_regroupement` rouge avant le correctif (commit moteur `2522c2b`).
- **CVEListV5 : lecture du delta ZIP réellement bornée.** Le contrôle se fiait à `file_size` du répertoire central, falsifiable, puis `archive.read(info)` décompressait sans plafond sur les octets lus ; ZIP_BZIP2 et ZIP_LZMA n'étaient pas refusés. Le delta est désormais lu par `archive.open(...).read(budget + 1)`, avec un budget cumulé sur les octets réellement lus, et seules les compressions STORED/DEFLATED sont acceptées. Tests rouges avant le correctif (pic mémoire ~9,9 Mo ; BZIP2/LZMA acceptés), verts après ; commit moteur `c3f6ab9`.
- **Budget de collecte (phase 2) — plus aucun nouvel essai après l'échéance du run.** Le budget de 600 s (`BUDGET_ENRICHISSEMENT`) n'était consulté que par les enrichissements CVSS/SSVC. `_get_publique` et `_tenter_source` le consultent désormais : un GET après échéance lève `BudgetCollecteEpulse`, la source est comptée non tentée (`tentatives=0`, cause `budget`) et `degradation_reason` classe le run dégradé. Tests `tests/test_budget_collecte.py` rouges avant, verts après ; commit moteur `ed25238`.
- **Shadow : CIRCL opérateur et PoC (phase 3).** `fetch_circl_sightings` conserve désormais les CVE observées par une source d'exploitation opérateur (Shadowserver honeypot, catalogue CIRCL KEV) et les PoC ; `enrich_with_circl` pose deux marqueurs sur l'article ; `evaluer_score_fantome` compte l'exploitation confirmée à 6 et le PoC à 2, **sans toucher au score réel ni aux seuils**. Un billet Telegram compté « exploited » ne confirme rien ; les catalogues KEV tiers non plus. Tests `tests/test_shadow_circl.py` rouges avant, verts après ; commit moteur `27486ffc`.
- **Shadow : corroboration indépendante par famille d'éditeur (phase 3).** `FAMILLES_SOURCES` regroupe les publications d'un même éditeur (CISA, CERT-FR, Microsoft, Google, Cisco, Palo Alto Networks, Ransomware.live, CyberScoop, Help Net Security, Kaspersky, Fortinet) ; `apply_corroboration` compte les familles distinctes et non les flux pour `corroboration_independante` (les registres d'exploitation restent exclus). Le score réel, `corroborated` et les seuils ne changent pas. Test `test_les_publications_d_un_meme_editeur_ne_comptent_qu_une_famille` rouge avant, vert après ; commit moteur `1b74144`.
- **CI : jeton automatique `github.token` partout (audit r2, m-2).** Les trois occurrences `secrets.GITHUB_TOKEN` (`tests.yml`, `release.yml` ×2, dont `GH_TOKEN` de `publier`) sont remplacées par `github.token` ; les deux formes désignent le même jeton automatique du run (harmonisation de cohérence, pas correctif de sécurité). Nouveau test `tests/test_workflows_tokens.py` rouge avant, vert après ; workflows non exécutés sur GitHub.
- **Rappel d'expiration de l'exception OSV (audit r2, m-8).** Nouveau test `tests/test_osv_exception_expiration.py` : lit `osv-scanner.toml`, exige que l'exception `GHSA-rr9w-vmjp-9cg9` ne soit pas expirée et échoie dans 45 jours au plus, sinon la revue doit être refaite. La date `2027-01-31` reste inchangée ; le job OSV échouera de lui-même après expiration.
- **Pool API borné (phase 2).** `collecter_apis` lance les collecteurs configurés dans un `ThreadPoolExecutor` de **4 fils maximum**, `pool.map` conserve l'ordre de `COLLECTEURS` (dont dépend le représentant de `group_articles`) et chaque fil reçoit sa propre `thread_session()` (une session requests ne se partage pas). La frontière `_tenter_source` (exception → erreur de source) reste la même. Test `tests/test_api_pool.py` (barrière à deux fils, sessions distinctes, ordre des résultats) rouge avant, vert après ; commit moteur `b0ae6ab`.

### Tests

- 912 app tests: 886 passed and 26 skipped on Windows; 903 passed and 9 skipped under Linux. Moteur **568** tests : Windows 564 passed/4 skipped ; social **287** tests passés (CI du 29 décembre 2026). Rejeu local du 29 décembre 2026 : application 886 passed/26 skipped, moteur 564 passed/4 skipped ; smoke test de la wheel 1.0.1 réussi dans un venv propre.

## 1.0.0, 25 December 2026

Version unifiée du projet pour son transfert sur le nouveau compte GitHub privé. Elle rassemble l’ensemble des fonctionnalités et corrections livrées jusque-là, y compris les liens courts du 24 décembre et les alertes au format du modèle X. La numérotation antérieure est remplacée par ce seul numéro `1.0.0` ; le détail chronologique complet des anciennes versions est conservé dans [`docs/CHANGELOG-HISTORIQUE.md`](docs/CHANGELOG-HISTORIQUE.md).

### Fixed

- **Échappement HTML des titres du digest dans la page sociale (audit externe, B-3).** `corriger_titres_du_rapport` insère désormais `html.escape(candidat.titre)` avant de remplacer `CVE: ? ?` dans le rapport archivé ; un titre de flux hostile ne peut plus injecter de balises dans la page publiée. Test hostile `<img…onerror…>` ajouté ; social **167 tests** verts. La description du stockage des clés héritées et la documentation des destinations `is.gd`/TinyURL sont alignées. Les limites et constats non reproduits sont triés dans `docs/AUDIT-2026-12-25-E.md`.

- **Liens courts rétablis dans le mail de veille et les alertes (moteur `97fe939`).** Le mail quotidien composait son partage (`partage.json`, textes X/Bluesky et pied HTML/texte) avec l’URL sociale complète : `construire_partage` n’appelait jamais le raccourcisseur. Il utilise maintenant is.gd (ou le repli TinyURL), écrit l’URL courte dans `partage.json` et les intentions X/Bluesky/Telegram, donc les deux corps du mail. Le raccourcisseur des alertes, auparavant is.gd seul avec certains retours silencieux (statut non-200, lenteur, réponse inattendue), essaie successivement is.gd puis TinyURL via `_get_publique` HTTPS épinglé, timeout/lecture bornés (5 s par service, réponse ≤160 octets, motif de domaine strict), journalise chaque échec, refuse un lien non strictement plus court et mémorise le repli complet pour le processus afin que HTML, texte et JSON restent cohérents dans un même passage. Si les deux services échouent, l’URL complète reste utilisée pour ne jamais perdre l’alerte. Le correctif est inclus dans la version unifiée 1.0.0 ; le moteur totalise **537** tests (Windows 533 passed/4 skipped, Linux/WSL 535 passed/2 skipped).

### Security

- **Alertes Dependabot Pillow écartées avec justification après revue du 23 décembre.** Les trois alertes medium `GHSA-rr9w-vmjp-9cg9` / `CVE-2026-137940` (manifests `pyproject.toml`, `requirements.txt`, `requirements-ci.in`) sont clôturées `not_used`, commentaire daté de Hormerty. La faille exige `Pillow.ImageMath` sur une image mode-I contrôlée par un attaquant ; l'application importe uniquement `Image.new`, `ImageDraw`, `ImageFont` pour dessiner ses propres pages de rapport, n'importe ni n'appelle `ImageMath` et n'ouvre aucune image non fiable (les tests décodent uniquement leurs JPEG générés ; `tools/capture.py` est un outil développeur sur captures du projet). Aucun correctif publié au contrôle : PyPI et GitHub donnent Pillow **13.0.0** comme dernière version, la plage vulnérable est `<= 13.0.0` et `first_patched_version` vaut `null`. À revoir dès qu'une version corrigée sort ; aucune exception de licence ni faux correctif ajouté au lock.

### Changed

- **Alertes des canaux sociaux au format du modèle X de l’utilisateur (moteur `9682db4`, social `ce1aec4`).** Les messages chat Slack/Discord/Telegram commencent par `🚨 New Cybersecurity alerts`, affichent au plus trois lignes `- KEV CVE-…:` / `- CVE-…:` avec identifiant, mots-clés factuels du titre puis, seulement pour compléter, `known exploited`, la source et `score N` (sans gravité ni CVSS dans la ligne), ajoutent `+N more on the page` pour le surplus puis un unique `Details: https://…` court. Plus de bandeau français, d’horodatage ou de séparateur cadratin. Le même bandeau remplace `New alert:`/`New alerts (n):` dans le composeur X/Bluesky social (les lignes, le plafond et `+N more` existants restent). Orca IA utilise `🚨 New AI security alerts`, le même plafond et conserve une ligne finale explicite `Source: Orca AI Incident Archive (CC BY 4.0)`. Pin applicatif de cette version `9682db4e7ce674396953c3fd565e1031ebeb4f8d`, vendor **516248** octets SHA-256 `658cd01404de6d819878e650e179a967014ea0cf4af33d321b2d43695e4ae83c` ; tests moteur **537**, social **167**, application **892**.

- **CodeQL Action 4.39.7 (PR Dependabot #48).** Le commit Dependabot vérifié `17bfa244` met à jour `github/codeql-action/init` et `analyze` de 4.39.6 à 4.39.7, version qui corrige l'avis amont GHSA-r4rr-x8p7-qv2x. PR fusionnée par merge commit `7cf83159d437d3f70de22d8e337d93cf7e1845de` ; workflows `tests` et `CodeQL` de `main` verts après fusion. Aucun code métier ni version de l'application modifié à l'époque (sans modifier la version de l’application à l’époque).

### Tests

- 892 app tests: 866 passed and 26 skipped on Windows; 883 passed and 9 skipped under Linux. Mesures locales ; moteur 537 tests : Windows 533 passed/4 skipped, Linux/WSL 535 passed/2 skipped.
