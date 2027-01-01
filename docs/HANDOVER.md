# Handover — SecDailyBrief, 30 décembre 2026

Document de reprise courant. Les journaux d’audits, l’ancien handover chronologique et les
changements antérieurs à la 1.0.1 ont été archivés hors du dépôt actif. Ce qui reste ici est ce
qui sert à maintenir, vérifier ou faire évoluer le produit.

## Contrôle des notifications GitHub — règle permanente demandée par le propriétaire

Après **chaque changement** (commit, push, PR, réglage), contrôler les notifications GitHub des trois dépôts et les conclusions des workflows, pas seulement le retour de la commande. `gh api 'notifications?all=false&per_page=50'` liste les non-lues ; `gh run list --repo …` confirme l’état courant. Ne pas marquer une notification comme lue avant d’avoir vérifié que le problème est résolu. Les anciennes notifications CI du 26 décembre ont été marquées lues après confirmation des runs verts. Les alertes Dependabot sont désactivées sur les trois dépôts (API 403 « Dependabot alerts are disabled ») ; les mises à jour Dependabot fonctionnent via la configuration. Signaler un éventuel échec ou une notification non traitée au propriétaire dans la réponse. Ne pas modifier les réglages de sécurité GitHub sans autorisation.

## État actif

- Compte GitHub : **`itsanewborn-GIT`**. Trois dépôts **privés jusqu’à la clôture locale du
  29 décembre 2026**, puis **publics** après le scan complet des secrets et la reconstruction
  des pages ; branche par défaut `main` :
  [SecDailyBrief](https://github.com/itsanewborn-GIT/SecDailyBrief),
  [Sec_Daily_report-](https://github.com/itsanewborn-GIT/Sec_Daily_report-) et
  [SecDailyBrief-social](https://github.com/itsanewborn-GIT/SecDailyBrief-social).
- **Release publique 1.0.2 publiée le 29 décembre 2026** :
  <https://github.com/itsanewborn-GIT/SecDailyBrief/releases/tag/v1.0.2>. Le tag annoté
  `v1.0.2` pointe le merge de la PR #17, `3bb467ce2f5b8d0c4cd83fb52d56eb76d397019a` ; le
  workflow `release` run **52633445885** est vert (`revue`, `windows`, `linux`, `sbom`,
  `publier`). La release est publiée le **29 décembre 2026 à 23:09:14 UTC**, non brouillon
  et non préversion. Quatre archives, le SBOM CycloneDX et `SHA256SUMS` sont attachés ; les
  six attestations Sigstore ont été vérifiées. Détail dans la section « Release 1.0.2 ».
- **Release publique précédente 1.0.1 publiée le 29 décembre 2026** :
  <https://github.com/itsanewborn-GIT/SecDailyBrief/releases/tag/v1.0.1>. Le tag annoté
  `v1.0.1` pointe le commit applicatif `5533e4756b6681a13d16000f28e116f0b2b7037b` ; le
  workflow `release` run **52551395319** a d'abord échoué sur `linux` (réponse 504 de
  l'API GitHub pendant la vérification d'origine du moteur), puis la relance des jobs en
  échec a été verte : `revue`, `sbom`, `windows`, `linux`, `publier`. La release est
  publiée le **29 décembre 2026 à 15:26:53 UTC**, non brouillon et non préversion.
  Quatre archives, le SBOM CycloneDX et `SHA256SUMS` sont attachés ; les six attestations
  Sigstore sont vérifiées. Le tag local `v1.0.0` reste l’objet
  `c7a71236620364a5aa230df8fc1043c43e322f86`, sur
  `b9312ab456811e2be4bc8baaf84da4e24fadc92b`.
- Version locale : **1.0.2**, publiée. La numérotation repart de zéro et suit **1.0.0 → 1.0.1 → 1.0.2**, puis le même incrément du dernier chiffre ; seul le dernier chiffre monte, **uniquement à la demande explicite du propriétaire**. La prochaine version est donc **1.0.3** quand elle sera demandée. Le travail local ordinaire ne change pas la version et ne crée pas de release. `updates.plus_recente` compare les trois nombres sans restriction de lignée ; toute version strictement supérieure est proposée.
- Code de référence : application publique `main` **`4f3753a`** (PR #19, ré-épinglage sur le
  moteur qui déclare le DOCTYPE ; changements dans `Unreleased`), moteur public `main`
  **`215e0be`** (PR #7, DOCTYPE et contrôle vnu optionnel ; l’application épingle ce commit
  dans `vendor/engine.json`, `vendor/veille.py` 564 335 octets, SHA-256
  `1f45c5a6000b2a53fe32917cce10aaf957d08ecae1cc396ce8d2be10ae4eb28d`), social public
  `main` **`309a99a`** (PR #4, publication des pages seules ; 357 tests).
- État des tâches vérifié le 30 décembre 2026 vers 09 h 20 : SecDailyBrief, SecDailyBrief-Alerte
  et SecDailyBrief-VulDB sont **Ready** et pointent toutes vers la release publiée
  `D:\SecDailyBrief\SecDailyBrief-1.0.2-win64\SecDailyBrief.exe`. Le propriétaire a ouvert
  l’application 1.0.2 le matin ; l’assistant n’a pas modifié les actions des tâches. Les
  builds précédents restent déposés à côté.
  La nouvelle tâche `SecDailyBrief-social-Pages` (page HTML seule, toutes les 5 minutes) est
  **Ready** ; elle appelle `outils\tache_pages.cmd` sans charger `env.cmd`.
  SecDailyBrief-AuditInputs-Sync, SecDailyBrief-social-Alerte et SecDailyBrief-social-Jour
  restent **Disabled**. La configuration de `D:\SecDailyBrief-data` a été modifiée par le
  propriétaire après son test : `alertes_immediates=true`, `alerte_mail=true`,
  `alerte_discord=true`, `alerte_telegram=true`, `alerte_bluesky=true`. Les livraisons
  réelles du 30 décembre par e-mail, Discord, Telegram et BlueSky sont journalisées
  (`delivered`, entrées de 01:20 et 06:18). Ne pas changer les états sans accord explicite
  du propriétaire.
- Les données utilisateur restent dans `D:\SecDailyBrief-data`, hors Git. Ne pas les modifier
  depuis les tests ni les inclure dans un paquet.

## Pages Sociales, liens d'alertes et tâche de page seule (30 décembre 2026)

- **Symptôme et réparation immédiate.** Le lien
  `social/2026-12-30.html#alerte-CVE-2026-60004` répondait 404 : la page du 30 n'avait pas été
  publiée, les deux tâches Social historiques étant **Disabled** depuis le 25 décembre. La page
  du 30 et l'index ont été reconstruits depuis les alertes réellement livrées puis publiés sur
  `gh-pages` (commit `bbbd60c`, 7 alertes), sans post Social et sans toucher
  `state/publications.json`. Après une nouvelle alerte livrée à 08:21, le nouveau mode a
  republié la page (`gh-pages` `2a4fcde`) avec les 8 alertes du jour et l'index 19→30.
- **Mode page seule.** Social PR #4, fusion `309a99a` (commits `c399bd1`, `6779575`,
  `edf65e4`, `65a403d`, `b397280`). La commande
  `python -m secdailybrief_social pages` régénère la page du jour et l'index puis les pousse
  sur `gh-pages` ; elle ne charge pas `env.cmd`, n'appelle aucun client de réseau social et
  n'écrit pas `state/publications.json`. Elle valide les noms de dates de l'index, préserve une
  page complète quand le rapport devient illisible tout en poursuivant l'index et la
  publication, reconnaît les pages d'alerte de l'ancien format, reprend un commit local après
  un échec de push, avance par fast-forward un clone seulement en retard et recalcule l'index
  avec les pages distantes.
- **Tâche planifiée.** `SecDailyBrief-social-Pages` est **Ready** et exécute
  `cmd.exe /c call "D:\Security Code GitHub\SecDailyBrief-social\outils\tache_pages.cmd"` toutes
  les 5 minutes (premier déclencheur le 30 décembre 2026 à 09:25, `StartWhenAvailable`, limite
  de 10 minutes, instances ignorées). L'essai manuel a rendu le code 0 et le journal
  `state\tache-pages.log` indique « Page GitHub Pages : rien de neuf ». Les tâches
  `SecDailyBrief-social-Alerte` et `SecDailyBrief-social-Jour` restent **Disabled** ; les trois
  tâches de l'application sont inchangées et `SecDailyBrief-Alerte` reste active. Les canaux
  `alertes_immediates=true`, `alerte_mail=true`, `alerte_discord=true`,
  `alerte_telegram=true` et `alerte_bluesky=true` restent actifs : les posts automatiques de
  l'application sont conservés.
- **Vérifications et revue.** Suite Social **357 passed**, Ruff, `git diff --check`, gitleaks
  sans secret. CI de la PR #4 et CI post-fusion de `main` vertes. Quatre passes locales à
  quatre regards (runs `2026-12-30-social-pages-seules`,
  `2026-12-30-social-pages-seules-corrections`, `2026-12-30-social-pages-seules-final` et
  `2026-12-30-social-pages-seules-controle`), aucun `critical` ni `vulnerability_candidate`.
  Les constats majeurs corrigés avant fusion sont : commit local jamais repoussé après un échec
  de push, page complète rétrogradée quand le rapport devenait illisible, et page d'alerte
  héritée confondue avec une page complète. Le détail et les décisions sont dans
  `docs/AUDIT-LOCAL-JOURNAL.md`, section 15. Aucune release applicative n'a été créée.

## BlueSky, hashtag et règle de dépôt (29 décembre 2026)

- **Hashtag.** Moteur PR #1 (`0dad1a8`, merge `67f6952`) et Social PR #2 (`48b9d45`, merge
  `6d79e18`) : en-tête `🚨 New #Cybersecurity alerts`, sans ligne finale. Les textes
  « Partager sur » X/Bluesky/Telegram du mail sont recomposés sur le même gabarit ; Discord
  reste sans préremplissage (logo retiré ensuite, voir ci-dessous) ; Orca garde
  `AI security alert`. CI moteur 566 tests
  (564/2 en CI Linux), Social 341 tests Linux et Windows, Ruff vert. Ce correctif de texte
  n'a pas déclenché de nouvelle surface et n'a pas fait l'objet d'un run à quatre regards.
- **BlueSky — application et moteur.** L'application a un canal `alerte_bluesky` (identifiant
  et mot de passe d'application dans le magasin secret, case, test, neuf langues). Le moteur
  a un type de cible `bluesky` : session AT Protocol sur `https://bsky.social`, clé TID
  déterministe, `getRecord` puis `putRecord`, 300 unités conservatrices / 3 000 octets,
  échec certain en file, incertain non rejoué, identifiant et mot de passe absents des
  journaux et de la file. L'application est ré-épinglée sur `327d5da`, puis sur `f03a004`
  après le retrait du logo Discord.
- **Test BlueSky.** Le propriétaire a validé le 29 décembre 2026 en conditions réelles le
  bouton **Tester Bluesky** (`Tester Bluesky` OK). Le mot de passe d'application a été créé
  via le chemin corrigé : **Paramètres → Confidentialité et sécurité → Mots de passe
  d'application → Ajouter un mot de passe d'application**. Aucun mot de passe n'est présent
  dans les dépôts. Le propriétaire a ensuite activé les alertes immédiates et le canal
  BlueSky dans l'application ; Social reste désactivé.
- **Logo Discord retiré.** Le propriétaire a décidé le 29 décembre 2026 de ne plus utiliser
  le logo Discord : le pied « Partager sur » affiche un simple lien texte `Discord` vers
  `https://discord.com/app`, sans image. Les logos X, Bluesky et Telegram restent. Social
  retire `discord.png` de sa liste blanche d'images et de sa CSP ; le fichier reste sur
  `gh-pages` pour les anciens mails et pages déjà publiés, qui n'ont pas été régénérés.
  Détail et conditions de marque :
  [LOGOS.md](https://github.com/itsanewborn-GIT/SecDailyBrief-social/blob/main/docs/LOGOS.md)
  du dépôt Social. Décision de prudence, pas une conclusion juridique.
- **Audits.** Runs `2026-12-29-engine-bluesky-alertes` (`67f6952..9d13248`, 3 constats :
  Logique 1, Qualité 1, Adversaire 1) et `2026-12-29-app-bluesky-alertes`
  (`21a3abc..6801bc5`, 5 constats : Qualité 2, Adversaire 3). Sécurité 0, Logique applicative
  0, aucun `critical`/`major`/`vulnerability_candidate`, pas de Passe 2. Corrections moteur
  `2ef6991` (PR #3, merge `327d5da`) et applicatives `b4cfdc4` ; décisions dans les deux
  `decision-lead.md`. **Écart de porte** : la PR moteur #2 avait été fusionnée avant l'audit ;
  à ne pas répéter. Après corrections : moteur **583 tests** (local 579/4, CI 581/2), app
  **917 tests** (local 891/26, CI Windows 892/25, Linux 908/9), Social 341. Ruff vert.
- **Décisions BlueSky.** L'identifiant fourni est `@curiosuscurans.bsky.social` ; aucun mot
  de passe n'a été lu, demandé ni enregistré. Le 29 décembre, le propriétaire a confirmé la
  mémorisation de l'état Social courant : `alertes_vues` passe de **686 à 845** clés
  (159 ajoutées, dont 76 CVE), **0 nouvelle alerte restante**, 139 entrées `journees`
  toujours `publie`, aucun réseau appelé. Sauvegarde antérieure :
  `.tmp/social-bootstrap-2026-12-29/publications.json.avant-amorcage-20261229T181843Z.bak`.
  Il reste à saisir le mot de passe d'application dans l'application et à choisir UN SEUL
  émetteur actif pour éviter les doublons (Social ou application). Les tâches Social restent
  Disabled et aucun envoi n'a été fait par nos soins.
- **Règle de dépôt (demande du 29 décembre 2026).** Toute version publiée ou pré-release est
  déposée décompressée dans `D:\SecDailyBrief\<dossier-au-nom-distinct>`, puis on ouvre le
  programme, on lance un aperçu (dernière page) et on lit le journal. Toute version non
  publiée ou en attente y est aussi déposée avec un nom distinct. Inscrit dans `AGENTS.md`,
  `docs/RELEASE.md` et ici.
- **Dépôts effectués.** 1.0.1 déplacé dans `D:\SecDailyBrief\SecDailyBrief-1.0.1-win64`
  (ouverture graphique réussie ; le clic « Voir un aperçu » n'a rien affiché car le processus
  CUA n'hérite pas de `SECDailyBrief_DATA` et lit `%APPDATA%`). Build local non publié du
  `main` `13a56a2` déposé dans
  `D:\SecDailyBrief\SecDailyBrief-1.0.1-non-publie-2026-12-29` ; son `--preview` a rendu
  mode `preview`, 204/204 sources, 0 erreur, 0 livraison, journal
  `nothing sent, state untouched`. Un second build local non publié, du `main` `7c5d34a`
  (guide Bluesky corrigé, Discord en texte), est déposé dans
  `D:\SecDailyBrief\SecDailyBrief-1.0.1-non-publie-2026-12-29-sans-logo-discord` ; son
  `--preview` a rendu le même bilan 204/204, 0 erreur, 0 livraison, et son `preview.html`
  contient trois images, aucun `discord.png` et le lien texte « Partager sur Discord ».
  **Non vérifié** : l'aperçu interactif de la 1.0.1 avec le vrai dossier de données
  (variable utilisateur non héritée par CUA) ; à refaire dans une session utilisateur normale.

## Divulgations officielles d'incident (29 décembre 2026)

- **Défaut observé.** Le billet Google du 29 décembre 2026 (Gemini 4 Hydrogen/Carbon,
  « Unauthorized exfiltration from a testing environment ») était dans le flux Google mais
  n'a déclenché aucune alerte : Google Security Blog n'était pas lu en mode alerte, et le
  même lien arrivé par Ransomware.live (score 4) l'emportait sur la copie Google (score 5)
  dans le dédoublonnage par lien du rapport quotidien.
- **Canal livré (choix du propriétaire : option 2).** Moteur PR #5, merge `dd321b8`
  (branche `divulgations-incidents-officiels`, commits `8614a23`, `86b4e6d`, `c83a47d`,
  `28895e1`, `1e6db41`) ; application PR #10, merge `a98eb45`, ré-épinglée sur `dd321b8`.
  En mode alerte, le moteur lit en plus Google Security Blog, Microsoft Security, AWS
  Security Blog, Apple Security Research, OpenAI News et le flux Atom `getcurrent` des 8-K
  de la SEC (count 100), filtré côté moteur sur `item 1.05`, `items 1.05`,
  `material cybersecurity incident`. Seules les divulgations d'incident reconnues sont
  gardées ; les titres de conseil ou de formation sont écartés et les négations EDGAR
  ignorées. `incident_officiel` fait passer le seuil et trie la divulgation avant
  `ALERT_MAX` ; en mode alerte la copie officielle est conservée sur un doublon de lien (le
  quotidien garde son ordre) et le drapeau survit aux fusions par lien et par CVE. Les
  compteurs passent à 208 sources (191 flux et 17 API), 206 tentées, 201 par défaut.
- **Audit local à quatre regards.** Quatre runs validés (Sécurité Nemotron 3.5 Super VL,
  Logique Hy4.1 Flash, Qualité Mistral 5 Flash, Adversaire Muse Ember 1.1 ; lead DeepSeek) :
  - `2026-12-29-engine-incidents-officiels` (`f03a004..8614a23`) : 8 constats (Sécurité 1,
    Logique 2, Qualité 2, Adversaire 3), dont 3 majeurs : filtre EDGAR nu `1.05`, perte des
    divulgations par la troncature `ALERT_MAX`, copie officielle écartée par le
    dédoublonnage. SEC-01 (`vulnerability_candidate`) refusée comme vulnérabilité : le
    contournement du seuil est la fonctionnalité demandée ; refus confirmé en Passe 2.
  - `2026-12-29-engine-incidents-officiels-passe2` (`8614a23..86b4e6d`) : 8 constats
    (Sécurité 1, Logique 1, Qualité 3, Adversaire 3), mineurs ; les majeurs précédents sont
    confirmés corrigés.
  - `2026-12-29-engine-incidents-officiels-final` (`86b4e6d..c83a47d`) : 8 constats
    (Sécurité 0, Logique 3, Qualité 2, Adversaire 3), dont 1 majeur de faux négatif
    (« We have identified… », adjectif intercalé) ; corrigé.
  - `2026-12-29-engine-incidents-officiels-cloture` (`c83a47d..28895e1`) : 7 constats
    (Sécurité 0, Logique 2, Qualité 2, Adversaire 3), tous mineurs ; corrigés dans
    `1e6db41`. Le dernier commit n'a pas refait de run complet ; ses correctifs sont des
    mineurs tranchés par le lead et couverts par les tests.
  Une preuve de Qualité inexacte a été corrigée par son auteur après rejet du validateur ;
  un champ `$schema` en trop a été retiré par l'auteur du rapport Sécurité. Aucun modèle
  n'a été retiré.
- **Hausse du plafond (29 décembre 2026).** Sur demande du propriétaire, `ALERT_MAX` passe
  de 5 à 10 par défaut et `.github/workflows/alerte.yml` passe à 10. Le même plafond borne
  les alertes ordinaires et Orca ; les divulgations officielles restent prioritaires, dix
  d'entre elles peuvent remplir un passage et le reste attend le suivant. Run
  `2026-12-29-engine-alert-max-dix` (`dd321b8..d543df2`) : 2 constats mineurs (Logique 1,
  Qualité 1) sur un test du défaut sensible aux surcharges d'environnement, corrigés par
  `ea1d52e` (sous-processus isolé, couvre aussi `ALERT_MAX` et `ALERTE_MAX`) ; Sécurité 0,
  Adversaire 0. Moteur PR #6, merge `5fb0b28` ; application PR #13, merge `0e82bff`.
- **Contrôles.** Moteur : **591 passed, 4 skipped**, Ruff `F,E9,B` vert ; CI `Vérifier` et
  CodeQL verts sur `ea1d52e` puis sur le merge `5fb0b28` de `main` ; 0 alerte Code Scanning
  ouverte. Application : **892 passed, 26 skipped**, Ruff vert, `relire_tests.py
  --exceptions` 101 acceptés / 0 nouveau, `bump_version.py --check` cohérent ; CI tests,
  secrets, dépendances et CodeQL verts sur la PR #13. `gitleaks` n'a trouvé aucun secret
  sur les plages de commits ajoutées ; le scan des lignes ajoutées (e-mails, IPv4, chemins
  utilisateur, jetons) n'a rien trouvé. Sonde en direct en lecture seule sur le flux Google
  le 29 décembre 2026 : 1 article collecté, `Unauthorized exfiltration from a testing
  environment` marqué `incident_officiel`, score 5, retenu par `preselect` puis
  `choose_alerts` ; aucun envoi déclenché.
- **Build local non publié (29 décembre 2026).** Construit depuis `main` application
  `0e82bff` (moteur `5fb0b28`) et déposé, extrait de `SecDailyBrief-1.0.1-win64.zip`, dans
  `D:\SecDailyBrief\SecDailyBrief-1.0.1-non-publie-2026-12-29-divulgations-incident` :
  1 578 fichiers, 0 absent, 0 écart avec la sortie de build. `SecDailyBrief.exe` :
  7 454 593 octets, SHA-256
  `07feba270fdec2046c0fa7a0e190a1867668fe8f48103c671a99c0bb591e759d` ; archive SHA-256
  `911d5091b0f8a92174ec4cd837aaa24b2874af01b7040d3acd9dc3d8772af3d2` ; moteur embarqué
  SHA-256 `9d4a3f9081d500bf7539eef24598edea3749731f97f8f68104b3ff86fe6cc33a`, `ALERT_MAX`
  vérifié à 10. Aucun tag, aucune release GitHub, version locale toujours 1.0.1.
  `--preview` CLI avec `SECDailyBrief_DATA=D:\SecDailyBrief-data` : code 0, mode
  `preview`, 206 tentées, 205 ok, 1 erreur (SEC EDGAR bloqué), 2 désactivées,
  `deliveries: []` ; journal `Preview ... written, nothing sent, state untouched`. Environ
  122,7 s. L'ouverture graphique via CUA a réussi ; le clic « Voir un aperçu » n'a pas
  déclenché d'aperçu visible (le processus lancé par CUA n'hérite pas de
  `SECDailyBrief_DATA`) : aperçu interactif non vérifié, comme pour les builds
  précédents. **Attention :** l'ouverture graphique de ce build a déclenché sa migration
  automatique des trois tâches Ready vers le nouvel exécutable (XML modifiés à
  21:49:56–57). Elles ont aussitôt été rétablies vers le premier build
  `...-non-publie-2026-12-29`, le propriétaire ayant dit décider du repointage plus tard.
  Ne pas ouvrir ce build comme application principale tant que ce choix n'est pas fait.
- **Limites retenues.** Détection par mots-clés : des formulations rares peuvent échapper
  et un faux positif résiduel reste possible ; EDGAR est une source réglementaire, tout
  déposant 8-K qui déclare l'Item 1.05 est traité comme source officielle (périmètre
  demandé), pas un blog d'éditeur ; Anthropic n'a pas de RSS officiel. Le canal
  est prioritaire avant `ALERT_MAX` (défaut 10) : dix divulgations officielles ou plus dans
  un même passage peuvent occuper les dix places d'alerte.
- **SEC EDGAR : le 403 est corrigé, pas contourné.** Le refus venait d'un `User-Agent` non
  déclaré, pas du réseau d'évaluation : `SecDailyBrief/1.0 (contact@…)` répond 200 là où le
  défaut de `requests`, un navigateur imité et l'agent portant l'URL du projet répondent 403
  (mesure du 1er janvier 2027). Le moteur ne déclare cet agent qu'aux hôtes `sec.gov`, le
  contact vient de `EMAIL_USER` (aucune adresse dans un fichier suivi) et aucun second agent
  n'est tenté sur un 403. La source a quitté `RSS_SOURCES` : `getcurrent` ne servait que
  1 h 28 de dépôts, le collecteur `collect_edgar_item_105` lit la recherche plein texte sur
  une plage de dates (`EDGAR_DAYS`, 7 jours) et retient un dépôt sur son champ `items`, si
  bien qu'un Item 1.05 déposé un dimanche apparaît au passage du lundi.

## Garde-fou de migration des tâches planifiées (29 décembre 2026)

- **Défaut observé.** Ouvrir le build local non publié `...divulgations-incident` a une
  seconde fois repointé automatiquement les trois tâches Ready vers son exécutable
  (dernier constat vers 22 h 24). Le propriétaire avait pourtant indiqué qu’il déciderait
  du repointage plus tard. L’ancien `_migrer_taches` appelait `_programmer`, qui réécrivait
  la planification de toute tâche dont la commande différait.
- **Comportement livré (PR #15, merge `4ff43b5`).** Sans question, l’application ne migre
  plus que les tâches legacy (interpréteur console Windows `python.exe`,
  `pythonN.exe`, `pythonN.N.exe`, ou jeton `--moteur`) et celles dont l’exécutable a
  réellement disparu. Tout autre exécutable valide déclenche un dialogue de confirmation
  dans les neuf langues, listant l’ancien chemin, le nouveau et les tâches concernées ;
  un refus ne change rien. L’acceptation relit chaque tâche juste avant de la modifier et
  ne migre que celles annoncées ; une tâche modifiée ou disparue entre-temps est ignorée
  et journalisée. Aucune tâche absente n’est créée, `_programmer` n’est plus appelé et les
  tâches d’édition orphelines ne sont plus supprimées au démarrage. Le remplacement ne
  touche que `Command`/`Arguments` du XML Windows (exactement une action `Exec`) ou
  l’`ExecStart` de l’unité systemd (exactement un `ExecStart`), en conservant déclencheurs
  et timer. Une erreur de statut d’exécutable (permission, E/S) reste « incertain » et
  demande confirmation, et une commande résolue par `PATH` n’est plus vue comme disparue.
  En cas d’échec de `daemon-reload`, l’ancien contenu systemd est restauré puis rechargé ;
  le message distingue l’échec du rechargement, de la restauration et du rechargement de
  la version restaurée.
- **Audit local v2.** Quatre regards (Sécurité Nemotron 3.5 Super VL, Logique Hy4.1 Flash,
  Qualité Mistral 5 Flash, Adversaire Muse Ember 1.1 ; lead DeepSeek) :
  - `2026-12-29-app-garde-taches` (`4bf3ea2..7b7b716`) : 7 constats (Sécurité 0, Logique 2,
    Qualité 2, Adversaire 3), dont 1 majeur QUA-001-GT (une erreur d’état assimilée à une
    disparition). Rapports validés, corrigé dans `3923a6a`.
  - `2026-12-29-app-garde-taches-passe2` (`7b7b716..3923a6a`) : 7 constats (Sécurité 0,
    Logique 2, Qualité 2, Adversaire 3), le majeur confirmé corrigé ; trois défauts mineurs
    réels corrigés dans `c1cc142` (exception du premier `daemon-reload`, erreur d’écriture
    masquée, chiffres Unicode dans le nom d’interpréteur). Décisions du lead :
    LOG-1167-GT2 refusé comme défaut fonctionnel (la reconnaissance des noms console
    `.exe` est fondée sur la forme de la commande, pas sur la plateforme ; la phrase de
    baseline était imprécise), ADV-02-GT2 accepté autrement (relecture juste avant
    l’écriture ; les API du planificateur n’offrent pas de comparaison-échange atomique,
    la fenêtre étroite résiduelle est documentée).
  - `2026-12-29-app-garde-taches-final` (`3923a6a..c1cc142`) : Sécurité et Adversaire sans
    constat ; 2 constats mineurs de test, même cause (assertion « refus » déjà contenue
    dans « rechargement refuse »), corrigés dans `24fc8ac` par un marqueur distinct.
    Les quatre rapports de ce contrôle final sont valides.
- **Contrôles.** Application : **915 passed, 26 skipped** sur `24fc8ac` (chemin temporaire
  sans la lettre `x`), Ruff vert, `relire_tests.py --exceptions` 103/103 et 0 nouveau,
  `bump_version.py --check` cohérent (1.0.1), gitleaks sur les quatre commits sans
  secret. PR #15 : tests Windows/Linux, dépendances, secrets et CodeQL verts ; après
  fusion, runs `tests` `52624850299` et `CodeQL` `52624850258` verts sur `4ff43b5`,
  0 alerte Code Scanning ouverte. Non vérifié : planificateurs Windows/Linux réels,
  boîte Tk réelle, scénarios réels de permission et de `daemon-reload` en erreur ; aucun
  test ni contrôle existant n’a été supprimé ou assoupli.
- **Build local non publié (29 décembre 2026).** Construit depuis `main` `4ff43b5`
  (moteur `5fb0b28`) et déposé dans
  `D:\SecDailyBrief\SecDailyBrief-1.0.1-non-publie-2026-12-29-divulgations-incident-garde-taches` :
  1 578 fichiers, 0 absent, 0 en plus, 0 écart avec la sortie de build.
  `SecDailyBrief.exe` : 7 461 475 octets, SHA-256
  `2cd842517bf303941c3bbf12266cb8e80b83acf8f01f778668e16ddbcda3157a` ; archive `win64`
  SHA-256 `8f49e9eb3506c74c718dc9cc06aa72c5e627c1dfd4d952db31ff62e664b94f68` ;
  moteur embarqué SHA-256 `9d4a3f9081d500bf7539eef24598edea3749731f97f8f68104b3ff86fe6cc33a`,
  version 1.0.1.0. Ce build local n’a créé aucun tag ni release ; depuis, la release 1.0.2
  a été publiée (voir la section « Release 1.0.2 »).
  `--preview` CLI avec `SECDailyBrief_DATA=D:\SecDailyBrief-data` : code 0, mode
  `preview`, raison `preview_written`, 206 sources tentées, 205 OK, 1 erreur (SEC EDGAR
  403 connu), 2 désactivées, 0 livraison, durée 163,2 s ; journal
  `Preview: ... written, nothing sent, state untouched`. L’interface graphique n’a pas
  été ouverte pour ce build : elle demanderait confirmation puisque les tâches pointent
  vers un autre exécutable valide, et aucune réponse n’a été donnée. Le repointage des
  tâches reste une décision du propriétaire.

## Release 1.0.2 — publication et vérification (29 décembre 2026)

- **Accord et publication.** Le propriétaire a explicitement autorisé la publication en
  1.0.2 le 29 décembre 2026. La PR #17 a été fusionnée par merge commit
  `3bb467ce2f5b8d0c4cd83fb52d56eb76d397019a` ; le tag annoté `v1.0.2` a été posé via
  `tools/etiqueter.py` avec l’arbre relu `5ec7710ca52fbfd933b0d54f8d14ec1531000f8d`, le
  commit relu `a5033b58e0bfe5a364d6124bd9299dc7e0fa0952`, `revue: aller` et le verdict des
  quatre regards (Sécurité Nemotron 3.5 Super VL, Logique Hy4.1 Flash, Qualité Mistral 5
  Flash, Adversaire Muse Ember 1.1 ; arbitrage lead DeepSeek). Le workflow `release` run
  **52633445885** est vert sur `revue`, `windows`, `linux`, `sbom` et `publier` ; la release
  GitHub est publiée le 29 décembre 2026 à 23:09:14 UTC, non brouillon et non préversion.
  CI de `main` sur le merge : `tests` run **52633386851** et `CodeQL` run **52633386755**
  verts ; 0 alerte Code Scanning ouverte sur l’application et le moteur ; notifications
  contrôlées, aucune non lue.
- **Audit de release.** Run `2026-12-29-release-1.0.2-app` (`5533e47..271f3d3`) : six
  constats validés (Sécurité 0, Logique 2, Qualité 2, Adversaire 2), aucun `critical` ni
  `major`. ADV-01-R102, qui redemandait une confirmation pour les tâches legacy, a été
  refusé : ce comportement est exactement la spécification validée par le propriétaire,
  testée et déjà documentée. Les cinq constats documentaires (annonce de publication
  prématurée, backlog encore en 1.0.1, total de tests du handover) ont été corrigés dans
  `a5033b5`. Contrôle final `2026-12-29-release-1.0.2-final` (`271f3d3..a5033b5`) :
  **0 constat** dans les quatre rapports validés. Décisions dans
  `.tmp/audit-lab/v2-runs/2026-12-29-release-1.0.2-app/decision-lead.md`.
- **Contrôles du candidat.** Application locale : **941 tests, 915 passed / 26 skipped**
  (chemin temporaire sans `x`) ; CI PR #17 : Windows **916/25**, Linux **932/9** ; tests
  documentaires 10 passed ; Ruff vert ; cliquet 103/103 ; `bump_version.py --check`
  cohérent 1.0.2 ; `fetch_engine.py --verify` et `--reseau` OK pour `5fb0b28` ; wheel 1.0.2
  installée dans un venv propre (import 1.0.2, `--help` code 0) ; `gitleaks` sans secret.
  `audit_sortie.py` et `--reseau` lus : aucune contradiction documentation/code ; les
  entrées répétées sont des reprises réseau ou des erreurs historiques, SEC EDGAR 403 est
  connu, sept sources sans nouvel article dépassent 45 jours et deux sources sont muettes
  avec le réseau (EDGAR, Fortinet Threat Research) ; ces points préexistaient au lot et ne
  bloquent pas la release, limites consignées.
- **Actifs vérifiés.** Les empreintes de `SHA256SUMS` et les six attestations Sigstore sont
  conformes. Empreintes publiées : `win64.zip` `6bb2de318cedfeeec502bcb9e18bd9fd56b629f6ec3eb3b1f0359ee2e9fe68e7`
  (26 329 634 octets), `win64-portable.zip`
  `970ef3e654f768e036c27b3b44f09430645ed94b84637c30a459411188519123` (26 329 738),
  `linux-x86_64.tar.gz` `c34c5ba2900b3b0c53a49255e4fa7f5f9dbd8c18b6114c00c30f0e12f5880fb6`
  (26 170 269), `linux-x86_64-portable.tar.gz`
  `823f94ca6eb80c04358b7eb5ce0b557d1c799d420865481503ceb134d6a19a24` (26 170 534),
  `SecDailyBrief-1.0.2.cdx.json` `39ec83ab18746baad7ba69f8e69670911209981c7f1eca8c36385ed94da3ce27`,
  `SHA256SUMS` `660258fd694649f5efc549b69f64c062d6ae8ddc7870d08e54c84282461ddddb`.
- **Dépôt et test local.** Archive Windows normale extraite dans
  `D:\SecDailyBrief\SecDailyBrief-1.0.2-win64` : **1 626 fichiers, 0 absent, 0 en plus,
  0 différent** du ZIP. `SecDailyBrief.exe` : 7 454 447 octets, SHA-256
  `68fad52d945b6007d5fc8e9ff898f6b88557113acc3b555bb4b039d09ca12d59`, version 1.0.2.0 ;
  moteur embarqué SHA-256
  `9d4a3f9081d500bf7539eef24598edea3749731f97f8f68104b3ff86fe6cc33a`. `--preview` CLI
  avec `SECDailyBrief_DATA=D:\SecDailyBrief-data` : code 0, `mode=preview`,
  `status=preview`, `reason=preview_written`, 206 tentées, 205 OK, 1 erreur (SEC EDGAR
  403 connu), 2 désactivées, 0 livraison, durée 202,1 s ; journal
  `Preview: ... written, nothing sent, state untouched`. Les actifs téléchargés dans
  `.tmp/release-verification/1.0.2/downloads` ont été supprimés après comparaison ;
  attestations et rapport de vérification conservés dans le dossier de vérification.
- **Limite restante.** L’ouverture graphique de 1.0.2 et son aperçu depuis l’interface n’ont
  pas été vérifiés : la demande d’accès Computer Use a expiré sans réponse avant le
  lancement. Aucun processus n’a été laissé ouvert et aucune tâche n’a été modifiée. À
  refaire dans une session utilisateur normale ; le CLI est vérifié. Les envois réels,
  planificateurs réels et la restauration systemd réelle restent hors de ce test.

## DOCTYPE HTML et contrôle vnu optionnel (30 décembre 2026)

- **Origine et portée.** Après l’essai du Nu Html Checker (`validator/validator`, version
  26.12.22, licence MIT) sur les rapports réels, le propriétaire a autorisé seulement
  l’ajout du `DOCTYPE` manquant et un contrôle vnu optionnel en CI. vnu n’est pas une source
  de veille, ne corrobore aucune CVE et n’est pas compté dans les sources. Les deux deltas
  ont été relus par les quatre regards (Sécurité Nemotron 3.5 Super VL, Logique Hy4.1 Flash,
  Qualité Mistral 5 Flash, Adversaire Muse Ember 1.1 ; lead DeepSeek).
- **Moteur (PR #7, merge `215e0be`).** `render_html()` commence désormais par
  `<!DOCTYPE html>` ; test de non-régression dans `tests/test_veille.py`. Le workflow
  **manuel** `vnu.yml` (`workflow_dispatch` seulement, sans secret, hors CI bloquante)
  télécharge `vnu.linux.zip` 26.12.22 depuis `validator/validator`, vérifie son empreinte
  SHA-256 `3b43462f997404c67e1d8f2f0c7e86029fbe7bed9c065f35617237165b25f6e8` et exécute
  `tests/test_vnu_html.py` avec `VNU_BIN` ; sans `VNU_BIN`, ce test est simplement ignoré.
  Le run manuel **52698346440** est vert sur Linux (téléchargement, empreinte et validation).
  Essai local Windows 26.12.22 : le test passe avec `VNU_BIN`; avant correction, les deux
  rapports réels ne produisaient qu’une erreur, l’absence de DOCTYPE.
- **Application (PR #19, merge `4f3753a`).** Moteur ré-épinglé `215e0be` : `vendor/veille.py`
  564 335 octets, SHA-256
  `1f45c5a6000b2a53fe32917cce10aaf957d08ecae1cc396ce8d2be10ae4eb28d` ; `fetch_engine.py
  --verify` et `--reseau` OK. Test de compatibilité dans `tests/test_engine_compat.py` rouge
  sur l’ancien moteur, vert après le repin. README pointe le nouveau moteur ; le
  `CHANGELOG` place les deux changements dans `Unreleased` et la version publiée reste
  **1.0.2**. Aucun tag ni release 1.0.3.
- **Audits et contrôles.** Run moteur `2026-12-30-engine-doctype-vnu`
  (`5fb0b28..ee4b192`) : **0 constat** dans les quatre rapports validés. Run application
  `2026-12-30-app-doctype-vnu` (`f7ffb4f..90aebb0`) : **0 constat** dans les quatre rapports
  validés. Moteur : 592 passed / 5 skipped (le 5e est le test vnu optionnel), `_check_veille.py`
  OK, `Vérifier` run 52698318461 et CodeQL run 52698318510 verts sur `215e0be`. Application :
  942 tests (local Windows 916 passed/26 skipped ; CI PR #19 Windows 917/25, Linux 933/9) ;
  tests documentaires 10 passed ; Ruff vert ; cliquet 103/103 ; version 1.0.2 cohérente ;
  gitleaks sans secret. CI post-fusion de `main` (`4f3753a`) : `tests` run 52699732823 et
  CodeQL run 52699732836 verts ; 0 alerte Code Scanning sur les deux dépôts. Le contrôle vnu
  reste volontairement optionnel et manuel ; il ne bloque aucune PR.

## Release 1.0.1 — archive téléchargée, extraite et testée (29 décembre 2026)

- **Procédure demandée par le propriétaire** : après publication, télécharger l'archive dans
  le dossier dédié de vérification, extraire le zip, supprimer le zip et ne conserver que le
  dossier de l'application fonctionnelle. Le dossier retenu pour 1.0.1 est
  `D:\SecDailyBrief\SecDailyBrief-1.0.1-win64` (déplacé le 29 décembre dans le dossier
  racine des versions). Les archives téléchargées dans
  `.tmp\finalisation-2026-12-29\release-1.0.1-assets` ont été supprimées après les contrôles.
- **Identité de l'archive** : `SecDailyBrief-1.0.1-win64.zip` (SHA-256
  `4d28b9af213ca59349a4a671f2f61e51a2931f89a7e92081c9507d8a22f3e445`) comparé au dossier
  extrait : **1 626 fichiers, 0 absent, 0 écart**. `SecDailyBrief.exe` :
  7 432 644 octets, SHA-256
  `70c6398b585b06ad50f8176da1cb087b253a1a1fdd9f4cb4dcd79ac972968fd4`.
- **Test fonctionnel** : `SecDailyBrief.exe --preview` depuis le dossier extrait, avec
  `SECDailyBrief_DATA=D:\SecDailyBrief-data`. `dernier_run.json` : mode `preview`, statut
  `preview`, raison `preview_written`, code 0, début 16:00:35 UTC, fin 16:03:29 UTC,
  **204 sources tentées, 204 réussies, 0 erreur**, 0 livraison. Le journal confirme
  `Preview: ... written, nothing sent, state untouched`. Quelques `RemoteDisconnected` sur
  des flux ont été suivis de reprises automatiques ; aucune erreur finale. Le rapport
  local est `.tmp\release-verification\verification-1.0.1.md`.
- **Limites du test** : l'envoi SMTP réel, les canaux Discord/Telegram/Slack et l'interface
  graphique n'ont pas été exercés. Le test prouve que le binaire publié démarre, collecte,
  enrichit et écrit le rapport sans envoyer en mode aperçu.

## Ouverture publique et historique propre (29 décembre 2026)

- **Décision du propriétaire** : ne pas réécrire l’historique existant. Les trois dépôts
  historiques, qui contenaient une adresse personnelle dans les métadonnées de commits de
  fusion, sont renommés en archives privées : `itsanewborn-GIT/SecDailyBrief-archive-2026-12-29`,
  `itsanewborn-GIT/Sec_Daily_report--archive-2026-12-29` et
  `itsanewborn-GIT/SecDailyBrief-social-archive-2026-12-29`, puis archivés. Leurs PR et leur
  historique restent privés.
- **Nouveaux dépôts publics propres** aux noms définitifs `itsanewborn-GIT/SecDailyBrief`,
  `itsanewborn-GIT/Sec_Daily_report-` et `itsanewborn-GIT/SecDailyBrief-social`, branche par
  défaut `main`. Chaque historique public commence par un commit racine créé à partir de
  l’état final du 29 décembre 2026, avec l’identité GitHub noreply
  `320090015+itsanewborn-GIT@users.noreply.github.com` ; aucun ancien commit, tag, release ou
  PR n’y est publié.
- **Ré-épinglage du moteur.** Le moteur public a été ouvert le premier ; l’application a été
  d’abord épinglée sur son commit racine `57c40ca` à l’ouverture, puis sur
  `d171eef51f3ae939d1b66f1d8f6ffe4481f3c5db` après la correction des alertes CodeQL et
  l’audit à quatre regards, par
  `tools/fetch_engine.py --sha d171eef51f3ae939d1b66f1d8f6ffe4481f3c5db`.
  `vendor/veille.py` fait désormais 543 515 octets (SHA-256
  `20e268a748d747e990bc0b289b39d99b68ca777f82ad3283ce0442cf227d3d59`) ; le lien `SOURCES.md`
  du README suit. Aucun ancien commit n’est publié pour autant.
- **Scan avant ouverture** : gitleaks 8.30.1 a scanné l’historique complet des trois dépôts
  historiques (358, 468 et 54 commits) sans trouver de secret. Le scan des fichiers suivis a
  trouvé aucun chemin utilisateur, aucune adresse IP privée et, hors contacts publics ou
  domaines réservés, deux adresses de test non réservées : l’une dans un test de l’application,
  l’autre dans le README du moteur. Elles ont été remplacées avant le snapshot public par une
  adresse factice assemblée dans le test et par un domaine réservé dans le README. Aucune
  adresse personnelle n’existe dans les nouveaux dépôts.
- **Pages sociales et exemple.** Les pages du 19 au 29 décembre et l’exemple versionné
  `exemples/2026-12-19/` ont été reconstruits avec le code courant et publiés sur la branche
  `gh-pages` du dépôt public de l’application. Les rapports sources du 20 au 22 décembre ne
  sont plus dans l’archive de rétention : les cartes et le rapport complet ont été relus dans
  les pages publiées d’origine, puis le rendu refait par le générateur courant. Les liens de
  l’ancien compte pointent vers les nouveaux dépôts. Conservation : le texte visible du 22
  est identique ; le 19, le 20 et le 21 ne diffèrent que par le bloc « Immediate alerts today »
  vide ajouté par le code courant ; le 24 et le 25 conservent la même section d’alertes et le
  même rapport, avec le lien vers le jour suivant dans la bannière d’archive. La page du 23
  remplace l’ancien rapport « LOCAL PREVIEW — NOTHING SENT » (750 items) par le rapport
  réellement envoyé (801 items), cohérent avec sa partie compacte.
- **Publication Pages vérifiée.** `gh-pages` est au commit `85d58b9` ; la construction Pages
  est verte (run 52527432589) et le site est `built`. Les 11 pages, l’index, les quatre logos
  et `logos/sources.json` répondent HTTP 200 ; la page du 29 téléchargée est identique octet
  pour octet au rendu local. Chromium a chargé les 12 documents en ligne, bloqué scripts et
  gestionnaires inline, et chargé les logos autorisés (la page du 19 n’a pas d’image de logo,
  les pages du 20 au 29 en ont 3 ou 4). Le clone local `SecDailyBrief-pages` pointe sur le
  nouveau dépôt public.
- **État local.** Dans les trois clones, `origin` pointe sur le nouveau dépôt public et le
  remote `archive-privee` sur l’archive privée ; `main` local suit `origin/main`. La branche
  locale sociale `soc-07-semgrep-pending` reste au commit `d7c0ade`, intacte et non fusionnée.
  Les worktrees sociaux de travail ont été retirés. Le clone `SecDailyBrief-pages` pointe sur
  le nouveau `gh-pages`.

## CI GitHub réellement exécutée

- Application publique : `tests` **vert** sur `9b46366` (run 52560188800) — jobs
  `dependances`, `secrets` (gitleaks), `pytest` Windows et Linux. `CodeQL` **vert** sur le
  même commit (run 52560188829), zéro alerte ouverte. Le job `dependances` installe
  OSV-Scanner v2.8.1 par binaire épinglé et SHA-256 vérifié. La CI de la branche d'aide
  (run 52559677513) était verte avant sa fusion.
- **Release v1.0.1** : workflow `release` run **52551395319**, vert après relance des jobs
  `linux` et `publier` ; `revue`, `sbom`, `windows` verts. La release est publiée avec
  quatre archives, le SBOM et `SHA256SUMS` ; attestations Sigstore vérifiées pour les six
  fichiers.
- Moteur public : `Vérifier` **vert** sur `d171eef` (run 52543995421) — 568 tests (564
  passed/4 skipped), Ruff, gitleaks et OSV. `CodeQL` **vert** sur le même commit (run
  52543995433).
- Social public : `tests` **vert** sur la branche `social-discord-telegram` (run
  52560044537), sur la PR #1 (run 52560381655), puis sur `main` **`4a3a0cf`** après fusion
  (run 52560722557) — tests Linux et Windows, outils de sécurité Linux. Le social n'a pas de
  workflow CodeQL.
- **Premier push et gitleaks.** Les premiers runs publics de l’application
  (`tests` 52527090706) et du moteur (`Vérifier` 52526395692) ont échoué dans
  `gitleaks-action` : l’action calcule `<premier-commit-poussé>^`, qui n’existe pas pour un
  commit racine. Le correctif de workflow (`2e2be3c` et `7bef07c`) crée une base synthétique
  vide non ancêtre de `main`, de sorte que l’intervalle balayé couvre tout l’historique au
  premier push. Les reruns ci-dessus sont verts. Le scan gitleaks local des trois historiques
  publics et des archives n’a trouvé aucun secret.
- **CodeQL actif sur les dépôts publics, aucune alerte ouverte.** Les 3 alertes de la copie
  vendue du moteur et les 5 alertes du moteur ont été corrigées le 29 décembre : journalisation
  des replis `Content-Length` et cache CVEListV5, égalité de `CirclStats` incluant les CVE
  d’exploitation confirmées, remplacement de deux lambdas de test par `object`. L’audit local
  à quatre regards a ensuite corrigé la non-transitivité de l’égalité mixte avec un `dict` ;
  six tests moteur sont ajoutés au total (568 tests, 564 passed/4 skipped). L’application est
  ré-épinglée sur `d171eef`. Le social n’a pas de workflow CodeQL (l’API Code Scanning répond
  « no analysis found »).
- Aucune protection de branche ni required check n’est appliquée sur les trois `main` publics
  (API « Branch not protected »). Ce réglage n’a pas été modifié ; il reste à décider par le
  propriétaire.
- Les trois nouveaux dépôts n’ont **aucun secret Actions** (API `actions/secrets` = 0). Le
  job application lit le moteur public avec `github.token`. L’ancien `ENGINE_TOKEN` et le
  PAT local restent des éléments de l’archive privée. Le jeton OAuth de GitHub CLI est dans
  le keyring (`gh auth status`), jamais dans le dépôt.
- Le stockage local chiffré `secret.dpapi` contient les clés de collecte et les identifiants de
  canaux. Après le remplacement initial par le jeton OAuth court de GitHub CLI, le propriétaire
  a régénéré un PAT fin granulaire et l’a saisi dans Réglages → Réglages avancés → jeton GitHub.
  Le 26 décembre, le magasin toujours à 11 entrées (dix autres inchangées) s’authentifie en
  HTTP 200 comme `itsanewborn-GIT`, avec une expiration GitHub annoncée au **26 mars 2027 à
  12:02 UTC** ; ce jeton est différent de celui de GitHub CLI. À renouveler avant cette date.
  Le secret Actions `ENGINE_TOKEN` appartient à l’archive privée et n’est pas le jeton de
  l’application locale.
  Après régénération du PAT, l’ancien `ENGINE_TOKEN` a renvoyé 401 : le nouveau PAT, qui lit
  bien le moteur privé (HTTP 200), a été remis dans le secret Actions par stdin le 26 décembre
  à 13:27 UTC, sans affichage. Le propriétaire a aussi remplacé la clé Ransomware.live par une
  clé liée au nouveau compte ; le coffre contient toujours 11 entrées, aucune valeur affichée.

## Fonctionnement à préserver

- Le moteur est vérifié par empreinte avant exécution. Ne pas modifier `vendor/veille.py` ni
  `vendor/engine.json` à la main : corriger le moteur, puis ré-épingler avec
  `tools/fetch_engine.py`. `--verify` local contrôle les octets ; `--verify --reseau` recoupe
  le commit épinglé sur le dépôt public du moteur (le `github.token` du workflow suffit). Le
  téléchargement passe par l’API Contents en mode brut ; l’envoi du jeton est couvert par
  les tests.
- Ne pas publier de tag ni lancer de release sans accord explicite. La version, les numéros et
  la comparaison des mises à jour restent des décisions du propriétaire.
- Tests application courants : **942** en local Windows (916 réussis/26 ignorés) ; CI
  de la PR #19 : Windows 917/25, Linux 933/9. La release 1.0.1 publiée a été construite avec **912** tests
  (886/26, Linux 903/9). Moteur **592 passed, 5 skipped** ; social **357**.
  Ruff vert. La wheel application 1.0.2 se construit avec
  les métadonnées PEP 639 (licence SPDX et fichiers LICENSE/NOTICE) et a passé le 29 décembre
  2026 un smoke test dans un environnement virtuel propre (`version 1.0.2`, `--help` code 0).
  Le contrat SQLite réel moteur épinglé → `tendances.charger` est couvert par `tests/test_contrat_sqlite.py`. Le chantier 3 a commencé par la mesure HTTP passive (`http_metrics.json`, par hôte, sans URL complète) ; limites et cache restent à décider sur ces mesures. Les boutons « Tester Slack/Discord/Telegram » ont été validés en conditions réelles par le propriétaire le 27 décembre 2026 (message de test explicite, sans consommation d'état) ; Discord et Telegram ont été retestés avec succès par le propriétaire le 29 décembre 2026. Le bouton « Tester Bluesky » a été validé en conditions réelles par le propriétaire le 29 décembre 2026. Les tests documentaires vérifient les renvois,
  les compteurs et les dépendances hachées.
- **Vérifier la release téléchargée, pas seulement le workflow.** Télécharger le zip dans le
  dossier de vérification, l'extraire, supprimer le zip, garder le dossier applicatif,
  comparer ses fichiers à l'archive, lancer `--preview` (jamais `--run`), puis lire
  `dernier_run.json` et le journal. Pour 1.0.1 : 1 626 fichiers identiques, `--preview`
  code 0, 204 sources tentées/204 réussies, 0 livraison, `nothing sent, state untouched`.
  Voir la règle dans `docs/RELEASE.md`, section « Test the downloaded application ».
- `--basetemp` des tests application ne doit pas contenir la lettre `x` (piège de test de
  masquage des secrets courts).
- Ne pas installer des outils ou écrire des données hors de `D:` ; les installations locales
  ponctuelles restent dans `.tmp/`.

## Run réel du 26 décembre et régression de concurrence corrigée

Le propriétaire a lancé l’application puis le moteur. Run réel : début 13:04:52, fin
13:06:47, durée 115 s, **statut `sent`**, code 0, courriel + PDF livrés, archive locale
enregistrée. 204 sources tentées, 202 OK, 2 erreurs (Ransomware.live PRO TAXII et RansomLook).
Cause confirmée : le pool API phase 2 entre concurremment dans `ipv4_only()`, qui utilisait un
verrou non bloquant et levait `RuntimeError`. Ransomware.live (victims) a obtenu le verrou et
récupéré 92 nouvelles revendications ; les deux autres collecteurs ont échoué avant collecte.
Six reprises `RemoteDisconnected` sur des flux RSS ont réussi. Le rapport a été envoyé malgré
l’erreur, avec une couverture rançongiciel incomplète.

**Corrigé** sur le moteur commit **`c5dd73e`** : acquisition bloquante du verrou DNS entre fils,
refus conservé seulement pour un imbriquement dans le même fil. Nouveau test dans
`tests/test_api_pool.py` : trois collecteurs concurrents (dont la clé PRO TAXII simulée)
doivent réussir et sérialiser leur section DNS. Moteur **553** tests (Windows 549 passed/4
skipped), Ruff vert. Application ré-épinglée : `vendor/veille.py` **528 514 octets**, SHA-256
**`e5b34d95a68bc72e35749f13bd73d48fedf2681bfe4dd325c610beaef77e7d1e`**. Les tests de
compatibilité/chargement passent (81 passed/2 skipped) ; la CI GitHub est verte sur le moteur
et l’application.

**Validation réelle après correction (preview du 26 décembre, 15:05:53–15:07:39 locale)** :
exécution `--preview` du programme, code 0, durée 106,5 s, statut `preview`, raison
`preview_written`. **204 sources tentées, 204 OK, 0 erreur** ; 2 désactivées. Aucune erreur
`RuntimeError`, aucun traceback. Ransomware.live (victims) : 99 new ; Ransomware.live
(PRO TAXII) : 0 new sans erreur ; RansomLook : 54 new. Six reprises RSS `RemoteDisconnected`
ont récupéré. Le journal indique « nothing sent, state untouched » ; `deliveries` est vide,
aucun courriel ni publication. Le preview contient 370 éléments / 123 CVE. Le run précédent de
13:04 reste incomplet pour PRO TAXII et RansomLook et ne doit pas servir de preuve pour ces
deux collecteurs.

**Validation réelle planifiée après correction (alerte du 26 décembre, 15:17:00–15:18:31)** :
la tâche `--alerte --planifie` a utilisé le nouveau vendor et la nouvelle clé. Statut `noop`,
raison `nothing_to_send` (51 candidats examinés, 0 majeur sous le seuil 14), code 0, 89,8 s.
**49 sources tentées, 49 OK, 0 erreur**, 2 désactivées, aucune livraison (normal en `noop`).
Ransomware.live (victims) : 19 new ; Ransomware.live (PRO TAXII) : 0 new sans erreur ;
RansomLook : 47 new. Un timeout transitoire INCIBE a été retraité et la source a terminé OK.
Aucun `RuntimeError` ni traceback.

**Validation réelle complète, livraison incluse (alerte planifiée du 26 décembre,
17:17:01–17:18:49)** : code 0, durée 107,5 s, mode `alerte`, **statut `sent`**. Le journal
confirme « E-mail sent successfully », « Alerte publiee sur Discord » et « Alerte publiee sur
Telegram ». Ransomware.live (victims) : 19 new ; Ransomware.live (PRO TAXII) : 0 new sans
erreur ; RansomLook : 51 new. Un read timeout NVD transitoire a été retenté par la stratégie
de gigue ; aucun `RuntimeError` ni traceback. Les alertes de 16:17, 18:17 et 19:17 ont terminé
en `noop` code 0, sans anomalie. La collecte et la livraison réelles sont donc confirmées
après le correctif de concurrence et le renouvellement des identifiants.

## Sécurité : règles et risques encore pertinents

La mémoire détaillée des décisions d’audit est dans [AUDITS.md](AUDITS.md) et les règles de
travail dans [RELEASE.md](RELEASE.md). Points à ne pas régresser :

- échapper `html.escape` les titres tiers avant toute insertion HTML (rapport social) ;
- tout téléchargement/parse tiré d’une API tierce est borné en taille, durée et nombre
  d’objets ; le delta CVEListV5 est validé par SHA puis décompressé avec budget cumulé ;
- ne pas dépendre d’octets ou de tailles déclarés par le ZIP lui-même ;
- ne jamais ajouter une source au catalogue sans provenance, licence et test ; les idées
  locales non validées restent des candidates ;
- les écritures d’état sont atomiques et les connexions de diagnostic à SQLite sont en
  lecture seule ;
- les secrets ne vont ni dans les journaux, ni dans les arguments, ni dans Git ; le diagnostic
  doit signaler toute limite (base64 Linux sans keyring, HTTP consenti, etc.) ;
- préserver le budget global de collecte, le pool API borné et une session HTTP par fil ; un
  échec réseau ne doit pas empêcher le rapport ;
- une preuve ou un contrôle non exécuté se déclare comme tel. Ne pas transformer un workflow
  local ou un rapport non probant en résultat vert.

## Audit coopératif SOC-01 et correctif social (27 décembre 2026)

Le pilote d’audit contradictoire a porté sur le constat SOC-01 : le social réinjectait le HTML
archivé sans échappement. La revue initiale, limitée au social, le donnait conditionnel ;
après lecture du snapshot complet, les modèles gratuits et Claude Sonnet 5.5 ont convenu que
le sink acceptait bien le HTML brut mais qu’**aucune chaîne tierce non échappée n’était
démontrée** : le moteur échappe les champs et ne produit de liens que http(s). Le constat est
donc « sink non défensif, sans exploit démontré », pas une vulnérabilité exploitable établie.

Le durcissement a été livré par la PR sociale #1, fusionnée en **`ea18857`** : assainissement
`nh3==0.3.8` au point d’insertion (listes blanches HTML/CSS, https seulement pour les schémas
actifs, liens relatifs légitimes conservés, images limitées aux logos des origines
`itsanewborn-git.github.io` et historiques `hormerty.github.io`, `rel="noopener noreferrer"`),
CSP sans script sur les pages, le tout avec 3 tests rouges devenus verts, 170 tests et Ruff
verts localement et en CI. La revue indépendante du diff est favorable ; aucun bloquant.
Claude Sonnet 5.5 a coûté environ 0,73 $ pour son arbitrage (338 137 tokens d’entrée,
5 537 de sortie, aucun cache).

Le premier passage du protocole local à quatre regards (Sécurité Nemotron, Logique et
Qualité DeepSeek frais, Adversaire en repli DeepSeek après échec Flint ; sans Claude) a
ensuite examiné le diff SOC-01. Les constats de sécurité ont été écartés après contre-expertise
(liens protocol-relative/userinfo sans capacité nouvelle, fermetures orphelines supprimées par
nh3, dimensions et casse CSS sans exploit, hash direct impossible dans PEP 621). La perte
éventuelle de la décoration d'aperçu a été réfutée pour le flux réel : le social lit
`archive/<jour>.html`, pas l'aperçu décoré. Les constats qualité confirmés ont été corrigés
dans la PR sociale #2, fusionnée en **`f13250f`** : installation `nh3` documentée, portée exacte
de nh3 et des filtres de valeur, liste exacte des quatre logos sur les deux origines dérivée
d'un seul tuple pour le filtre et la CSP, test d'un PNG non listé, sept rapports réels qualifiés
de vérification manuelle ponctuelle. 170 tests et Ruff verts ; CI sociale et application vertes.
Rapport local : `.tmp/audit-lab/pipeline-v1/runs/2026-12-27-social-soc01/synthese.md`.

Le protocole est passé en **v2** dans [AUDIT-LOCAL-V2.md](AUDIT-LOCAL-V2.md) avec ses prompts
[PROMPTS.md](audit-local-v2/PROMPTS.md) et son schéma [constat-v2.schema.json](audit-local-v2/constat-v2.schema.json).
Le détail des modèles utilisés, des exclusions, des runs SOC-01 à SOC-03 et des limites des
prompts est dans [AUDIT-LOCAL-JOURNAL.md](AUDIT-LOCAL-JOURNAL.md).
Le 28 décembre 2026, les prompts sont passés en **v2.2** (sonde dans `attack_path` ou
`test_proposal`, jamais dans `evidence` ; convention de remplissage hors sécurité ; portée
Sécurité élargie aux échecs aggravés ou rendus atteignables par le changement ; JSON strict du
tour 2), puis en **v2.3** : `TETE` et `reviewed_revision` exigent le SHA complet (40 ou 64
chiffres), les IDs font au moins cinq caractères et portent le préfixe du rôle, les définitions
de catégorie/type/sévérité/confiance et de l'équivalence sont explicitées, les tests ne
s'exécutent que localement, hors ligne et isolés, les secrets sont remplacés par `[REDACTED]`,
et le tour 2 exige `new_claim_type`/`new_severity` (`null` hors `REQUALIFIE`). Le validateur
`tools/audit_local_v2.py` et ses tests sont alignés ; voir
[contre-expertise-v2.schema.json](audit-local-v2/contre-expertise-v2.schema.json). Le même
jour, la **v2.4** précise : le lead vérifie les paramètres et joint le schéma applicable avant
tout envoi ; un relecteur bloqué répond en texte `BLOQUE: <motif>`, traité comme rapport
manquant ; le format du tour 1 est explicitement remplacé au tour 2 ; l'unicité des IDs est
vérifiée par le lead/le validateur ; « maximum trois constats » vaut toutes sévérités
confondues ; Ruff utilisé pour la revue est sans cache ni correction
(`ruff check --no-cache --no-fix`, `ruff format --check --no-cache`).
La v2.4 porte aussi les six **Consignes au lead** pour chaque changement : validation
préalable du comportement attendu, étapes de vérification, résultats réels, aucun test ou
contrôle assoupli sans accord, constats des relecteurs triés avec motif, clôture en trois
volets.
Le même jour, la **v2.5** lève l'ambiguïté sur `evidence` : un seul extrait contigu du seul
fichier nommé dans `file`, copié exactement (indentation comprise), sans étiquette de fichier ou
de ligne, sans prose, plusieurs plages ni mélange de fichiers ; `line` donne sa plage, avec un
exemple bon/mauvais et un contrôle avant envoi. Constat de départ : les quatre relecteurs du
run SOC-05 avaient d'abord recomposé ce champ, puis l'ont corrigé après une demande unique.
Le validateur `tools/audit_local_v2.py valider` refuse en outre une `evidence` qui n'est pas une
sous-chaîne exacte du fichier au commit cible (fins de ligne normalisées) ; un test rouge→vert
couvre les citations étiquetées, en prose et en plusieurs fragments.
Le 27 décembre, Flint a été retiré des routes autorisées aux sous-agents. Quatre candidats
gratuits OpenRouter ont été ajoutés au profil : `z-ai/glm-5.3:free`,
`prime-intellect/intellect-4:free`, `particle-ai/particle-1:free`,
`nvidia/nemotron-3.5-lightning:free`. Seul **Nemotron 3.5 Lightning** a réussi la sonde texte
et la lecture outillée exacte ; GLM 5.3 et Particle-1 ont renvoyé 429 au test outillé (Particle
avait réussi la sonde texte), INTELLECT-4 a réussi le texte mais renvoyé 429 en lecture.
Lightning a ensuite échoué au test réel SOC-02 (surqualification et preuve non suivie) : il
n’est pas retenu comme relecteur de sécurité fiable. Aucun remplaçant gratuit fiable n’est
établi ; le détail est dans [AUDIT-LOCAL-JOURNAL.md](AUDIT-LOCAL-JOURNAL.md).

`tools/audit_local_v2.py preparer` fige diff, révisions et empreinte d’un run ;
`tools/audit_local_v2.py valider` vérifie les quatre JSON (schéma strict, révision, fichiers
suivis, catégories, plafond de trois constats par rôle) et écrit `validation.json`. Trois tests
ajoutés ; la règle des preuves suivies uniquement, le critère de capacité nouvelle et les
prompts v2 sont dans la documentation durable ci-dessus. Depuis, SOC-07 a ajouté Bandit et
OSV-Scanner au social, et SOC-08 le test navigateur réel de la CSP ; Semgrep reste dans une
branche locale de travail, pas dans `main`.
Le protocole et l'outil ont été fusionnés par la PR #3 en **`6867525`** après revue
indépendante ACCEPT et CI verte.

Le fournisseur distinct `openrouter-paid` a été ajouté au profil Harness avec sept candidats
payants : Claude Haiku 5.5, Qwen 3.8 Flash, GLM 5.3 Flash, GPT-6 Luna (choisi plutôt que Sol,
plus cher), Muse Ember 1.1, gpt-oss-20b et Hy4 Flash par le routeur générique OpenRouter. Tous
ont `contextWindow: 80000`, `maxTokens: 8192`, et aucun retry automatique. Le routeur générique
Hy4 est moins cher que Pearl Research ; Harness ne permet pas d'épingler ce fournisseur dans
le profil. Une clé OpenRouter dédiée audit-secdailybrief a un plafond de crédits de 5 $
réinitialisé quotidiennement et expire le 14 janvier 2027.

Seul **Claude Haiku 5.5** a été testé en aveugle sur SOC-02. Sa première réponse contenait un
JSON hors schéma, corrigé par lui-même sans nouvelle analyse. Le rapport conforme conclut à
aucune vulnérabilité nouvelle : `pages.py:31-32` fait hériter aux sous-processus Git des
variables `SECD_SOCIAL_*`, mais un acteur capable d’écrire un hook/config locale lit déjà
`env.cmd`. C’est un durcissement `minor`, pas un exploit. Coût mesuré : 11 appels, 417 336
tokens d’entrée cumulés, 14 138 de sortie, maximum 45 291 par appel, environ **0,0488 $**
estimé — en dessous de l’enveloppe de 0,20 $. À la date du 27 décembre, les six autres
modèles payants étaient non qualifiés. Le tri de ce jour-là a conservé `openrouter/free`
(consultatif) et supprimé les douze modèles testés puis écartés ou inutilisables ; les six
payants non testés et les trois gratuits non testés (Nano Omni, Flint 1.1, ScaleDown Toolcall)
restaient autorisés comme sous-agents. Treize routes étaient alors au total : DeepSeek Flash,
`openrouter/free`, Nemotron 3.5 Super VL, ces trois gratuits, Claude Haiku 5.5 et les six
payants non testés. L’état courant des modèles et des routes est décrit dans la section
« Audit local — règles de coût, modèles et clôture (29 décembre 2026) » ci-dessous.
Nemotron 3.5 Lightning avait surqualifié ce même SOC-02 en vulnérabilité majeure et
ajouté un constat non suivi ; il n’est pas retenu comme relecteur de sécurité fiable.

## Audit local — règles de coût, modèles et clôture (29 décembre 2026)

La porte du dépôt conserve les quatre regards (Sécurité, Logique, Qualité, Adversaire) et le
schéma `constat-v2.schema.json` ; le lead vérifie les citations et rejoue les sondes décisives.
L'échelonnement et les modèles ont été ajustés pendant la clôture SOC-04 à SOC-05b :

- **Passe 1** : quatre regards pour tout changement touchant publication, idempotence, réseau,
  secret, plafond, fichier persisté, parseur, sécurité ou comparaison de versions. Pour un
  petit changement sans nouvelle surface, le lead peut réduire le jury.
- **Passe 2** : réservée aux constats `critical`/`major`, aux `vulnerability_candidate` et aux
  découvertes sérieuses de l'Adversaire nécessitant une correction. Les constats `minor`/`info`
  sont tranchés par le lead (corrigés, rejetés ou acceptés autrement avec motif). Un delta propre
  s'arrête après la Passe 1 ; une correction mineure ne relance pas une passe complète.
- **Contexte préchargé** : le diff figé, la baseline, les extraits utiles et les résultats de
  tests sont fournis aux relecteurs, avec un budget de 4 à 6 appels d'outils. Les relecteurs ne
  rejouent pas la suite complète ; le lead la rejoue.
- **Modèles (29 décembre 2026)** : Sécurité Nemotron 3.5 Super VL ; Logique Hy4.1 Flash ;
  Qualité **Mistral 5 Flash** (distinct), après le retrait de `openai/gpt-oss-20b` pour
  réponse vide (`EMPTY_RESPONSE`) ; Adversaire et contrôle décisif Muse Ember 1.1. Copilot
  n'est plus le relecteur Qualité ; il reste un sous-agent ponctuel possible. Le propriétaire
  a rappelé qu'un modèle de la même famille que celui d'un autre rôle ne compte pas comme un
  regard distinct. GLM Flash Latest et Mistral 5 Nano restent des alternatives payantes
  distinctes autorisées.
- **Limites d'outillage** : les routes OpenRouter configurées n'acceptent pas
  `reasoning_effort` et le tool `subagent` n'expose pas `maxSteps`/`maxTurns` ; ces leviers ne
  sont donc pas annoncés comme actifs. Le prompt caching n'a pas été mesuré et ne doit pas être
  présenté comme acquis.
- **Sortie** : JSON strict conforme au schéma ; `evidence` est un extrait contigu exact du seul
  fichier nommé ; une preuve est obligatoire, « JSON conforme » ne signifie pas « JSON minimal ».
- **Audit de rattrapage du 29 décembre 2026 (correction CodeQL).** Run
  `2026-12-29-codeql-qualite-moteur`, `7bef07c..29d3f3a` : quatre rapports validés, trois
  constats (Logique 1 `minor`, Qualité 1 `minor` + 1 `info`, Sécurité 0, Adversaire 0). Les
  constats portaient sur la non-transitivité de l’égalité mixte de `CirclStats` avec un `dict`
  et sur la couverture du contenu du mapping. Corrigé dans le commit moteur `d171eef` avec
  trois tests supplémentaires ; aucune Passe 2 (aucun constat `critical`/`major`). Détail dans
  `docs/AUDIT-LOCAL-JOURNAL.md` et dans le dossier du run. Leçon : la porte à quatre regards
  s’applique aussi aux corrections de qualité et doit précéder le push.
- **Audit de release 1.0.1.** Run `2026-12-29-release-1.0.1-app`, `b324b95..5533e47` :
  validation avec 3 constats (`minor` sur l'égalité mixte de `CirclStats`, `info` sur la
  branche « premier push » de gitleaks), acceptés sans blocage pour la release, aucun
  `critical`/`major`. Décisions dans le run ; 912 tests applicatifs au candidat.
- **Audit Social Discord/Telegram.** Run `2026-12-29-social-discord-telegram`,
  `eb7dc8a..70d94c7` : validation avec 5 constats (Sécurité 0, Logique 0, Qualité 3,
  Adversaire 2). Corrections `b82f7ff` et `f65c151` ; suite sociale **341 tests**, Ruff
  vert. La revue officielle a utilisé Sécurité Nemotron, Logique Hy4.1 Flash, Qualité
  Mistral 5 Flash et Adversaire Muse Ember 1.1. Le premier rapport Qualité, produit par
  Hy4 Flash, a été remplacé à la demande du propriétaire et archivé hors `round1`. La CI
  de branche, de PR et de `main` est verte ; PR #1 fusionnée.
- **Audit de l'aide README.** Run `2026-12-29-app-aide-readme-canaux`, `5533e47..3dcaf96` :
  validation avec 7 constats (Sécurité 0, Logique 1, Qualité 3, Adversaire 3). Corrections
  `83ecb56` et `9b46366` ; tests applicatifs **913** (Windows local 887/26, CI 888/25,
  Linux 904/9), Ruff vert. Le README contient le guide illustré et les cinq anciennes
  ancres de `docs/ALERTES.md` restent accessibles par redirection. La branche a été
  fusionnée par avance rapide directe après CI de branche verte, sans PR : écart au rituel,
  à ne pas répéter. La CI et CodeQL de `main` ont ensuite été vérifiées vertes.
- **Audit BlueSky moteur.** Run `2026-12-29-engine-bluesky-alertes`,
  `67f6952..9d13248` : 3 constats mineurs (Logique 1 durcissement, Qualité 1, Adversaire 1),
  Sécurité 0. Corrections `2ef6991`, PR #3 fusionnée `327d5da`. La PR #2 avait été fusionnée
  avant la porte : écart consigné, aucune faille critique. Le compteur Bluesky reste
  conservateur (pas UAX #29 complet), désormais documenté.
- **Audit BlueSky application.** Run `2026-12-29-app-bluesky-alertes`,
  `21a3abc..6801bc5` : 5 constats mineurs/info (Qualité 2, Adversaire 3), Sécurité 0,
  Logique 0. Corrections `b4cfdc4` et ré-épinglage `327d5da` ; décisions dans le run.
  Aucun `critical`/`major`, pas de Passe 2.

Le correctif SOC-02 est fusionné par la PR sociale #3 en **`f303dcb`** :
`pages._environnement_git()` retire de l’environnement copié toute variable commençant par
`SECD_SOCIAL_` (casse ignorée) avant de lancer Git, sans muter `os.environ` ni retirer PATH ou
les variables Git. Le test installe un vrai hook pre-commit temporaire avec sentinelle : rouge
avant, vert après. 171 tests sociaux et Ruff verts, revue indépendante ACCEPT, CI de la PR
verte.

SOC-03 a ensuite été corrigé comme validation d'intégrité, sans vulnérabilité distante
démontrée. `construire_alertes()` acceptait un identifiant `cve:` arbitraire, y compris avec un
saut de ligne, et `lire_cles()` le conservait avant mémorisation. La PR sociale #4, fusionnée
en **`5db4a7c`**, impose `CVE-[0-9]{4}-[0-9]{4,}` en correspondance complète et des chiffres
ASCII uniquement, un identifiant de 32 caractères au plus (clé complète 36 au plus), écarte et
canonicalise les clés dans `lire_cles()`, valide aussi les appels directs et le CVE extrait du
journal, et n'accepte le repli sans CVE que pour une clé http(s). Le fichier réel comptait
358 clés CVE valides sur 358, longueur maximale 19. Deux tests ajoutés (injection par saut de
ligne, formats et bornes 32/33, Unicode, déduplication, état) : **173 tests sociaux** et Ruff
verts, revue indépendante ACCEPT, CI de la PR verte.

## SOC-04 à SOC-08 — clôture (29 décembre 2026)

Les cinq sujets d'audit sont fusionnés et la CI de `main` est verte :

- **SOC-04** (PR sociale #8, merge `e5ffeca`) : validation atomique des textes du digest,
  rejet des scores non finis ou débordants, helper `_score_fini` partagé entre le digest et la
  lecture historique, tests de repli et de surrogates.
- **SOC-05** (PR #9, merge `9d79faa`) : une seule écriture d'état pour marquer toutes les clés
  d'un lot d'alertes `publie`, sans seconde écriture dans la boucle.
- **SOC-05b** (PR #10, merge `0464971`) : le lot d'alertes mémorise avant l'appel réseau son
  ordre de clés (`cles_lot`) et son texte exact (`texte_lot`). Bluesky rejoue ce texte sous
  la même clé après une coupure ou une réponse incertaine, puis publie les alertes arrivées
  entre-temps dans un lot séparé. X conserve le refus volontaire de renvoi automatique.
  Limites acceptées et documentées : X reste bloqué en `en_cours`/`incertain` jusqu'à
  vérification manuelle ; un état legacy sans `cles_lot`/`texte_lot` ou un lot suspendu
  devenu hors limite exige aussi une réconciliation manuelle.
- **SOC-06** (PR #5, merge `2ceef19`) : verrous de build et de développement.
- **SOC-07** (PR #6, merge `0f3f656`) : outils de sécurité déterministes.
- **SOC-08** (PR #7, merge `70b10bb`) : vérification CSP réelle dans Chromium.

La clôture a utilisé une Passe 1 allégée à quatre regards pour SOC-05 et SOC-05b, sans Passe 2
systématique ; les constats mineurs ont été corrigés, ou acceptés autrement avec motif dans
les décisions du lead. La suite sociale comptait **287 tests** lors de cette clôture, puis
**341** après le lot Discord/Telegram. Les suites application et moteur ont été rejouées le
29 décembre : **912** tests application (886 passed, 26 skipped) au moment de la release,
**913** après l'aide README (Windows local 887/26, CI Windows 888/25 et Linux 904/9), puis
**917** après le lot BlueSky (local 891/26, CI Windows 892/25, Linux 908/9) ; le moteur est
passé de **568** tests (564 passed, 4 skipped) à **583** (local 579/4, CI 581/2). Social :
**341** tests, CI Linux/Windows verte (le test navigateur CSP exige Chromium localement).
La wheel 1.0.1 se construit avec les métadonnées PEP 639 et a passé le smoke test dans un
environnement virtuel propre.

**Ouverture publique — décidée le 29 décembre 2026** : les trois dépôts sont ouverts publics
après la clôture locale, le scan complet des secrets et des données privées (fichiers suivis
et historique Git), et la reconstruction avec le code courant de toutes les pages historiques
du social et de l'exemple versionné, avec vérification de la CSP, de l'assainissement, des
logos et de la conservation du contenu. Les anciennes pages ne doivent pas être annoncées
comme protégées avant leur republication sur `gh-pages`.

## Limites et contrôles non encore prouvés

- Les runs réels, l’aperçu et les envois du 26 décembre sont décrits plus haut ; aucune
  nouvelle collecte réelle n’a été relancée pendant la clôture et l’état des tâches
  planifiées est resté inchangé.
- Le workflow de release, les attestations, les artefacts figés et les tests de mise à jour
  sur l’API réelle ne sont pas rejoués depuis la migration. Le déploiement Pages a été
  rejoué et vérifié le 29 décembre 2026.
- Reproductibilité Linux non mesurée ; les archives Windows ont été mesurées deux fois
  identiques auparavant. La limite de glibc reste suivie.
- OSV couvre les dépendances épinglées avec une exception unique et expirante pour Pillow
  (`GHSA-rr9w-vmjp-9cg9`, `not_used`, échéance 2027-01-31) ; un nouvel avis ou l’expiration doit
  rouvrir la revue. ReportLab 5.2.0 et son verrou haché ont été validés localement et en CI.
- Le dernier paquet d’audit complet est antérieur à la migration et à ReportLab 5.2.0 : il ne
  représente pas le HEAD courant. En reconstruire un seulement après stabilisation, sans le
  présenter comme un audit externe réussi.
- CodeQL a tourné sur l’application et le moteur publics : les 8 alertes de qualité sont
  corrigées et aucune alerte n’est ouverte. Le social n’a pas de workflow CodeQL ; l’analyse
  n’y est pas disponible.
- Le backlog de fond non réalisé le 29 décembre est explicitement différé (source_runs et
  seuils sur deux semaines, sémaphores par hôte, cache HTTP, manifeste de source/typage/fuzzing,
  manifeste de mise à jour signé, préflight/rollback, reproductibilité Linux,
  signatures/Authenticode/OCI, `RunState`, revue du modèle de menace) ; il est listé dans
  [A-FAIRE-EXAMINER-CHOISIR.md](A-FAIRE-EXAMINER-CHOISIR.md).
- Le canal des divulgations officielles d'incident n'a pas de vérification en direct de
  SEC EDGAR (HTTP 403 depuis l'environnement) et sa détection reste heuristique par
  mots-clés ; ces limites sont documentées dans README/SOURCES du moteur et ci-dessus.
  Un build local non publié embarque le moteur `5fb0b28` (voir ci-dessus), mais les
  tâches planifiées restent sur l'ancien moteur tant que le propriétaire ne décide pas du
  repointage ; aucun build publié ne l'embarque encore. L'aperçu interactif de ce build
  n'a pas été vérifié via CUA ; le `--preview` CLI l'a été.
- Test applicatif `test_le_lanceur_travaille_dans_l_etat_propre_a_l_edition` : le mot de
  passe factice `x` masque toute ligne de sortie contenant `x`, y compris un chemin
  temporaire qui en contient. La suite a été rejouée à **892 passed, 26 skipped** avec un
  dossier temporaire sans `x` ; fragilité préexistante, non corrigée dans ce lot.

## Reste à faire ou à choisir

Le backlog unique est [A-FAIRE-EXAMINER-CHOISIR.md](A-FAIRE-EXAMINER-CHOISIR.md).

Décisions du propriétaire du 29 décembre 2026 :

- **clôture locale** le 29 décembre, puis **release 1.0.1 explicitement autorisée et publiée**
  le même jour (tag `v1.0.1`, release GitHub, archives et attestations vérifiées) ; la
  prochaine version sera **1.0.2**, uniquement sur demande explicite ;
- **ouverture publique des trois dépôts** après la clôture locale, le scan complet des secrets
  et des données privées, et la reconstruction vérifiée des pages et de l’exemple du social ;
- **backlog de fond explicitement différé (3A)** : il ne bloque pas la clôture ni l’ouverture
  publique, et reste suivi dans [A-FAIRE-EXAMINER-CHOISIR.md](A-FAIRE-EXAMINER-CHOISIR.md) ;
- **Qualité** : `openai/gpt-oss-20b` a remplacé Copilot puis a été retiré le 29 décembre
  après une réponse vide ; Hy4 Flash a été refusé comme remplaçant car Hy4.1 Flash était
  déjà le Logique. Les revues ont été faites avec Mistral 5 Flash ; GLM Flash Latest et
  Mistral 5 Nano restent des alternatives distinctes autorisées.
- **Plafond d'alertes** : monter `ALERT_MAX` de 5 à 10 (moteur PR #6, application PR #13) ;
  les divulgations officielles restent prioritaires avant la troncature.
- **Build local** : construire et déposer un build Windows **non publié** de la version
  1.0.1 (moteur `5fb0b28`) sous `D:\SecDailyBrief` ; le repointage des tâches sera décidé
  plus tard, aucune release 1.0.2 n'est demandée.

## Décisions de backlog conservées

- Clôture du 29 décembre 2026 : release **1.0.1** publiée après autorisation explicite ;
  trois dépôts publics après clôture locale, scan et reconstruction des pages ; backlog de
  fond différé (3A) ; Qualité finalement confiée à Mistral 5 Flash après retrait de
  gpt-oss-20b et refus d'Hy4 Flash (même famille que le Logique).
- **Presse/incident — idée retenue le 29 décembre 2026 pour plus tard** : ajouter un canal
  d'alerte distinct pour les divulgations d'incident relayées par la presse, avec une
  classification « presse/incident » séparée du filtrage stack/CVE. Flux cités : The
  Hacker News, BleepingComputer, Krebs on Security, déjà catalogués pour le rapport
  quotidien. Aucune intégration en alerte n'est faite en l'état.
- OpenCTI : jamais une dépendance du cœur ; intégration aval facultative seulement. Export
  STIX 2.1 optionnel en fichier et connecteur `pycti` séparé opt-in, à étudier plus tard.
- Malpedia : enrichissement optionnel en backlog uniquement (accès sur invitation, CC BY-NC-SA
  3.0) ; pas de collecteur ni de copie de données maintenant.
- MISP public : laissé de côté ; le manifeste CIRCL testé était ancien.
- CERT@VDE : **écarté comme source le 26 décembre 2026**, sans autorisation explicite de
  rediffusion. Les flux publics existent, mais la notice légale VDE réserve les droits sur
  les contenus ; pas de collecteur, de copie ni de rediffusion dans nos rapports.
- Wormsign : candidat spécialisé supply-chain pour plus tard, sans intégration ; JSON 24 h
  avec ETag si repris, jamais de blocage automatique. OpenSSF Malicious Packages serait la
  source primaire à vérifier d’abord.
- CVEListV5 : reste une référence optionnelle désactivée par défaut (`CVE_LIST_V5_ENABLED`).
  Elle enrichit seulement la description absente d’une CVE déjà corroborée par au moins deux
  sources distinctes ; elle n’ajoute ni ligne, ni score, ni alerte. **Décision du propriétaire
  le 26 décembre 2026 : garder le code, désactivé par défaut et hors interface pour le moment**,
  tant que le bénéfice mesuré reste faible.
- Debian DSA/DLA : **pas d’intégration en attente d’une licence claire**. La page officielle
  du Security Tracker ne donne pas de licence explicite de réutilisation ; à réexaminer
  seulement si une autorisation écrite est obtenue. Décision du propriétaire le 26 décembre.
- WPScan : **gardé en réserve comme enrichissement optionnel**, le 27 décembre 2026. L’API
  gratuite est limitée à 25 requêtes par jour et interroge un composant WordPress précis, pas
  un flux de nouveautés ; ses conditions interdisent stockage permanent et cache sans accord.
  Aucun collecteur actif, aucune clé dans GitHub, aucun résultat WPScan dans les archives.
- Patchstack : **mis de côté le 27 décembre 2026**. Sa Threat Intelligence API (recherche par
  produit, lots, `/latest`) est commerciale payante et ses conditions réservent les données
  aux opérations du client ; le scraping des pages publiques n’est pas une alternative
  autorisée. Aucun collecteur, aucune archive, aucun appel automatisé.
- ECC et Greenbone ne sont pas des sources de veille. OSV-Scanner sert à auditer nos propres
  dépendances ; il est dans la CI avec l’exception ciblée ci-dessus. Vulnerability-Lookup est
  déjà utilisé pour les sightings par CVE.
