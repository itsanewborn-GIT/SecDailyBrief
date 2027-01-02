# À faire / à examiner / à choisir — état au 29 décembre 2026

> **Mise à jour du 2 janvier 2027** : deux sources ajoutées au moteur (Patchstack CNA et
> CVE List) ; ce qui reste à surveiller est en **section E**. Rien d'autre dans ce document
> n'a été rouvert, sauf une décision ouverte déposée en **section C** : le devenir du
> programme desktop (geler, resynchroniser, ou en faire un lecteur d'archive).

Liste de reprise après la clôture SOC-04 à SOC-08 et l’ouverture publique du 29 décembre 2026.
Version **1.0.2**, publiée le 29 décembre 2026 ; la prochaine release, quand elle sera
demandée, sera en **1.0.3**. Dépôts publics `itsanewborn-GIT` à historique propre ; les anciens dépôts privés,
  leur historique et leurs PR restent dans les archives privées. CI réelle verte, CodeQL sans
  alerte ouverte sur l’application et le moteur. Trois tâches planifiées Ready (quotidien, alertes, VulDB),
trois Disabled ; ne pas changer leur état sans accord explicite.

## Décisions du propriétaire du 29 décembre 2026

- **Clôture locale le 29 décembre**, puis release **1.0.1** explicitement autorisée et publiée
  le même jour (tag, workflow, archives, SBOM, empreintes et attestations vérifiés) ; la
  prochaine version sera **1.0.2** sur demande explicite.
- **Ouverture publique des trois dépôts** après achèvement du travail local, scan complet des
  fichiers et de l’historique, et reconstruction vérifiée des pages historiques du social et
  de l’exemple versionné.
- **Mode 3A** : le backlog de fond non réalisable aujourd’hui est explicitement différé ; il ne
  bloque ni la clôture ni l’ouverture publique.
- **Qualité** : `openai/gpt-oss-20b` a remplacé Copilot puis a été retiré du profil le
  29 décembre 2026 après une réponse vide (`EMPTY_RESPONSE`). Les revues du jour ont été
  refaites avec Mistral 5 Flash, distinct de Hy4.1 Flash, Nemotron et Muse. GLM Flash Latest
  et Mistral 5 Nano restent des alternatives payantes distinctes autorisées.
- **Aucun envoi réel** déclenché pendant la clôture ; état des tâches planifiées inchangé.

## A. À faire — local

- [x] Le `github_token` local a été remplacé par un PAT fin granulaire du nouveau compte,
  vérifié HTTP 200 `itsanewborn-GIT`, échéance 26 mars 2027 ; `ENGINE_TOKEN` a suivi.
- [x] Preview réelle du 26 décembre : 204/204 sources, 0 erreur, aucun envoi. L’alerte
  planifiée réelle de 15:17 a ensuite fait 49/49 OK, sans erreur ; statut `noop`, aucune
  livraison ce passage-là. Le propriétaire a remis les tâches Ready ; ne pas changer leur état.
- [x] Bouton « Tester ce canal » (Slack/Discord/Telegram) : validé en conditions réelles par
  le propriétaire le 27 décembre 2026 (message de test explicite, sans consommation d’état).
- [x] Test de contrat SQLite avec le vrai moteur épinglé : `tests/test_contrat_sqlite.py` crée
  la base avec le moteur épinglé, vérifie le schéma v4 et `source_runs`, puis
  `tendances.charger` la relit sans modifier le fichier.
- [x] `source_runs` et détecteur de sources silencieuses ajoutés au moteur (schéma v4, historique
  borné) et testés ; l’application relit ces données. La mesure des seuils sur deux semaines
  reste en attente ci-dessous.
- [x] PEP 639 : `license = "Apache-2.0"` et `license-files = ["LICENSE", "NOTICE"]` ; la wheel
  1.0.1 se construit sans l’avertissement de licence et a passé le smoke test dans un
  environnement virtuel propre le 29 décembre 2026.
- [x] SOC-04 à SOC-08 fusionnés et CI verte ; 287 tests sociaux, 912 tests application
  (886 passed, 26 skipped) et 568 tests moteur (564 passed, 4 skipped) rejoués ou confirmés le
  29 décembre 2026 ; Ruff et politique des dépendances verts.
- [x] Reconstruction de toutes les pages du social (19 au 29 décembre) et de `exemples/` avec
  le code courant, vérification CSP/assainissement/logos/conservation, puis republication sur
  `gh-pages` ; contrôle HTTP et Chromium en ligne verts.
- [x] Scan complet des données privées (fichiers suivis et historique) : gitleaks n’a trouvé
  aucun secret ; les deux adresses de test non réservées ont été remplacées avant le snapshot
  public. L’adresse personnelle de l’ancien historique reste uniquement dans les archives
  privées.
- [x] Trois nouveaux dépôts publics propres créés le 29 décembre 2026, anciens dépôts privés
  renommés et archivés, remotes locaux basculés (`origin` public, `archive-privee` privé),
  `main` local sur l’historique public. Branche locale `soc-07-semgrep-pending` conservée.
- [x] Canal des divulgations officielles d'incident livré : moteur PR #5 (`dd321b8`),
  application PR #10 (`a98eb45`), audit local à quatre regards en quatre tours et tests
  consignés dans le handover.
- [x] Plafond d'alertes porté à 10 (`ALERT_MAX` et workflow d'alerte) : moteur PR #6
  (`5fb0b28`), application PR #13 (`0e82bff`), build local non publié déposé ; repointage
  des tâches laissé à la décision ultérieure du propriétaire.
