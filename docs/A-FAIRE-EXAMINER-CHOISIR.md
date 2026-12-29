# À faire / à examiner / à choisir — état au 29 décembre 2026

Liste de reprise après la clôture SOC-04 à SOC-08 et l’ouverture publique du 29 décembre 2026.
Version locale **1.0.1**, non publiée ; la prochaine release, quand elle sera demandée, sera en
**1.0.1**. Dépôts publics `itsanewborn-GIT` à historique propre ; les anciens dépôts privés,
  leur historique et leurs PR restent dans les archives privées. CI réelle verte, CodeQL sans
  alerte ouverte sur l’application et le moteur. Trois tâches planifiées Ready (quotidien, alertes, VulDB),
trois Disabled ; ne pas changer leur état sans accord explicite.

## Décisions du propriétaire du 29 décembre 2026

- **Clôture locale aujourd’hui, aucune release ni tag ce soir** ; la future release sera en
  **1.0.1**.
- **Ouverture publique des trois dépôts** après achèvement du travail local, scan complet des
  fichiers et de l’historique, et reconstruction vérifiée des pages historiques du social et
  de l’exemple versionné.
- **Mode 3A** : le backlog de fond non réalisable aujourd’hui est explicitement différé ; il ne
  bloque ni la clôture ni l’ouverture publique.
- **Qualité** : `openai/gpt-oss-20b` remplace Copilot (deux Passes Qualité sans constat
  concret) ; en cas d’échec ou de sortie inexploitable, le lead prend le payant non encore
  utilisé le moins cher du profil, sans nouvelle validation.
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
- [x] **Version et release — décidé le 29 décembre 2026** : rester en **1.0.1**, aucune release
  ce soir ; la prochaine release, quand elle sera demandée, sera en **1.0.1**.
- [ ] Moment et contenu de la prochaine release : tag, build figé, attestations, publication.
- [x] **CVEListV5 — décidé le 26 décembre 2026** : garder le code, désactivé par défaut
  (`CVE_LIST_V5_ENABLED`) et **hors interface pour le moment**, le bénéfice mesuré restant faible.
- [x] **CERT@VDE écarté comme source le 26 décembre 2026** : flux publics existants, mais
  droits réservés par la notice VDE ; pas d’intégration sans autorisation explicite.
- [x] **Debian DSA/DLA — décidé le 26 décembre 2026** : pas d’intégration en attente d’une
  licence claire ; aucune licence explicite de réutilisation n’a été trouvée sur le tracker officiel.
- [x] **WPScan — gardé en réserve le 27 décembre 2026** : enrichissement optionnel d’un actif
  WordPress identifié seulement, pas un collecteur généraliste. Clé gratuite limitée à 25 requêtes
  par jour, sans stockage permanent ni cache selon les conditions de l’API ; clé locale uniquement.
- [x] **Patchstack — mis de côté le 27 décembre 2026** : API de renseignement commerciale payante,
  conditions réservées aux opérations du client ; aucun scraping des pages publiques, aucun collecteur.
- [ ] Retenir ou non d’autres sources candidates après licence claire. Les pistes hors cœur
  déjà notées sont OpenCTI/STIX en aval, Malpedia en enrichissement et Wormsign en sécurité
  supply-chain plus tard. MISP public est écarté pour l’instant — différé (3A).
- [ ] Signature des tags/binaires et certificat Authenticode ; cible conteneur et contribution
  externe — différé (3A), matériel/clé/registre non fournis.

## D. Non testé ou non prouvé à ce jour

- [x] Suites locales du 29 décembre 2026 : application 912 (886 passed, 26 skipped), moteur 568
  (564 passed, 4 skipped), social 287 passed ; Ruff vert. Wheel 1.0.1 construite, PEP 639
  vérifié, installation propre et `--help` code 0.
- [ ] Workflow de release, build figé, attestations, empreintes et envois réels de release :
  non rejoués depuis la migration ; aucune release n’est demandée aujourd’hui. Le déploiement
  Pages a été rejoué et vérifié le 29 décembre 2026.
- [x] CodeQL exécuté sur les dépôts publics de l’application et du moteur : runs verts,
  3 et 5 alertes de qualité corrigées, aucune alerte ouverte. Le social n’a pas de workflow
  CodeQL.
- [ ] Protection de branche et required checks : les trois `main` publics répondent « Branch
  not protected » ; aucun réglage de sécurité n’a été modifié. À décider par le propriétaire.
- [ ] Reproductibilité Linux non mesurée ; signatures/Authenticode/OCI et cache HTTP différés.
- [ ] Le paquet d’audit complet éventuel doit être reconstruit après stabilisation ; ne pas
  utiliser un ancien comme preuve du HEAD courant.