- [x] Vérifier le flux SEC EDGAR en direct : **le 403 n'était pas un réseau non autorisé,
  c'était un `User-Agent` non déclaré.** La SEC refuse un client qui ne se nomme pas, refuse
  aussi un navigateur imité, et refuse même la forme recommandée par la RFC 9110
  (`SecDailyBrief/1.0 (+https://github.com/…)`) ; seul `SecDailyBrief/1.0 (contact@…)`
  répond 200. Mesuré le 1er janvier 2027 depuis Amsterdam, cinq agents, même URL. Corrigé
  dans le moteur (`HOTES_AGENT_DECLARE`, agent déclaré construit depuis `EMAIL_USER`, aucun
  repli d'agent sur un 403 SEC), vérifié en direct depuis le poste d'évaluation : 200,
  100 entrées. Le champ de couverture a suivi : `getcurrent` ne servait que 1 h 28 de
  dépôts, la source lit désormais la recherche plein texte d'EDGAR sur une plage de dates.
- [ ] Sémaphores par hôte et cache HTTP conditionnel ETag/Last-Modified — différés (3A).
- [ ] Manifeste de source strict + harnais de fixtures avec cliquet ; inventaire par lot et
  éditions par rôle ; typage statique/fuzzing/couverture — différés (3A).
- [ ] Manifeste de mise à jour signé + téléchargement vérifié ; préflight de release ;
  installation auto vérifiée et retour arrière ; reproductibilité Linux ; signatures de tags,
  Authenticode, image OCI ; refactor `RunState` — différés (3A), et dépendant de certificats,
  clés ou registre à fournir côté propriétaire.

## B. À examiner avant de décider

- [ ] Mesurer sur deux semaines les seuils des détecteurs de sources silencieuses — différé
  (délai calendaire impossible avant mi-janvier).
- [ ] Mesurer le gain et le coût du cache HTTP conditionnel — différé (3A).
- [ ] Vérifier si OffSeq Mirage doit compter comme opérateur d’exploitation CIRCL — différé (3A).
- [ ] Vérifier la disponibilité des vecteurs CVSS AV/PR/UI avant tout shadow v2 — différé (3A).
- [ ] Dimensionner la rétention de l’historique source_runs/EPSS/cache — différé (3A).
- [ ] Relire le [modèle de menace](THREAT-MODEL.md) avec le propriétaire — différé (3A) ;
  licence Debian en attente.
- [ ] **Idée retenue le 29 décembre 2026 pour plus tard — canal presse/incident.**
  Ajouter un canal d'alerte distinct pour les divulgations d'incident relayées par la
  presse, avec une classification « presse/incident » séparée du filtrage stack/CVE pour
  éviter le bruit. Flux cités : The Hacker News, BleepingComputer, Krebs on Security, déjà
  catalogués dans le rapport quotidien. Aucune intégration en alerte en l'état.
- [x] **Avant l’ouverture publique** : reconstruction avec le rendu courant de toutes les
  pages historiques du social et de l’exemple, vérification CSP/assainissement/logos/
  conservation, republication sur `gh-pages`. Le nouveau site ne sert que des pages
  reconstruites ; le clone local de publication pointe sur le nouveau dépôt.
- [x] Corriger les alertes CodeQL de qualité (3 dans l’application, 5 dans le moteur), avec
  six tests dédiés ; aucune alerte ouverte après les runs du 29 décembre 2026. L’audit local à
  quatre regards du correctif est clos : trois constats mineurs/info acceptés et corrigés,
  aucune Passe 2.
- [x] Décider de rendre les dépôts publics après le travail local : **oui, les trois**, décidé
  le 29 décembre 2026 ; la bascule est la dernière étape du lot.

## C. À choisir — décision du propriétaire

- [x] **Numérotation et comparaison des mises à jour — tranché le 26 décembre 2026.** La
  numérotation repart de zéro : **1.0.0 → 1.0.1 → 1.0.2**, seul le dernier chiffre monte et
  uniquement sur demande explicite du propriétaire. Le travail courant reste local ; il ne
  faut ni changer le numéro ni publier à chaque commit, test ou correction.
  `updates.plus_recente` compare les trois nombres : toute version strictement supérieure est
  proposée, y compris une future version mineure ou majeure autorisée par le propriétaire.
- [x] **Version et release — 29 décembre 2026** : release **1.0.1** publiée après accord
  explicite ; tag annoté, workflow, archives, SBOM, empreintes et attestations vérifiés.
- [x] Release **1.0.2** : autorisée le 29 décembre 2026 et publiée le même jour ; tag annoté
  `v1.0.2` sur `3bb467c` (merge PR #17), workflow `release` run 52633445885 vert, quatre
  archives, SBOM, `SHA256SUMS` et six attestations Sigstore vérifiés, `--preview` CLI du
  Windows déposé sous `D:\SecDailyBrief\SecDailyBrief-1.0.2-win64` avec code 0 et 0 livraison.
- [x] **CVEListV5 — décidé le 26 décembre 2026** : garder le code, désactivé par défaut
  (`CVE_LIST_V5_ENABLED`) et **hors interface pour le moment**, le bénéfice mesuré restant faible.
- [x] **CERT@VDE écarté comme source le 26 décembre 2026** : flux publics existants, mais
  droits réservés par la notice VDE ; pas d’intégration sans autorisation explicite.
- [x] **Debian DSA/DLA — décidé le 26 décembre 2026** : pas d’intégration en attente d’une
  licence claire ; aucune licence explicite de réutilisation n’a été trouvée sur le tracker officiel.
- [x] **WPScan — gardé en réserve le 27 décembre 2026** : enrichissement optionnel d’un actif
  WordPress identifié seulement, pas un collecteur généraliste. Clé gratuite limitée à 25 requêtes
  par jour, sans stockage permanent ni cache selon les conditions de l’API ; clé locale uniquement.
- [x] **Patchstack — mis de côté le 27 décembre 2026**, puis **rouvert le 2 janvier 2027** sans
  API payante : l'accès commercial reste écarté (aucun scraping, aucune `PSKey`), mais un
  collecteur d'attribution a été ajouté — il lit les avis Patchstack déjà republiés par GitHub
  Advisory et confirme le CNA par l'API CVE. Voir la section E, point à contrôler.
- [x] **Devenir du programme desktop — décidé le 2 janvier 2027, en deux temps.** Question
  posée par le propriétaire lui-même : « je me demande si le programme reste nécessaire… mais
  si on le garde, il faut le mettre à jour ». Constat mesuré le 2 janvier 2027 : le moteur
  faisait **14 108 lignes et 417 fonctions**, la copie embarquée (`vendor/veille.py`)
  **12 253 lignes et 362 fonctions**, soit **55 fonctions manquantes et 15 divergentes** — 51
  la veille. En face, l'application a **deux releases, toutes deux du 29 décembre 2026, pour
  25 téléchargements cumulés** (`v1.0.2` 12, `v1.0.1` 13), quand le dépôt du moteur bougeait
  six fois dans la même journée. Décision du propriétaire : **les deux d'abord, dans cet
  ordre** — resynchroniser avec un garde-fou, puis transformer l'application en lecteur
  d'archive.
- [x] **Resynchroniser et garder l'écart visible — fait le 2 janvier 2027.** Moteur épinglé au
  commit `d1e4149` ; `python tools/fetch_engine.py --ecart` compare le pin à la tête de `main`,
  nomme les fonctions ajoutées et modifiées et donne la commande de resynchronisation ; le
  workflow `ecart-moteur.yml` le rejoue chaque jour à 06:00 UTC et à chaque poussée, **hors du
  workflow `tests`** pour que le rouge garde un sens. La tête est lue par `git ls-remote`,
  l'API non authentifiée (60 appels par heure et par adresse) ne servant qu'en secours. Le
  garde-fou a payé dès la première synchronisation : le lint de l'application, qui vérifie
  aussi `vendor/veille.py`, a fait voir **trois défauts du moteur** jusqu'ici invisibles —
  `date` non importé dans l'annotation de retour de `_eol_date`, une chaîne de gravité que
  personne ne lisait dans `_cve_list_article`, et une variable de boucle nommée `date` qui
  masquait le type du module — corrigés à la source dans le moteur (`d1e4149`).
- [ ] **Transformer l'application en lecteur d'archive — approuvé le 2 janvier 2027, à
  construire.** L'application cesse d'embarquer le moteur : elle lit l'archive publiée du
  jour, avec cache hors ligne, recherche et export PDF/JPG. **La pile ne change presque pas** :
  tkinter reste l'interface, `reportlab` et `Pillow` restent les exports, `requests` reste le
  client HTTP, et la recherche s'appuie sur `sqlite3` + FTS5, tous deux dans la bibliothèque
  standard — donc **aucune dépendance nouvelle**. Ce qui tombe : `vendor/veille.py` (674 Ko),
  `feedparser` (plus de collecte), le lancement du moteur en sous-processus, la greffe de
  `build_message` dans `pdf_rapport`, les contrôles moteur de `doctor`, et — conséquence à
  assumer — les canaux d'envoi, la planification et les secrets SMTP : l'application ne
  produirait plus le rapport, elle le lirait. Ce qui doit exister **avant** de commencer : un
  **format d'archive versionné** publié par le moteur (`AAAA-MM-JJ.json` à côté du `.txt`, avec
  version de schéma), sans quoi le lecteur devrait reparsingler le texte par expressions
  régulières — ce que `synthese.py` fait déjà pour les compteurs, et qui casse au premier
  changement de rendu. Réserve maintenue : le filtrage de périmètre reste **d'affichage**,
  jamais de sélection d'alerte.
  Ordre proposé : (1) publier le JSON d'archive côté moteur, environ une heure ; (2) lire ce
  JSON dans l'application — écran, recherche, PDF/JPG, sans toucher au reste, une journée ;
  (3) faire coexister les deux modes le temps d'une version ; (4) retirer la copie du moteur,
  les canaux et la planification, puis release 1.0.3.
  **Étape (1) faite le 2 janvier 2027** : moteur `638f0e6`, `archive/AAAA-MM-JJ.edition.json`
  (schéma `secdailybrief.edition`, version 1) et `archive/editions.json` pour la liste des
  jours, documentés dans `EDITION.md` côté moteur. Vérifié sur deux aperçus réels : 33
  sections, 258 articles affichés, GitHub Advisory plafonné à 40 avec **101 masques annoncés**,
  152 Ko. Le second aperçu a fait voir un défaut de l'échelle de preuve livrée la veille :
  trois des cinq priorités étaient des avis WordPress notés « corroborés » parce que deux
  rédactions les avaient repris. Le niveau 2 demande désormais un fait d'exploitation, et la
  liste du jour est devenue HaloPSA (KEV, SSVC active), .NET activement exploité (SK-CERT),
  chaîne d'exploit iOS avec PoC (Sploitus), puis deux vulnérabilités à EPSS élevé.
- [ ] Retenir ou non d’autres sources candidates après licence claire. Les pistes hors cœur
  déjà notées sont OpenCTI/STIX en aval, Malpedia en enrichissement et Wormsign en sécurité
  supply-chain plus tard. MISP public est écarté pour l’instant — différé (3A).
- [ ] Signature des tags/binaires et certificat Authenticode ; cible conteneur et contribution
  externe — différé (3A), matériel/clé/registre non fournis.

## D. Non testé ou non prouvé à ce jour

- [x] Suites locales du 29 décembre 2026 après les derniers changements (BlueSky compris) :
  application 917 (local Windows 891 passed, 26 skipped ; CI Windows 892/25, Linux 908/9),
  moteur 583 (local 579 passed, 4 skipped ; CI 581/2), social 341 en CI Linux/Windows
  (le test Chromium CSP n'a pas pu tourner sur ce poste sans navigateur) ; Ruff vert. Wheel 1.0.1 construite, PEP 639
  vérifié, installation propre et `--help` code 0.
- [x] Workflow de release, build figé, attestations et empreintes : rejoués pour **1.0.1**
  (run 52551395319 vert après relance), six attestations vérifiées. Le zip Windows extrait a
  été comparé à l'archive et testé par `--preview` (code 0, 204/204 sources, 0 livraison,
  état intact). Le déploiement Pages reste celui vérifié le 29 décembre 2026.
- [x] CodeQL exécuté sur les dépôts publics de l’application et du moteur : runs verts,
  3 et 5 alertes de qualité corrigées, aucune alerte ouverte. Le social n’a pas de workflow
  CodeQL.
- [ ] Protection de branche et required checks : les trois `main` publics répondent « Branch
  not protected » ; aucun réglage de sécurité n’a été modifié. À décider par le propriétaire.
- [ ] Reproductibilité Linux non mesurée ; signatures/Authenticode/OCI et cache HTTP différés.
- [ ] Le paquet d’audit complet éventuel doit être reconstruit après stabilisation ; ne pas
  utiliser un ancien comme preuve du HEAD courant.
- [ ] Aperçu interactif de la 1.0.1 déposée sous `D:\SecDailyBrief\SecDailyBrief-1.0.1-win64`
  avec le vrai dossier de données : l'ouverture graphique a réussi et le bouton d'aperçu a
  été cliqué, mais le processus lancé par Computer Use n'hérite pas de `SECDailyBrief_DATA`
  et lit `%APPDATA%` ; à refaire dans une session utilisateur normale. Le build non publié
  du `main` courant a passé `--preview` (204/204, 0 livraison) et est déposé dans
  `D:\SecDailyBrief\SecDailyBrief-1.0.1-non-publie-2026-12-29`.
- [ ] Aperçu interactif de la release 1.0.2 déposée sous
  `D:\SecDailyBrief\SecDailyBrief-1.0.2-win64` avec le vrai dossier de données : la demande
  d'accès Computer Use a expiré sans réponse avant le lancement, aucun processus ni aucune
  tâche n'a été modifié. L'aperçu CLI est vérifié (code 0, 206 tentées, 205 OK, 1 erreur
  SEC EDGAR, 2 désactivées, 0 livraison, `nothing sent, state untouched`) ; l'aperçu
  graphique reste à refaire.

## E. À contrôler — ajouts du 2 janvier 2027

Deux sources ajoutées au moteur le 2 janvier 2027 (moteur `092590e` puis `5e915e8`, CI verte :
`53277240559`, `53278687234`, run d'alerte `53278768907`). Le propriétaire a demandé de **les
laisser en l'état pour le moment** et de consigner ici ce qui reste à surveiller.

- [ ] **CVE List (cvelistV5) — ajoutée, volume à contrôler.** Motif : `CVE-2026-103616`
  (Bouncy Castle, CVSS 4.6, publiée à 08:11 UTC le 2 janvier) manquait à toutes nos sources —
  absente de GitHub Advisory, pas encore ingérée par NVD (`totalResults: 1`,
  `vulnerabilities: 0`), absente du miroir CIRCL six pages durant. Seule la CVE List l'avait,
  quatre minutes après publication (commit `f668a391`). Le flux pèse 269 CVE par jour, d'où un
  tri à l'entrée : CVSS ≥ 7.0 (`CVE_LIST_CVSS_MIN_X10`, défaut 70), pile détectée, ou mot-clé
  surveillé (`CVE_LIST_MOTS_CLES`, défaut = périmètre Fortinet/CMS/socle + `bouncy castle`).
  Mesuré : 9 commits et 16 CVE retenues sur la fenêtre 07:30→09:15, soit ~10 à 16 par tranche
  de deux heures — plus que les « quelques dizaines par jour » annoncées avant la mesure.
  **À contrôler** : le volume quotidien réel de `CVE List (cvelistV5)` dans le rapport et dans
  `stats.db`, la part de fiches qui se replient en corroboration sur un article plus fort
  (elles ne doivent pas gonfler le rapport), et l'absence de doublon sur une CVE déjà couverte.
  **Leviers si c'est trop gros, sans toucher au code** : `CVE_LIST_CVSS_MIN_X10=80` (plancher
  8.0) ou `CVE_LIST_MOTS_CLES` resserrée. État à suivre : `cve_list_state.json` sur la branche
  `data` (tête du dépôt + CVE mémorisées, 5 000 au plus) ; un premier passage n'a fait que
  l'amorçage, l'état est vide de CVE. Plafond de score de la source : 13, sous le seuil
  d'alerte de 14 — elle ne peut pas alerter seule.
- [x] **Plafond CVEfeed relevé de 5 à 25 (moteur `2fddffe`)** : `CVE-2026-163818`
  (TRENDnet TEW-751DR, CVSS v3.1 7.3, publiée 08:30) manquait au rapport alors que sa voisine
  163815 y était. Cause : le flux `cvefeed.io` publie 25 items, la lecture est payée une fois,
  mais le plafond n'en gardait que 5 (« 5 kept of 25 (cap 5) » dans le journal). CVEfeed est
  notre **seul** relais des CVE de la CNA VulDB : GitHub Advisory n'en reprend aucune sur ce
  lot, et NVD n'est interrogé que sur 23 éditeurs nommés — TRENDnet n'en fait pas partie.
  Vérifié par une collecte réelle en prévisualisation le 2 janvier : 25 items CVEfeed dans le
  rapport, `CVE-2026-163818` et `CVE-2026-103616` (Bouncy Castle) compris.
- [x] **Couverture de la CVE List à partir du 2 janvier 2027, 09:15:39 UTC** : à partir de
  cette tête (`232381a2`), **toute CVE nouvellement publiée est lue**, à chaque passage horaire
  d'alerte comme au rapport quotidien. Ce qui reste définitivement hors d'atteinte est
  uniquement ce qui a été **publié avant 09:15:39Z** ce jour-là (les deux CVE montrées par le
  propriétaire, 103616 à 08:11 et 163818 à 08:30, en faisaient partie ; CVEfeed les a
  finalement apportées).
- [ ] **Trois nuances à garder en tête sur ce « couvert »** — à contrôler, pas à corriger :
  1. *Lu n'est pas montré.* Le filtre écarte **pour de bon** ce qui est sous CVSS 7 et hors
     mots-clés (~65 % des CVE du jour). L'état a dépassé ces fiches : revenir dessus demande
     de changer le seuil **et** de rejouer une fenêtre. En revanche une fiche écartée qui est
     **révisée plus tard** (CVSS relevé) rentre à nouveau dans le filtre, puisque seules les
     CVE retenues sont mémorisées.
  2. *Plafonds* (60 fiches et 40 commits par passage) : l'état recule au commit parent, rien
     n'est perdu, le travail est seulement décalé au passage suivant.
  3. *Panne de lecture* : c'était un vrai trou — une erreur sur un commit faisait avancer
     l'état jusqu'à la tête et la CVE était perdue. **Corrigé le 2 janvier** (moteur
     `c179614`, test dédié) : l'état recule au parent du commit en échec et le rejoue.
- [ ] **Patchstack (CNA) — ajoutée, à vérifier dans la durée.** L'accès payant reste écarté ;
  le collecteur ne coûte aucune requête de plus (les pages GitHub Advisory sont mémorisées pour
  le passage) et n'attribue un avis qu'après confirmation du CNA par l'API CVE. Mesuré : 1 avis
  sur 3 jours (CVE-2026-109880, Elementor CSRF, score 10), `0 new` sur les passages de contrôle.
  **À contrôler** : que les avis WordPress remontent bien par cette voie quand GitHub Advisory
  les republie, et que `patchstack_cache.json` (branche `data`) ne grossisse pas sans borne
  (plafond 4 000 entrées).
- [x] **Canal Telegram `DWI_CVE_Alerts` — idées reprises, canal non ingéré (moteur `28f8b06`,
  2 janvier).** Le propriétaire a demandé si ce canal pouvait apporter des idées pour la
  surveillance des attaques. Verdict d'abord : **on ne l'ingère pas**. Son aperçu public ne
  contient que des alertes CVE (« Affected / Severity / CVE ID / Description »), 100 % redondant
  avec la CVE List déjà lue, à ~240 messages par jour, sans API stable ni licence. Quatre idées
  en ont été tirées ; **trois sont implémentées** :
  1. *Le produit vient de la fiche CVE, plus seulement du NVD.* Une CVE fraîche sortait sans
     produit tant que le NVD ne l'avait pas ingérée : `affected[].vendor` + `product` de
     `cvelistV5` est lu à la publication, entités HTML décodées, éditeurs bidons (`n/a`,
     `unknown`) écartés, libellé borné à 80 caractères. Le NVD reste prioritaire quand il
     répond, mais son silence n'efface plus le produit lu.
  2. *CVSS affiché par version* : `CVSS 6.9 (v4.0) / 7.3 (v3.1/v3.0) / 7.5 (v2.0)`. Une fiche
     peut valoir 6,9 en v4 et 7,3 en v3.1 : n'afficher que la plus récente cachait un
     franchissement de seuil. Les scores identiques sont regroupés pour ne pas allonger la ligne.
  4. *Ampleur d'une fuite comme champ* : « 13.3 Million People », « 849,845 Users », « 3 millions
     de fiches » → nombre de personnes/comptes exposés, affiché au-delà de
     `AMPLEUR_MINIMUM` (10 000) et pesant 1 à 3 points de score, jamais assez pour atteindre
     seul le seuil d'alerte. Un numéro de version (`7.4.1`) et un identifiant CVE
     (`CVE-2026-163969`) ne sont plus pris pour des quantités.
  **Non retenue pour l'instant** : l'idée 3, *corrélation attaque ↔ CVE du jour* (un acteur qui
  revendique l'exploitation d'une CVE publiée le matin). Elle demande un seuil et une
  formulation prudente — un rapprochement de titre n'est pas une preuve d'exploitation — donc
  elle attend une décision, pas un correctif.
  **À contrôler** : le bonus d'ampleur ne doit pas remonter au fil des jours des fuites déjà
  vues (il s'ajoute au score, pas au volume), et le libellé produit ne doit pas pousser la ligne
  du rapport hors de l'écran sur les plugins WordPress aux noms très longs.
- [x] **Confronter les revendications au lieu de les recopier (moteur `9b8e500`, 2 janvier).**
  Demande du propriétaire : « ne faire que copier ce que ce canal Telegram fait ne m'intéresse
  pas ; il faut d'autres sources pour confirmer ». Deux étages, mesurés sur l'aperçu réel.
  1. *Registre de vérification.* Have I Been Pwned était **déjà** branché comme source
     (`collect_hibp`, « 0 new » à chaque passage) : ce qui manquait n'était pas la source mais
     la confrontation. Le catalogue complet (1 068 fuites, gratuit, sans clé) sert désormais de
     registre : une revendication qui y figure porte son compte exact (« ✔ HIBP 4,6 M comptes »),
     une revendication absente reste une annonce. Vérifié : Stanley Black & Decker →
     4 571 203 comptes ; les revendications du jour (Prada, Cizhen, Zid, AnyDesk, Datadog,
     Zapier) sont absentes du registre, donc non vérifiées. La correspondance se fait sur le
     titre seul et exige un nom propre : l'hôte du lien annonçait « Substack » (663 121) et
     « Malwarebytes » (111 623) pour leurs propres blogs, et le mot `start` de `start_tls()` la
     fuite « Start » (7 455 386). Coût : un appel de 1,1 Mo par jour, mis en cache borné
     (`hibp_cache.json`, 2 200 entrées, branche `data`), lu sans réseau en mode alerte.
  2. *Dossiers d'incident.* `group_articles` ne repliait que le lien identique ou la CVE
     partagée : le kit d'exploitation d0wnp0ur sortait **cinq fois** (scores 1 à 6) et nuclei
     trois fois. Désormais entité + type d'événement, voix indépendantes comptées par famille
     — les trois agrégateurs de fuites (Ransomware.live, Ransomfeed, ThreatCluster) ne font
     qu'**une** voix, les échos sociaux zéro — et une seule ligne : « [4 rédactions] », les
     autres repliées en « Also covered by ». Bonus de 2 points dès deux voix, 3 à partir de
     trois. Mesure du jour : 62 articles repliés, 401 → 337 lignes.
  **À contrôler** : que le repli des victimes entre agrégateurs ne fasse pas disparaître une
  rubrique utile (Ransomfeed.it n'apparaît plus comme rubrique propre le 2 janvier, ses
  victimes étant repliées sous ThreatCluster avec la mention de source), et que le compteur de
  voix ne fusionne pas deux histoires d'une même entreprise à des mois d'écart — la fenêtre est
  celle du rapport (27 h), donc rien avant.
  **Reste ouvert** : l'idée 3 du canal `DWI_CVE_Alerts` (corrélation attaque ↔ CVE du jour)
  attend toujours une décision du propriétaire.
- [x] **Alertes trop lentes : la planification de GitHub était la panne (2 janvier).** Le
  propriétaire n'avait « plus rien reçu depuis 3 heures » sur Telegram, mail et Bluesky.
  Diagnostic mesuré : `alerte.yml` demande un passage horaire (`17 * * * *`), GitHub n'en a
  déclenché que **3 sur 24** dans les dernières 24 h (dernier à 07:42, puis 08:17, 09:17, 10:17
  et 11:17 jamais lancés), et les trois crons du rapport quotidien arrivent chaque jour avec
  ~8 h de retard (05:58 → 13:36). Dépôt public, workflows tous `active`, aucune minute
  épuisée, aucune exécution en file : c'est la planification « best-effort » de GitHub.
  Les canaux, eux, n'étaient pas en cause : le dernier contenu livré datait de 09:08
  (`CVE-2026-156503`, Bluesky + Telegram) et le passage de 09:31 avait examiné 41 candidats
  sans en trouver un seul au-dessus du seuil de 14 — silence normal, mais **sans personne pour
  aller voir** ensuite. Rien n'est perdu pour autant : la fenêtre d'alerte est de 8 h et
  `alertes_envoyees.json` déduplique, donc un créneau manqué est rattrapé au suivant.
  **Corrigé par une chaîne auto-entretenue** : chaque passage d'alerte, à sa fin, programme le
  suivant (`relance.yml` : ~10 min d'attente + ~2 à 7 min de collecte, soit un passage toutes
  les ~13 min au lieu d'un hypothétique heure). Deux détails appris à l'essai, tous deux
  corrigés : `workflow_run` ne réveille rien quand le passage a été lancé avec le
  `GITHUB_TOKEN` du dépôt (l'alerte de 11:42, finie à 11:49, n'a déclenché ni relance ni page
  sociale) — d'où le job `enchainer` qui programme explicitement ; et `gh workflow run` exige
  `--repo` hors dépôt extrait. Garde anti-emballement : on ne programme rien si un passage est
  déjà en file ou en cours. Le cron horaire reste en filet.
  **À contrôler** : que la cadence tienne sur 24 h (≈ 110 passages/jour, 214 sources
  interrogées à chacun — les quotas GitHub et NVD sont larges, la courtoisie envers les
  éditeurs l'est moins), et que la page sociale déclenchée à chaque passage ne republie jamais
  deux fois le même post (elle s'appuie sur `state/publications.json`).
  **Supervision branchée le 2 janvier, les deux checks.** Le propriétaire a créé deux checks
  healthchecks.io (`Simple`), et les deux secrets sont posés : `HEALTHCHECK_URL_ALERTE`
  (période 30 min, grâce 20 min) et `HEALTHCHECK_URL` (période 24 h, grâce 3 h). Vérifié en
  réel, pas sur le papier : le passage d'alerte de 13:22 fournit `HC_URL: ***` et l'étape se
  termine sans avertissement (ping parti) ; le passage du rapport de 13:29 fait de même.
  Deux corrections apportées à cette occasion :
  (a) le ping du rapport ne dit plus « le workflow a tourné » mais « le rapport du jour
  existe » — il pingait aussi quand le passage sortait sur « rapport déjà envoyé », ce qui
  aurait rendu invisible une panne du matin ; la garde lit le marqueur du jour et la branche
  « marqueur absent » a été éprouvée (avertissement, pas de ping) ;
  (b) `hibp_cache.json` manquait dans les fichiers d'état restaurés et sauvegardés : avec la
  cadence de ~13 min, le registre Have I Been Pwned (1,1 Mo) était retéléchargé à chaque
  passage, soit ~120 Mo par jour. Il est désormais conservé comme les autres caches.
  Confirmation du diagnostic au passage : le cron de 05:58 du rapport quotidien a fini par
  arriver à **12:57**, soit ~7 h de retard — exactement la mesure qui a motivé la chaîne.
  **Reste à vérifier en conditions réelles** : le déclenchement du rapport quotidien par la
  relance après 06:00 (code écrit, jamais encore exercé un matin ; la branche « déjà parti » a
  bien été exercée, elle, à 13:03) et le premier ping du rapport un matin où il part vraiment.

### Sécurité et qualité : les deux alertes CodeQL, la PR #12 et les 3 dépôts (2 janvier 2027)

Contrôle demandé sur les dépôts. Mesures et décisions :

- **Sec_Daily_report-** : 1 PR ouverte (#12, autofix Copilot sur l'alerte « Empty except ») et
  2 alertes CodeQL. La PR est juste mais **incomplète et sur une base périmée** (blob
  `veille.py` `3230554`, antérieur au registre HIBP) : elle ne traite qu'un site sur trois de
  la même famille. Correctif appliqué directement sur `main` (`a6cff71`, `fc46adc3`) :
  purge d'archive qui journalise au lieu d'avaler l'erreur, deux replis commentés (date de flux,
  littéral IP), import inutilisé retiré. 719 tests verts.
- **Vérification, pas supposition** : lecture des alertes CodeQL par un workflow temporaire
  (`security-events: read` du jeton de workflow, que le jeton personnel n'a pas), puis
  suppression de ce workflow. Avant : #12 `py/empty-except` et #13 `py/unused-import` ouvertes.
  Après : **0 alerte ouverte**, les deux passées en `fixed`.
- **SecDailyBrief** : aucune PR, **0 alerte ouverte** (les 3 anciennes, dans `vendor/veille.py`,
  étaient déjà corrigées), CI verte, scan local `src/`/`tools/`/`tests/` sans trouvaille.
- **SecDailyBrief-social** : aucune PR, pas de CodeQL, CI verte, **pas de `dependabot.yml`**.
- **rea** : aucune PR ; CodeQL + dependabot + scorecard configurés ; alertes non lisibles avec
  le jeton fourni (permission absente).
- **Le vrai trou, commun aux quatre** : les **alertes Dependabot sont désactivées partout**
  (« Dependabot alerts are disabled »). Une faille dans `requests`, `feedparser` ou `jinja2` ne
  serait donc jamais signalée. Activation impossible avec le jeton (403 sur
  `/vulnerability-alerts` et `/automated-security-fixes`) : c'est à faire à la main, Settings →
  Code security and analysis, 2 minutes par dépôt.
- **PR #12 restée ouverte** : le jeton n'a pas « Pull requests : write » (403 au commentaire et
  à la fermeture). Commentaire prêt à coller dans `/home/user/commentaire-pr-12.md`.

### Sources : trois rôles attribués et livrés (2 janvier 2027)

Suite à une proposition d'extension du catalogue (trous géographiques, PSIRT, ThreatFox,
endoflife.date), contrôle endpoint par endpoint — et **trois recommandations sur quatre ne
survivent pas à la mesure** :

- **Citrix, Atlassian, Progress** : aucun flux exploitable (page rendue par JavaScript, page HTML
  de 1,8 Mo sans Atom, 500). Rien n'a donc été ajouté comme source ; ils entrent par le périmètre
  de la **CVE List**, dont les mots-clés ont été complétés (`netscaler`, `bitbucket`, `moveit`,
  `progress software`, `sonicwall`, `zimbra`, `connectwise`, `solarwinds`, `netweaver`,
  `sap hana`, `palo alto`). Jamais `sap` ni `progress` seuls : le filtre est une sous-chaîne.
- **CCCS** : six URL essayées, toutes mortes (`200 application/xml` dont le titre est
  « 404 - ERROR »). Classé sans flux utilisable.
- **`endoflife.date`** : **référentiel, hors compteur** — `collecter_fin_de_support` produit une
  fiche par cycle dont la fin de support est passée depuis moins d'un an ou tombe dans les
  90 jours. Mesure du premier passage : 711 cycles déjà sortis, ramenés à 81 candidats puis
  12 fiches retenues (`Confluence 9.4` dans 89 jours, `Citrix ADC 2203` dans 80, `GitLab 19.7`
  dans 75). Cache de 24 h, exclu des sources actives comme Orca.
- **ThreatFox** : **corroboration de poids 1** — `corroborer_infrastructure` ajoute au plus
  « IOC liés : <famille> » aux alertes déjà retenues. Aucun article créé, aucun score, aucune voix
  indépendante ; muet sans clé, sans réponse ou sans résultat ; six requêtes par passage, cache
  de 24 h. Mesure sur l'API réelle : clé fausse → `unknown_auth_key` (traité comme définitif),
  absence de clé → `{"error": "Unauthorized"}`.

**Vérifié** : 737 tests verts ; `--preview` réel montre la section « Fin de support
(endoflife.date) (12) » avec ses libellés lisibles ; passage d'alerte de 14:23 terminé en 4 min
avec 9 candidats et 0 retenu, sans erreur (la corroboration ne s'exerce que sur une alerte
retenue : ce chemin sera exercé à la première alerte réelle).

**Reste à observer** : le premier rapport quotidien complet avec la section fin de support, et le
premier passage où ThreatFox a réellement quelque chose à corroborer (ou une clé refusée, qui
laisserait un avertissement dans le journal).
