# Journal opérationnel des audits locaux — état au 29 décembre 2026

Ce journal accompagne [AUDIT-LOCAL-V2.md](AUDIT-LOCAL-V2.md), ses
[prompts](audit-local-v2/PROMPTS.md) et son [schéma](audit-local-v2/constat-v2.schema.json).
Une autre session commence par lire le handover, le protocole, les prompts, puis ce journal.
Le protocole décrit la cible ; ce journal dit ce qui a réellement été exécuté et ce qui a été
écarté.

## 1. Rôles et affectations actuelles

Ce tableau décrit l'affectation opérationnelle proposée et les limites observées, pas un
palmarès ni la preuve que chaque association a déjà été utilisée dans un run v2 complet à quatre
voix : seul SOC-01 a eu ce panel complet. SOC-02 et SOC-03 étaient des sondes ciblées, avec les
participants indiqués dans l'historique ci-dessous.

| Rôle | Recours actuel | Portée / limites |
|---|---|---|
| Lead, tri, correction, vérification | DeepSeek de la session principale | Écrit le code et les tests après avis. N'est pas un relecteur indépendant. |
| Sécurité, première passe gratuite | Nemotron 3.5 Super VL (`openrouter-custom/nvidia/nemotron-3.5-super-vl:free`) | A réussi texte et lecture outillée exacte. Peut surqualifier : ses constats passent obligatoirement par la contre-expertise et le lead. |
| Logique / Correction | Sous-agent externe `openrouter-paid/tencent/hy4.1-flash` | Sonde de lecture outillée réussie le 28 décembre 2026 ; a aussi réussi deux contre-expertises SOC-04 (dont le refus de C4 et une incohérence documentaire). |
| Qualité / Maintenabilité | Diff et Ruff d'abord, puis sous-agent externe `openrouter-paid/mistralai/mistral-5-flash` | Sonde de lecture outillée réussie le 28 décembre 2026 (417 lignes, ligne 381 exacte). Remplace le sous-agent DeepSeek, qui restait de la famille du lead. |
| Adversaire | `meta/muse-ember-1.1` (payant, remplace Flint 1.1) | Sonde de lecture outillée réussie le 28 décembre 2026. Flint 1.1 et Lightning sont retirés ; le repli DeepSeek reste non indépendant. |
| Second avis payant ponctuel | Claude Haiku 5.5 (`openrouter-paid/anthropic/claude-haiku-5.5`) | Qualifié après le test SOC-02 seulement comme second avis sur des points sensibles, dans le budget autorisé. N'est pas l'arbitre du panel et pas un auditeur principal automatique. |

Le « modèle de départ » n’est pas une garantie de compétence : un modèle ne garde son rôle
que s’il produit des citations exactes, un JSON conforme et une qualification sans
surqualification, contrôlés par le lead et le second tour. Ne pas confondre les rôles avec des
modèles indépendants : un même modèle sur plusieurs rôles ne crée pas plusieurs avis
indépendants.

## 2. État de chaque modèle et raison du tri

| Modèle | Statut au 27 décembre | Preuve et motif |
|---|---|---|
| DeepSeek Flash (sous-agents neufs) | Utilisé et gardé pour Logique et Qualité ; repli non indépendant | Lit les fichiers et produit des JSON v2 conformes. Cinq corrections qualité confirmées. Mêmes biais que le lead. |
| `nvidia/nemotron-3.5-super-vl:free` | Qualifié pour une première passe Sécurité | A bien réfuté le premier SOC-01 comme avocat de la défense, puis a surqualifié six constats en v1 Sécurité, aucun retenu comme vulnérabilité. Toujours soumettre à la contre-expertise. |
| `nvidia/nemotron-3.5-lightning:free` | Testé ; **non fiable comme relecteur de sécurité principal**, retiré du profil | Réussit texte et lecture exacte, mais sur SOC-02 a classé un durcissement local `vulnerability_candidate major/high` avec une dépendance malveillante déjà capable de lire l'environnement. Il a aussi utilisé `.git/config` non suivi comme preuve. Peut rester un lecteur secondaire, pas une voix décisive. |
| `~recursive/flint-latest:free` | **Retiré du profil** | Échecs répétés `PI_AI_ERROR` avant réponse utile ; quand il répondait, il validait mais ne remplaçait pas un relecteur stable. Ne pas le réintégrer sans nouveaux tests. |
| `liquid/lfm-3-1.7b:free` | **Écarté du panel, retiré du profil** | Verdicts inversés (« REFUTE » avec preuves du fait confirmé), chemin de fichier erroné, correction incomplète. Ne pas l'utiliser pour un rôle sérieux. |
| `openrouter/free` | Consultatif, **conservé dans `allowedModels`** | Routeur dynamique : le modèle sous-jacent peut changer. A réussi lecture et défense ponctuelle mais ne compte jamais comme voix indépendante garantie. Le propriétaire a demandé de le garder dans le profil et dans `allowedModels`. |
| `google/gemma-4-31b-it:free`, `google/gemma-4-26b-a4b-it:free`, `~z-ai/glm-latest:free`, `nvidia/nemotron-3-ultra-550b-a55b:free`, `liquid/lfm-3-1.7b:free` | Testés, non retenus, **retirés du profil** | Les deux Gemma et GLM Latest ont renvoyé 429 ; Nemotron Ultra a renvoyé 404. Liquid a réussi la lecture mais a échoué à la qualité d’audit (écarté ci-dessus). `scaledown/toolcall-fast:free` a aussi renvoyé 404 et n’est plus dans le catalogue. Leurs définitions ont été supprimées du profil. |
| `z-ai/glm-5.3:free`, `prime-intellect/intellect-4:free`, `particle-ai/particle-1:free` | Ajoutés, non qualifiés, **retirés du profil** | GLM 5.3 et Particle-1 : 429 au test outillé (Particle avait réussi texte). INTELLECT-4 : texte réussi, première lecture avec décalage de lignes puis 429. Ne pas les compter comme voix d'audit tant que le test outillé complet n'est pas réussi. Leurs définitions ont été supprimées du profil. |
| `nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`, `recursive/flint-v1.1:free`, `scaledown/toolcall:free` | **Non testés, autorisés comme sous-agents** | Présents dans le catalogue gratuit OpenRouter du 27 décembre, outils annoncés. Ajoutés aux définitions `openrouter-custom` et à `allowedModels` après correction : ce sont des candidats à qualifier, pas des modèles écartés. Ne pas confondre `recursive/flint-v1.1` avec `~recursive/flint-latest` retiré, ni `scaledown/toolcall` avec `scaledown/toolcall-fast` testé puis disparu. |
| Claude Haiku 5.5 payant | **Qualifié comme second avis payant ponctuel** | Test aveugle SOC-02 achevé. A d'abord rendu un JSON hors schéma (champs en trop) puis l'a corrigé sur demande sans refaire l'analyse. A correctement classé SOC-02 `hardening minor`, sans capacité nouvelle. Coût 0,0488 $ estimé pour 11 appels (417 336 entrées cumulées, 14 138 sorties, max 45 291 par appel, sous 100K). Ne pas le lancer sur tous les cas. |
| Claude Sonnet 5.5 | **Retiré du profil** | Un arbitrage SOC-01 coûte environ 0,73 $ (338 137 entrées, 5 537 sorties). Le propriétaire l'a retiré pour cause de coût puis supprimé du profil. Ne pas l'utiliser. |
| `anthropic` hors route payante | Retiré | Aucun fournisseur direct Anthropic n'est configuré ; la définition de Claude Sonnet a été retirée du profil. Claude Haiku 5.5 reste accessible uniquement via `openrouter-paid`. |
| Qwen 3.8 Flash, GLM 5.3 Flash, GPT-6 Luna, Muse Ember 1.1, gpt-oss-20b, Hy4 Flash | Configurés payants, **non testés, non qualifiés, autorisés comme sous-agents** | Ajoutés dans `openrouter-paid` avec les mêmes plafonds de contexte/sortie ; restaurés dans `allowedModels` le 27 décembre car jamais testés. Ne pas lancer de dépense sans accord budgétaire. GPT-6 Luna retenu car moins cher que Sol ; Hy4 reste sur le routeur générique OpenRouter, pas Pearl Research (non épinglable dans le profil et moins cher). |
| `openai/gpt-oss-20b` | **Retiré du profil le 29 décembre 2026** | Réponse vide (`EMPTY_RESPONSE`) sur la revue Qualité du run social Discord/Telegram. Retiré de `allowedModels` et de sa définition fournisseur, sauvegarde `cordis.patch.yml.bak-gpt-oss-20261229`. Les revues Qualité concernées ont été refaites avec Mistral 5 Flash. |

Le catalogue gratuit public comptait 18 modèles au 27 décembre : 12 présents ont été testés au
moins en sonde texte et 6 ne l’ont pas été. Sur ces 6, trois sont des modèles audio Google
Lyria (`google/lyria-3-clip-preview`, `google/lyria-3-pro-preview`, `google/lyria-4`) sans
appel d’outils : ils ne conviennent pas à un relecteur de code. Les trois candidats de
dialogue restants sont listés ci-dessus. Le catalogue bouge : revérifier les identifiants
avant de conclure qu’un modèle est indisponible ou qu’ils ont tous été testés.

**Tri définitif du 27 décembre 2026** : `openrouter/free` est conservé, dans les définitions
`openrouter-custom` comme dans `allowedModels`, à titre consultatif seulement. Les douze modèles
testés puis écartés ou inutilisables sont supprimés du profil, définitions comprises : les deux
Gemma, Nemotron 3 Ultra, ScaleDown Toolcall Fast, Liquid, GLM Latest, GLM 5.3 free, INTELLECT-4,
Particle-1, Lightning, Flint Latest et Claude Sonnet. Les modèles non testés restent autorisés :
les six payants (Qwen 3.8 Flash, GLM 5.3 Flash, GPT-6 Luna, Muse Ember 1.1, gpt-oss-20b, Hy4
Flash) et les trois gratuits (Nano Omni, Flint 1.1, ScaleDown Toolcall). La liste effective
compte 13 routes : DeepSeek Flash, `openrouter/free`, Nemotron 3.5 Super VL, ces trois gratuits,
Claude Haiku 5.5 et les six payants non testés.

### Règles de retrait appliquées

1. Une route qui échoue plusieurs fois avant réponse n'est plus une voix d'audit (Flint).
2. Un modèle qui inverse des verdicts factuels, cite un chemin faux ou ne se corrige pas après
   demande est écarté des rôles de décision (Liquid).
3. Un modèle qui surqualifie un durcissement en vulnérabilité exploitable, ou utilise un
   fichier non suivi comme preuve, n'est pas retenu pour le rôle Sécurité tant qu'il n'a pas
   réussi un nouveau test contrôlé (Lightning sur SOC-02).
4. Un modèle qui ne lit pas exactement les lignes demandées n'est pas qualifié pour un audit
   outillé (INTELLECT-4 et Particle-1 à leur premier essai).
5. Un 429, un timeout ou une coupure est noté comme abstention, jamais comme accord. On ne
   remplace pas discrètement un modèle manquant par le même modèle que les autres rôles : le
   repli DeepSeek est marqué « non indépendant ».
6. Un JSON invalide est renvoyé une fois à son auteur pour correction de forme, sans refaire
   l'analyse. S'il reste invalide, le rapport est rejeté ; le lead ne transforme pas en silence
   un JSON non conforme en preuve.
7. Un modèle payant n'est utilisé qu'avec une enveloppe explicite du propriétaire. Un test
   réussi ne vaut qualification que pour le rôle et le type de cas testés.
8. Un regard doit venir d'un modèle distinct de celui des autres rôles. Un alias ou une
   variante de la même famille ne compte pas comme un œil indépendant : le 29 décembre 2026,
   le propriétaire a refusé Hy4 Flash pour la Qualité parce que Hy4.1 Flash était déjà le
   Logique. Mistral 5 Flash a remplacé gpt-oss-20b pour les deux revues du jour.

## 3. Historique réellement exécuté

| Date | Cible | Méthode réellement appliquée | Sortie |
|---|---|---|---|
| 27 déc. | SOC-01, diff `e68298a..39c77f5` du social | Quatre revues aveugles v1 (Sécurité Nemotron Super VL, Logique et Qualité DeepSeek, Adversaire Flint puis repli DeepSeek après échec), puis contre-expertise croisée. | 6 constats Sécurité surqualifiés ; tous écartés ou requalifiés. LOG-01 de l'aperçu décoré réfuté pour le flux réel. 5 constats qualité confirmés, corrigés PR #2. |
| 27 déc. | SOC-02, `SecDailyBrief-social` au commit `f13250f` | Sonde ciblée en aveugle, pas le panel complet : d'abord Lightning gratuit, puis Claude Haiku 5.5 payant après échec du premier. | Lightning : constat majeur surqualifié + preuve `.git/config` non suivie. Haiku : `hardening minor` correct, citation `pages.py:31-32`, coût 0,0488 $. Corrigé PR #3 (`f303dcb`), 171 tests. |
| 27 déc. | SOC-03, social au commit `f303dcb` | **Pas de panel quatre voix** : lead DeepSeek et un seul relecteur indépendant DeepSeek Flash (`revue-soc03-cve`), avec sondes et tests du lead. | Validation stricte des identifiants CVE, deux tests rouges avant correctif. Corrigé PR #4 (`5db4a7c`), 173 tests. Ce passage est moins indépendant que le protocole v2 complet ; ne pas le présenter comme une revue multi-modèle. |
| 27 déc. | SOC-04 à SOC-06 | **À faire**. Pour SOC-04, évaluer d'abord les agents gratuits disponibles. | Non commencé. |

L'audit initial qui a créé les constats SOC-01 à SOC-06 était un sous-agent DeepSeek sur le
seul dépôt social, avant que le snapshot complet n'inclue le moteur. Ses constats sont des
hypothèses de départ, pas des verdicts.

## 4. Leçons à conserver

- **Capacité nouvelle d'abord.** Un sink qui accepte une entrée hostile n'est pas une
  vulnérabilité si aucun acteur ne peut fournir cette entrée dans le flux. Un attaquant qui
  peut déjà lire `env.cmd` ne gagne rien en héritant l'environnement de Git. Un lien https
  externe déjà permis ne devient pas une faille parce qu'on écrit `//hôte`.
- **Preuves suivies uniquement.** `.git/config`, `.git/hooks`, `site/`, les aperçus et les
  rapports antérieurs ne sont pas des preuves. Le fait que Git hérite de l'environnement se
  démontre avec un hook temporaire et un test, pas avec un fichier local ignoré.
- **La contre-expertise est indispensable.** La première passe v1 Sécurité a produit six
  « exploitable » ; tous sont tombés ou ont été requalifiés au second tour. Ne pas corriger
  sur la base d'un accord apparent.
- **La provenance du modèle est une variable du résultat.** DeepSeek frais a trouvé des
  constats qualité et des erreurs de raisonnement sur SOC-02 ; Lightning a surqualifié ;
  Haiku a été discipliné après correction de forme. Un modèle n'est pas « bon » pour toujours.
- **Les numéros de ligne changent.** Les prompts doivent contenir la révision cible et le
  relecteur doit relire le fichier au bon commit plutôt que recopier une prémisse du lead.
- **JSON strict.** Un modèle ajoute parfois des champs utiles mais hors schéma ; le validateur
  les refuse. Le retour au modèle sert à corriger la forme, pas à réécrire l'analyse.
- **Le budget n'est pas un plafond de tokens Harness.** `contextWindow` 80K et `maxTokens`
  8192 sont des garde-fous Harness. Un plafond fournisseur (clé `audit-secdailybrief`, 5 $
  quotidiens) est la protection monétaire. `maxRetries: 0` évite les relances facturées.
  Ne pas dépasser 100K d'entrée par requête Haiku, sinon son tarif passe au palier supérieur.
- **Les tests déterministes gratuits passent d'abord** : 173 tests sociaux, Ruff et gitleaks
  au dernier point ; Bandit, Semgrep, pip-audit et un navigateur headless restent à intégrer.

## 5. Reprendre dans une autre session

1. Lire `docs/HANDOVER.md`, `docs/AUDIT-LOCAL-V2.md`, `docs/audit-local-v2/PROMPTS.md`,
   `docs/audit-local-v2/constat-v2.schema.json`,
   `docs/audit-local-v2/contre-expertise-v2.schema.json`, puis ce journal.
2. Lire le handover à jour ; vérifier les HEAD et l’état propre des dépôts. Les documents
   plus récents que le commit audité sont des instructions de contrôle, pas des preuves.
3. Pour un diff : `python tools/audit_local_v2.py preparer ...` depuis la racine de
   l'application. Pour un cas ciblé sans diff (comme SOC-02/SOC-03), figer la révision et le
   périmètre par écrit ; ne pas réutiliser un ancien run comme s'il était neuf.
4. Exécuter la baseline gratuite. Puis, seulement si nécessaire, les sous-agents. Sauver les
   réponses dans un dossier de laboratoire sous `.tmp/audit-lab/`, pas dans le dépôt.
5. Faire valider les quatre JSON, envoyer les candidats à un relecteur autre que l'auteur,
   vérifier chaque citation, puis seulement corriger. Toute dépense payante est soumise au
   plafond du propriétaire.
6. Consigner le résultat : commits, tests, coûts, refus et réserves. Mettre à jour le handover.

Les prompts exacts du tour 1 sont la concaténation des « Règles communes », de la section de
rôle et des paramètres `BASE/TETE/RUN/BASELINE` ; le tour 2 reçoit les règles communes de
conduite, la section « Tour 2 » et son schéma. La version courante est **v2.5** dans
PROMPTS.md. Les modifications v2.1 sont issues des erreurs observées : distinction
instruction/preuve, un durcissement est un constat valide dans `findings`, schéma strict sans
clé en trop, numéros de ligne relus, abstention explicite d'un modèle limité et discipline du
lead.

La version **v2.2** (28 décembre 2026) précise : la sonde va dans `attack_path` (ou
`test_proposal`), jamais dans `evidence`, qui reste l'extrait exact du code suivi ; pour un
constat hors sécurité, `entry_point` et `attack_path` décrivent la fonction et le flux
concernés et `new_capability`/`existing_equivalent` valent « Sans objet (hors sécurité) » ; la
Sécurité couvre les échecs introduits, aggravés ou rendus atteignables ou exploitables par le
changement, y compris via du code préexistant ; le tour 2 rend un JSON strict conforme à
`contre-expertise-v2.schema.json`, avec un verdict par `target_id` et `ABSTENTION` pour un
modèle défaillant.

La version **v2.3** (28 décembre 2026) resserre le contrat : `TETE` et `reviewed_revision` sont
le SHA complet (40 ou 64 chiffres hexadécimaux) ; les identifiants font au moins cinq
caractères et commencent par `SEC-`, `LOG-`, `QUA-` ou `ADV-` ; les définitions de `category`,
`claim_type`, de la sévérité et de la confiance sont explicitées, de même que l'équivalence
(même acteur, même périmètre, préconditions identiques ou moins exigeantes) ; un test n'est
exécuté que localement, hors ligne et isolé, et un secret est remplacé par `[REDACTED]` ; le
schéma du tour 2 exige `new_claim_type` et `new_severity` dans chaque revue (`null` hors
`REQUALIFIE`, `new_claim_type` non nul pour `REQUALIFIE`). Le validateur
`tools/audit_local_v2.py` et ses tests sont alignés sur le SHA complet et les préfixes d'ID.

La version **v2.4** (28 décembre 2026) corrige les contradictions résiduelles : le lead vérifie
les paramètres et joint le schéma applicable avant tout envoi ; un relecteur bloqué
(paramètre manquant, SHA invérifiable) ne rend pas de JSON et répond en texte
`BLOQUE: <motif>`, traité comme rapport manquant ; le format du tour 1 (schéma des constats,
préfixes d'ID, trois constats) est explicitement remplacé par la section Tour 2 et son
schéma ; l'unicité des IDs est vérifiée par le lead avec le validateur ; « maximum trois
constats » vaut toutes sévérités confondues ; Ruff est lancé sans cache ni correction
(`ruff check --no-cache --no-fix`, `ruff format --check --no-cache`).

Elle ajoute les six **Consignes au lead** (section dédiée de PROMPTS.md) pour chaque
changement : comportement attendu décrit en français simple et validé avant de coder ;
étapes de vérification fournies ; résultats réels des tests et contrôles (« non vérifié »
sinon) ; aucun test ni contrôle supprimé ou assoupli sans accord explicite ; chaque constat
des relecteurs listé avec décision et motif, un rejet `critical`/`major` étant soumis au
propriétaire ; clôture en « vérifié / non vérifié / ce qui pourrait mal tourner ».

La version **v2.5** (28 décembre 2026) lève l'ambiguïté sur `evidence`. Lors du run SOC-05, les
quatre relecteurs (Sécurité, Logique, Qualité, Adversaire) ont d'abord rendu des `evidence`
recomposées avec étiquettes de fichiers/lignes, prose, plusieurs plages ou mélange de fichiers,
puis les ont corrigées après une demande unique. La consigne v2.4 disait « une citation » sans
exiger explicitement un seul bloc contigu : la v2.5 impose un seul extrait contigu du seul
fichier nommé dans `file`, copié exactement (indentation comprise), sans étiquette, guillemets
ajoutés, ellipse, prose, autre plage ni mélange de fichiers ; `line` désigne sa plage ; un
exemple bon/mauvais et un contrôle avant envoi sont ajoutés. Ce n'est pas un défaut propre à un
modèle.
Le validateur officiel `tools/audit_local_v2.py valider` relit désormais le fichier au commit
cible et rejette une `evidence` non littérale ; un test rouge avant le correctif couvre quatre
formes non conformes (étiquette, ellipse, fragment séparé, mélange de fichiers).

## 6. Clôture des runs SOC-04 à SOC-08 — état au 29 décembre 2026

- SOC-04 (PR sociale #8, merge `e5ffeca`), SOC-05 (PR #9, merge `9d79faa`), SOC-05b (PR #10,
  merge `0464971`), SOC-06 (PR #5, merge `2ceef19`), SOC-07 (PR #6, merge `0f3f656`) et SOC-08
  (PR #7, merge `70b10bb`) sont fusionnés. La CI sociale finale est verte sur `0464971`
  (287 tests, Ruff, politique des dépendances et outils de sécurité).
- SOC-04 a duré plusieurs cycles : quatre regards, delta, contre-expertise ciblée, puis micro-
  correctifs sur les valeurs NaN/infinies, les surrogates UTF-8, l'EPSS historique et les
  compteurs. Les constats `minor` ont été tranchés par le lead. Les décisions et limites
  restantes sont dans `SecDailyBrief-social/docs/DECISIONS.md`.
- SOC-05 puis SOC-05b ont été traités en Passe 1 allégée à quatre regards, sans Passe 2 : diff
  et baseline préchargés, budget de 4 à 6 appels d'outils, une seule correction puis vérification
  finale. Le résultat est une écriture atomique de tout le lot et, pour Bluesky, la reprise
  du texte exact mémorisé sous la même clé ; les alertes nouvelles forment un lot séparé.
- Le regard Qualité a d'abord été tenu par Mistral 5 Flash, puis par Copilot comme sous-agent.
  Copilot a rendu `findings: []` sur SOC-05 et SOC-05b sans sonde concrète. Décision du
  propriétaire : il est remplacé par `openai/gpt-oss-20b`, payant le moins cher non encore
  utilisé (0,03/0,13 $ par million de tokens) ; en cas d'échec, le lead prend le payant non
  encore utilisé le moins cher suivant. Ce premier passage de gpt-oss-20b reste à observer.
- Sécurité : Nemotron 3.5 Super VL ; Logique : Hy4.1 Flash ; Adversaire et contrôle décisif :
  Muse Ember 1.1. Les routes OpenRouter configurées refusent `reasoning_effort` ; le tool
  `subagent` n'expose pas `maxSteps`/`maxTurns`. Le prompt caching n'a pas été mesuré et n'est
  pas présenté comme un gain acquis.
- Les tests application et moteur ont été rejoués le 29 décembre : 912 tests application
  (886 passed, 26 skipped) et 568 tests moteur (564 passed, 4 skipped) après correction des
  alertes CodeQL de qualité et leur audit à quatre regards. La suite sociale finale compte
  287 tests.
- Suivi du même jour : ouverture publique des trois dépôts à historique propre, scan des
  données privées, reconstruction et republication des pages/exemple du social effectués.
  CodeQL est actif sur l'application et le moteur ; les 3 et 5 alertes de qualité sont
  corrigées, aucune alerte n'est ouverte. Restent ouverts : backlog de fond explicitement
  différé (3A) et limites X/états legacy de SOC-05b documentées et non corrigées
  automatiquement.
- Le backlog de fond reporté comprend notamment : mesures sur deux semaines des sources
  silencieuses et du cache HTTP, sémaphores par hôte, manifeste de source strict et harnais de
  fixtures, typage/fuzzing, manifeste de mise à jour signé et téléchargement vérifié, préflight
  de release, installation vérifiée/retour arrière, reproductibilité Linux, signatures de tags,
  Authenticode, OCI, `RunState`, revue du modèle de menace et décisions sur de nouvelles
  sources. Voir `A-FAIRE-EXAMINER-CHOISIR.md` pour les cases et les décisions.
- Les prompts ne sont pas parfaits : surveiller surtout la tendance à surqualifier, à citer
  des artefacts non suivis, à oublier les constats de durcissement dans `findings`, et à
  produire des clés JSON hors schéma. Toute nouvelle dérive doit être ajoutée à ce journal et,
  si elle est mécanisable, au validateur ou à un test.

## 7. Audit de rattrapage — correction CodeQL de qualité (29 décembre 2026)

- La correction initiale des cinq alertes CodeQL de qualité avait été poussée sans la passe à
  quatre regards. Le propriétaire l'a relevé ; l'audit a été conduit après coup sur le diff
  moteur `7bef07c..29d3f3a`, run `2026-12-29-codeql-qualite-moteur`.
- Quatre rapports validés : Sécurité Nemotron 3.5 Super VL, Logique Hy4.1 Flash, Qualité
  `openai/gpt-oss-20b`, Adversaire Muse Ember 1.1 ; lead DeepSeek. Une seule passe, aucun
  second tour.
- Constats : LOG-001 (`minor`, `functional_defect`) et QUA-1 (`minor`, `quality`) portaient sur
  la non-transitivité de l'égalité mixte de `CirclStats` avec un `dict` ; QUA-2 (`info`,
  `quality`) relevait l'absence de test du contenu du mapping. Sécurité et Adversaire n'ont
  rendu aucun constat.
- Décisions du lead : les trois constats sont acceptés et corrigés dans le commit moteur
  `d171eef`, avec trois tests ajoutés (symétrie, contenu du mapping, même état). Aucune Passe 2
  n'était requise (`minor`/`info` uniquement). Après correctif : 568 tests moteur (564 passed,
  4 skipped), Ruff et `_check_veille.py` verts, CI `Vérifier` run 52543995421 et CodeQL run
  52543995433, zéro alerte ouverte. Application ré-épinglée sur `d171eef` (commit `3806f5e`),
  CI tests run 52545290414 et CodeQL run 52545290448, zéro alerte.
- Leçon : la porte à quatre regards s'applique aussi aux corrections de qualité et de
  CodeQL ; un test vert et une analyse statique propre ne remplacent pas la relecture
  indépendante. La porte doit précéder le push.

## 8. Clôture de la release 1.0.1, Social et aide README (29 décembre 2026)

- **Release 1.0.1.** Run de revue `2026-12-29-release-1.0.1-app`, validé avec 3 constats
  (Sécurité 0, Logique 1 `minor`, Qualité 1 `info`, Adversaire 1 `minor`), sans `critical` ni
  `major`. Le tag annoté `v1.0.1` a été poussé et le workflow `release` (run 52551395319) a
  publié la release le 29 décembre 2026 à 15:26:53 UTC. Le premier essai a échoué sur le job
  `linux` (504 de l'API GitHub en vérifiant l'origine du moteur), puis la relance des jobs en
  échec a été verte : `revue`, `sbom`, `windows`, `linux`, `publier`. Les quatre archives, le
  SBOM et `SHA256SUMS` sont publiés ; les six attestations Sigstore ont été vérifiées.
- **Procédure de vérification locale de la release.** Télécharger l'archive dans le dossier de
  vérification dédié, extraire le zip, le supprimer, conserver seulement le dossier
  applicatif. Pour 1.0.1, le dossier `D:\SecDailyBrief\SecDailyBrief-1.0.1-win64` a été comparé au zip :
  1 626 fichiers, 0 écart ; l'exécutable porte le SHA-256
  `70c6398b585b06ad50f8176da1cb087b253a1a1fdd9f4cb4dcd79ac972968fd4`. Le run de contrôle
  `SecDailyBrief.exe --preview`, avec les données réelles, s'est terminé avec le code 0 :
  mode `preview`, statut `preview_written`, 204 sources tentées, 204 réussies, 0 erreur,
  0 livraison ; le journal confirme `nothing sent, state untouched`. Les avertissements de
  flux ont été suivis de reprises automatiques. Les archives téléchargées ont ensuite été
  supprimées. Rapport local : `.tmp/release-verification/verification-1.0.1.md`.
- **Social — Discord et Telegram.** Run `2026-12-29-social-discord-telegram`, revue sur
  `eb7dc8a..70d94c7`, validée avec 5 constats (Sécurité 0, Logique 0, Qualité 3, Adversaire
  2). Corrections : `b82f7ff` (identifiant Discord borné, exceptions de transport brutes) et
  `f65c151` (configuration Telegram partielle refusée avant écriture, couverture du digest,
  métadonnées du paquet). Le premier rapport Qualité, produit par Hy4 Flash, a été remplacé
  par celui de Mistral 5 Flash à la demande du propriétaire, car Hy4.1 Flash était déjà le
  Logique ; ce rapport remplacé est conservé hors `round1`. Suite sociale complète :
  **341 passed**, Ruff vert. La CI de branche (run 52560044537) et les contrôles de la PR
  #1 sont verts ; la PR est fusionnée dans `main` par le merge `4a3a0cf` et la CI
  post-fusion (run 52560722557) est verte.
- **Aide des canaux dans le README.** Run `2026-12-29-app-aide-readme-canaux`, revue sur
  `5533e47..3dcaf96`, validée avec 7 constats (Sécurité 0, Logique 1, Qualité 3, Adversaire
  3). Corrections : `83ecb56` (libellés réels « Tester … », cinq anciennes ancres conservées,
  test de documentation renforcé) et `9b46366` (commentaire Telegram devenu faux). Suite
  applicative : **913 tests** (local Windows 887 passed/26 skipped ; CI Windows 888/25,
  Linux 904/9), Ruff vert. CI `tests` run 52560188800 et CodeQL run 52560188829 verts sur
  `9b46366`, zéro alerte ouverte. La branche d'aide a été fusionnée par avance rapide sans
  PR après CI de branche verte, puis la CI/CodeQL de `main` a été vérifiée : c'est un écart
  au rituel PR, à ne pas répéter.
- **Modèle.** `openai/gpt-oss-20b` a été retiré du profil après une réponse vide ; Mistral 5
  Flash a effectué les deux revues Qualité. Le propriétaire a rappelé qu'un modèle de la
  même famille que celui d'un autre rôle ne constitue pas un regard distinct.

## 9. Hashtag, BlueSky et règle de dépôt (29 décembre 2026)

- **Hashtag et partage.** Moteur PR #1 (`0dad1a8`, merge `67f6952`) : en-tête
  `🚨 New #Cybersecurity alerts`, partage quotidien et d'alerte recomposés sur le gabarit
  d'alerte, pas de ligne finale ; Social PR #2 (`48b9d45`, merge `6d79e18`) : même en-tête
  sur X, Bluesky, Discord et Telegram. CI moteur 566 tests (564/2), Social 341, Ruff vert.
  Changement de texte sans nouvelle surface : pas de run à quatre regards.
- **BlueSky moteur.** Run `2026-12-29-engine-bluesky-alertes`,
  `67f6952..9d13248` : 3 constats mineurs (Logique 1 durcissement, Qualité 1, Adversaire 1),
  Sécurité 0. Décisions : retry générique documenté ; compteur conservateur documenté et
  testé ; mot de passe normalisé ; repli `None` au lieu d'une `AssertionError` ;
  limitation à `bsky.social` documentée. Corrections `2ef6991`, PR #3 fusionnée `327d5da`.
  La PR #2 avait été fusionnée avant la porte : écart de procédure, à ne pas répéter.
- **BlueSky application.** Run `2026-12-29-app-bluesky-alertes`,
  `21a3abc..6801bc5` : 5 constats (Qualité 2, Adversaire 3), Sécurité 0, Logique 0.
  Décisions : test de canal dédié conservé et documenté ; révocation des identifiants
  corrigée ; mot de passe normalisé et repli propre reportés dans le moteur ; limitation
  `bsky.social` documentée dans les neuf langues. Corrections `b4cfdc4`, ré-épinglage
  `327d5da`, PR #2 fusionnée `13a56a2`. Aucun `critical`/`major`, pas de Passe 2.
  Tests : app 917 (local 891/26, CI Windows 892/25, Linux 908/9), moteur 583 (local 579/4,
  CI 581/2), Social 341.
- **Dépôts.** 1.0.1 déplacé dans `D:\SecDailyBrief\SecDailyBrief-1.0.1-win64`. Build local
  non publié `13a56a2` déposé dans
  `D:\SecDailyBrief\SecDailyBrief-1.0.1-non-publie-2026-12-29` ; `--preview` : mode preview,
  204/204 sources, 0 erreur, 0 livraison, `nothing sent, state untouched`. L'ouverture
  graphique de 1.0.1 a réussi ; le clic aperçu n'a rien montré car le processus CUA n'hérite
  pas de la variable utilisateur (il lit `%APPDATA%`) : aperçu interactif à refaire.
  La règle est inscrite dans `AGENTS.md`, `docs/RELEASE.md` et le handover.

## 10. Divulgations officielles d'incident (29 décembre 2026)

- **Déclencheur.** Le billet Google « Unauthorized exfiltration from a testing environment »
  (Gemini 4 Hydrogen/Carbon) du 29 décembre 2026 n'a pas déclenché d'alerte : Google
  Security Blog n'était pas dans `sources_alerte()`, et le lien déjà vu via
  Ransomware.live (score 4) l'emportait sur la copie Google (score 5). Le propriétaire a
  choisi l'option 2 : un canal d'alerte pour les divulgations officielles, sans corriger
  la logique générale de dédoublonnage par lien. Il a demandé que Muse Ember 1.1 fasse
  partie des quatre relecteurs et a fourni les pages SEC officielles, avec un filtrage
  par mots-clés côté moteur.
- **Livraison.** Moteur PR #5, branche `divulgations-incidents-officiels`, merge
  `dd321b8` (commits `8614a23`, `86b4e6d`, `c83a47d`, `28895e1`, `1e6db41`) ; application
  PR #10, merge `a98eb45`, ré-épinglée sur `dd321b8`. Sources officielles ajoutées au mode
  alerte : Google Security Blog, Microsoft Security, AWS Security Blog, Apple Security
  Research, OpenAI News et SEC EDGAR 8-K (Item 1.05) ; flux OpenAI et EDGAR ajoutés au
  catalogue. Le drapeau `incident_officiel` dispense du seuil, trie avant `ALERT_MAX` et
  survit aux fusions par lien et par CVE ; en mode alerte la copie officielle gagne un
  doublon de lien, le quotidien garde son ordre. Compteurs : 208 sources (191 RSS + 17 API),
  206 tentées, 201 par défaut.
- **Runs validés dans `D:\Security Code GitHub\.tmp\audit-lab\v2-runs\`.** Quatre regards à
  chaque tour : Sécurité Nemotron 3.5 Super VL, Logique Hy4.1 Flash, Qualité Mistral 5
  Flash, Adversaire Muse Ember 1.1 ; lead DeepSeek.
  1. `2026-12-29-engine-incidents-officiels` (`f03a004..8614a23`) : 8 constats (Sécurité 1,
     Logique 2, Qualité 2, Adversaire 3), dont 3 majeurs : filtre EDGAR nu `1.05` (ADV-1),
     divulgations coupées par `ALERT_MAX` (LOG-01), copie officielle perdue au
     dédoublonnage (LOG-02). SEC-01 (`vulnerability_candidate`) : refusée comme
     vulnérabilité (contournement du seuil voulu, sources officielles de confiance), refus
     confirmé en Passe 2 par le relecteur Sécurité et par le Logique. Corrections
     `86b4e6d`.
  2. `2026-12-29-engine-incidents-officiels-passe2` (`8614a23..86b4e6d`) : 8 constats
     (Sécurité 1, Logique 1, Qualité 3, Adversaire 3), tous mineurs ; les majors
     précédents sont confirmés corrigés. Corrections `c83a47d`.
  3. `2026-12-29-engine-incidents-officiels-final` (`86b4e6d..c83a47d`) : 8 constats
     (Sécurité 0, Logique 3, Qualité 2, Adversaire 3), dont ADV-F-02 majeur (formulations
     « we have identified », adjectif intercalé manquées) ; corrigé dans `28895e1` avec
     les autres cas limites.
  4. `2026-12-29-engine-incidents-officiels-cloture` (`c83a47d..28895e1`) : 7 constats
     (Sécurité 0, Logique 2, Qualité 2, Adversaire 3), tous mineurs (contraction
     `we've been investigating`, `ransomware` après investigating, négation EDGAR, pluriels
     des compléments tiers), corrigés dans `1e6db41` ; le lead a tranché les mineurs et
     rejoué la suite.
- **Incidents d'audit.** Le validateur a rejeté le rapport Sécurité de clôture pour un
  champ `$schema` en trop et un `evidence` de Qualité qui ajoutait `ransomware` à une ligne
  du code. Les deux auteurs ont corrigé leur rapport une fois ; les runs ont ensuite été
  validés. Aucun modèle n'a été retiré. Le dernier commit `1e6db41` n'a pas fait l'objet
  d'un nouveau run à quatre regards : ses correctifs sont des `minor` tranchés par le lead
  (règle du protocole) et couverts par les tests.
- **Contrôles.** Moteur : 590 passed / 4 skipped, Ruff vert ; CI `Vérifier` et CodeQL verts
  sur `1e6db41` puis sur `dd321b8`, 0 alerte Code Scanning. Application : 892 passed / 26
  skipped, Ruff vert, `relire_tests.py --exceptions` 101 acceptés / 0 nouveau,
  `bump_version.py --check` cohérent ; PR #10 tests/secrets/dépendances/CodeQL verts.
  `gitleaks` : aucune fuite sur les plages ajoutées ; scan des lignes ajoutées (e-mails,
  IPv4, chemins utilisateur, jetons) : rien trouvé. Sonde en direct du 29 décembre 2026 en
  lecture seule sur le flux Google : l'article réel est collecté, marqué
  `incident_officiel` (score 5), retenu par `preselect` et `choose_alerts` ; aucun envoi.
- **Limites.** ~~SEC EDGAR répond 403 depuis cet environnement~~ — **levée le 1er janvier
  2027** : le 403 venait d'un `User-Agent` non déclaré, pas du réseau ; la SEC accepte
  `SecDailyBrief/1.0 (contact@…)` et refuse le navigateur imité comme l'agent portant l'URL
  du projet (mesure, cinq agents). Corrigé au moteur et vérifié en direct (200, 100
  entrées) ; la source lit désormais la recherche plein texte sur une plage de dates, la
  fenêtre de `getcurrent` ne couvrant que 1 h 28. Anthropic n'a pas de RSS officiel ;
  détection heuristique par
  mots-clés (formulations rares possibles, faux positif résiduel borné aux sources
  officielles) ; tout déposant EDGAR 8-K est traité comme source officielle, périmètre
  demandé ; cinq divulgations officielles ou plus dans un passage peuvent remplir
  `ALERT_MAX`. Aucun build n'embarque encore `dd321b8` : les tâches planifiées restent sur
  l'ancien moteur tant que le propriétaire ne demande pas un build et un repointage.

## 11. Plafond d'alertes à dix et build local (29 décembre 2026)

- **Demande du propriétaire.** Après le canal des divulgations officielles, cinq
  divulgations pouvaient remplir les cinq places de `ALERT_MAX`. Le propriétaire a demandé
  de monter à 10 et de retenir l'idée d'un canal « presse/incident » pour plus tard.
  `ALERT_MAX` passe de 5 à 10 par défaut et `.github/workflows/alerte.yml` passe à 10 ;
  le même plafond borne les alertes ordinaires et Orca.
- **Audit.** Run `2026-12-29-engine-alert-max-dix` (`dd321b8..d543df2`) : 2 constats
  mineurs (Logique 1, Qualité 1) : le test du défaut `ALERT_MAX == 10` échoue si
  `ALERT_MAX`/`ALERTE_MAX` est défini dans l'environnement. Corrigé par `ea1d52e` : le
  défaut est lu dans un sous-processus sans ces variables, et les surcharges
  `ALERT_MAX=7` / `ALERTE_MAX=8` sont couvertes séparément. Sécurité 0, Adversaire 0.
  Moteur PR #6, merge `5fb0b28` ; application PR #13, merge `0e82bff`. Moteur :
  **591 passed, 4 skipped** ; Ruff vert ; CI et CodeQL verts, 0 alerte. Application :
  **892 passed, 26 skipped**, Ruff vert, `relire_tests.py` 101/0, `bump_version --check`
  cohérent (1.0.1).
- **Note de test.** La suite applicative a d'abord échoué avec un dossier temporaire
  `app-alertmax` : le test `test_le_lanceur_travaille_dans_l_etat_propre_a_l_edition`
  passe le mot de passe factice `x`, et `_masquer` masque toute ligne qui contient `x`
  (dont le chemin courant). Rejouée avec un dossier sans `x` : 892 passed, 26 skipped.
  Fragilité préexistante, hors du lot fonctionnel ; à durcir séparément.
- **Build local non publié.** Construit depuis l'application `0e82bff` (moteur `5fb0b28`)
  et déposé dans
  `D:\SecDailyBrief\SecDailyBrief-1.0.1-non-publie-2026-12-29-divulgations-incident`
  (1 578 fichiers, 0 écart avec la sortie de build ; exe SHA-256
  `07feba270fdec2046c0fa7a0e190a1867668fe8f48103c671a99c0bb591e759d`). Moteur embarqué
  vérifié (SHA-256 `9d4a3f...`, `ALERT_MAX=10`). `--preview` CLI avec
  `SECDailyBrief_DATA=D:\SecDailyBrief-data` : code 0, mode preview, 206 tentées,
  205 ok, 1 erreur (SEC EDGAR bloqué), 2 désactivées, `deliveries: []`, journal
  `nothing sent, state untouched`. L'ouverture graphique CUA a réussi ; le clic
  « Voir un aperçu » n'a pas produit d'aperçu visible (le processus CUA n'hérite pas de
  `SECDailyBrief_DATA`). Cette ouverture a aussi déclenché la migration automatique des
  trois tâches Ready vers le nouvel exécutable (XML modifiés à 21:49:56–57) ; elles ont
  été rétablies aussitôt vers le premier build. Aucun tag, aucune release ; les tâches
  planifiées restent sur l'ancien build dans l'attente de la décision du propriétaire.
- **Idée retenue.** Canal presse/incident distinct pour The Hacker News, BleepingComputer
  et Krebs on Security (déjà catalogués au rapport quotidien), avec une classification
  séparée du filtrage stack/CVE. Noté pour plus tard dans
  [A-FAIRE-EXAMINER-CHOISIR.md](A-FAIRE-EXAMINER-CHOISIR.md), non intégré en alerte.

## 12. Garde-fou de migration des tâches planifiées (29 décembre 2026)

- **Déclencheur.** Ouvrir le build local non publié `...divulgations-incident` a de nouveau
  repointé les trois tâches Ready vers son exécutable, après la consigne du propriétaire
  de décider plus tard du repointage. Le comportement venait de l'appel global à
  `_programmer` dans `_migrer_taches`. Le propriétaire a validé le plan de garde-fou et
  les tests avant le code.
- **Livraison.** Branche `garde-taches-planifiees`, commits `7b7b716`, `3923a6a`,
  `c1cc142`, `24fc8ac` ; PR #15 fusionnée par merge commit `4ff43b5`. Migration silencieuse
  réservée aux tâches legacy (interpréteur console Windows ou `--moteur`) et aux
  exécutables absents ; confirmation explicite en neuf langues pour un autre exécutable
  valide, avec ancien chemin, nouveau chemin et tâches. Refus sans effet ; acceptation
  limitée aux tâches annoncées après relecture de leur commande. Plus de création de tâche
  absente, plus d'appel à `_programmer`, plus de nettoyage des éditions orphelines au
  démarrage. XML Windows limité à `Command`/`Arguments` avec une seule action `Exec` ;
  unité Linux limitée à l'`ExecStart` avec un seul `ExecStart` ; déclencheurs et timer
  conservés. État `incertain` sur erreur de statut, résolution `PATH`, restauration
  systemd en cas d'échec de rechargement.
- **Runs validés (quatre regards à chaque tour).** Sécurité Nemotron 3.5 Super VL,
  Logique Hy4.1 Flash, Qualité Mistral 5 Flash, Adversaire Muse Ember 1.1 ; lead DeepSeek.
  1. `2026-12-29-app-garde-taches` (`4bf3ea2..7b7b716`) : 7 constats (Sécurité 0, Logique 2,
     Qualité 2, Adversaire 3), dont 1 majeur QUA-001-GT (OSError de stat assimilée à une
     disparition). Preuve de QUA-002-GT corrigée par son auteur après rejet du validateur.
     Corrigé dans `3923a6a`.
  2. `2026-12-29-app-garde-taches-passe2` (`7b7b716..3923a6a`, Passe 2 du majeur) :
     7 constats (Sécurité 0, Logique 2, Qualité 2, Adversaire 3) ; le majeur précédent est
     confirmé corrigé. Trois défauts mineurs réels corrigés dans `c1cc142` : une exception
     du premier `daemon-reload` échappait à la restauration, l'erreur d'écriture n'était
     pas reprise dans le message, les chiffres Unicode étaient acceptés dans le suffixe
     Python. LOG-1167-GT2 refusé comme défaut fonctionnel (la reconnaissance des noms
     console `.exe` est indépendante de la plateforme ; la baseline était imprécise sur
     `python3.12.exe` sous Linux). ADV-02-GT2 accepté autrement : la relecture précède
     immédiatement l'écriture, sans comparaison-échange atomique disponible dans les API
     du planificateur ; la fenêtre étroite résiduelle est documentée.
  3. `2026-12-29-app-garde-taches-final` (`3923a6a..c1cc142`) : 2 constats mineurs
     (Logique 1, Qualité 1), même cause : l'assertion « refus » était déjà satisfaite par
     le texte « rechargement refuse ». Corrigé dans `24fc8ac` par le marqueur disjoint
     « ecriture interdite ». Sécurité et Adversaire : aucun constat. Le dernier commit ne
     change qu'une assertion de test, non rejouée par un quatrième tour.
- **Contrôles et CI.** Local Windows sur `24fc8ac` : **915 passed, 26 skipped** (chemin
  temporaire sans `x`), Ruff vert, `relire_tests.py --exceptions` 103/103 et 0 nouveau,
  `bump_version.py --check` cohérent (1.0.1), gitleaks sur les quatre commits sans secret.
  PR #15 verte : tests Windows/Linux, dépendances, secrets et CodeQL. Après fusion :
  `tests` run 52624850299 (Windows 916/25, Linux 932/9) et `CodeQL` run 52624850258 verts
  sur `4ff43b5`, 0 alerte Code Scanning ouverte. Non vérifié : planificateurs réels,
  boîte Tk, permissions réelles et `daemon-reload` réel en erreur.
- **Build local non publié.** Construit depuis `main` `4ff43b5` (moteur `5fb0b28`) et
  déposé dans
  `D:\SecDailyBrief\SecDailyBrief-1.0.1-non-publie-2026-12-29-divulgations-incident-garde-taches`
  (1 578 fichiers, 0 écart). Exe 7 461 475 octets, SHA-256
  `2cd842517bf303941c3bbf12266cb8e80b83acf8f01f778668e16ddbcda3157a` ; archive `win64`
  SHA-256 `8f49e9eb3506c74c718dc9cc06aa72c5e627c1dfd4d952db31ff62e664b94f68` ; moteur
  embarqué SHA-256 `9d4a3f...` identique à l'épingle. `--preview` CLI avec le dossier de
  données réel : code 0, mode `preview`, 206 tentées, 205 OK, 1 erreur EDGAR connue,
  2 désactivées, 0 livraison, journal `nothing sent, state untouched`. L'interface
  graphique n'a pas été ouverte. Les tâches restent sur l'ancien build local ; le
  repointage n'est pas décidé.

## 13. Release 1.0.2 (29-30 décembre 2026)

- **Accord et préparation.** Le propriétaire a explicitement autorisé la publication en
  **1.0.2** le 29 décembre 2026, après avoir été informé qu'aucun correctif critique ne
  l'imposait. Branche `release-1.0.2`, commit de préparation `271f3d3` (version aux cinq
  emplacements, CHANGELOG cumulatif, README, `docs/TESTS.md` et test des compteurs alignés),
  PR #17. Le propriétaire a été prévenu que la publication ne repointe pas les tâches de la
  machine et que l'application locale reste séparée.
- **Revue de release.** Run `2026-12-29-release-1.0.2-app` (`5533e47..271f3d3`) : six
  constats validés (Sécurité 0, Logique 2, Qualité 2, Adversaire 2), aucun `critical` ni
  `major`. Le rapport Logique a d'abord été refusé par le validateur pour un `claim_type`
  hors contrat ; son auteur l'a corrigé en `quality`. Cinq constats documentaires réels
  (CHANGELOG annonçant la publication avant le tag, backlog encore en 1.0.1, total de tests
  du handover) ont été corrigés dans `a5033b5`. ADV-01-R102 (migration silencieuse des
  tâches legacy) a été refusé : ce comportement est la spécification validée du garde-fou,
  testée et déjà documentée. Contrôle final `2026-12-29-release-1.0.2-final`
  (`271f3d3..a5033b5`) : **0 constat** dans les quatre rapports validés. Les décisions sont
  dans le `decision-lead.md` du run.
- **Publication.** PR #17 fusionnée par merge commit `3bb467ce2f5b8d0c4cd83fb52d56eb76d397019a`.
  Tag annoté `v1.0.2` posé par `tools/etiqueter.py` avec l'arbre relu
  `5ec7710ca52fbfd933b0d54f8d14ec1531000f8d`, le commit relu
  `a5033b58e0bfe5a364d6124bd9299dc7e0fa0952` et le verdict `aller` des quatre regards
  (Nemotron 3.5 Super VL, Hy4.1 Flash, Mistral 5 Flash, Muse Ember 1.1 ; lead DeepSeek).
  Workflow `release` run **52633445885** vert sur `revue`, `windows`, `linux`, `sbom` et
  `publier` ; la release GitHub est publiée le **29 décembre 2026 à 23:09:14 UTC**, non
  brouillon et non préversion. Quatre archives, SBOM CycloneDX et `SHA256SUMS` sont
  attachés ; les six attestations Sigstore sont vérifiées. CI `main` sur le merge : `tests`
  run 52633386851 et `CodeQL` run 52633386755 verts ; 0 alerte Code Scanning ouverte sur
  l'application et le moteur ; aucune notification non lue.
- **Contrôles avant tag.** Suite locale : 941 tests (915 passed/26 skipped, chemin
  temporaire sans `x`) ; CI PR #17 : Windows 916/25, Linux 932/9 ; docs 10 passed ; Ruff
  vert ; cliquet 103/103 ; `bump_version.py --check` 1.0.2 ; moteur `5fb0b28` vérifié
  hors ligne et par réseau ; wheel 1.0.2 smoke-testée dans un venv propre ; gitleaks sans
  secret. `audit_sortie.py` et `--reseau` lus : aucune contradiction documentation/code,
  reprises réseau et erreurs historiques, SEC EDGAR 403 connu, sept sources sans nouvel
  article au-delà de 45 jours et deux sources muettes avec le réseau (EDGAR, Fortinet
  Threat Research) ; limites préexistantes, décision de non-blocage.
- **Vérification après publication.** Tous les actifs téléchargés, `SHA256SUMS` recoupé et
  six attestations Sigstore vérifiées. Archive Windows normale extraite dans
  `D:\SecDailyBrief\SecDailyBrief-1.0.2-win64` : 1 626 fichiers identiques au ZIP, exe
  7 454 447 octets version 1.0.2.0, SHA-256
  `68fad52d945b6007d5fc8e9ff898f6b88557113acc3b555bb4b039d09ca12d59`, moteur embarqué
  SHA-256 `9d4a3f...` conforme. `--preview` CLI réel : code 0, mode preview, 206 tentées,
  205 OK, 1 erreur EDGAR, 2 désactivées, 0 livraison, journal
  `nothing sent, state untouched`. Actifs téléchargés supprimés après comparaison.
- **Limite ouverte.** L'aperçu graphique de la release 1.0.2 n'a pas pu être exercé : la
  demande d'accès Computer Use a expiré sans réponse avant le lancement. Aucun processus
  n'a été laissé ouvert et les tâches restent sur `...divulgations-incident` ; l'aperçu
  interactif reste à refaire dans une session utilisateur normale. Les envois réels,
  planificateurs réels et restauration systemd réelle restent non exercés.

## 14. DOCTYPE HTML et contrôle vnu optionnel (30 décembre 2026)

- **Origine.** L'essai local du Nu Html Checker `validator/validator` 26.12.22 (MIT) sur
  `preview.html` et `rapport.html` ne relevait qu'une erreur sur chacun : l'absence de
  `<!DOCTYPE html>`. Le propriétaire a autorisé uniquement ce correctif et un contrôle vnu
  optionnel en CI. vnu est un outil de conformité HTML, jamais une source de veille ni une
  corroboration.
- **Moteur — PR #7, merge `215e0be`.** `render_html()` commence par `<!DOCTYPE html>` ; test
  ajouté dans `tests/test_veille.py`. Le test optionnel `tests/test_vnu_html.py` est ignoré
  sans `VNU_BIN` ; fourni par le workflow **manuel** `vnu.yml`, il valide un rapport
  représentatif avec `vnu --errors-only --format json --stdout`. Le workflow ne contient
  aucun secret, a `contents: read`, télécharge `vnu.linux.zip` depuis la release officielle
  et vérifie son SHA-256
  `3b43462f997404c67e1d8f2f0c7e86029fbe7bed9c065f35617237165b25f6e8` (version 26.12.22).
  Run manuel sur `main` : **52698346440**, vert sur Linux. Avant correction, les deux
  rapports réels n'avaient que l'erreur DOCTYPE ; le test passe localement avec le binaire
  Windows. Suite moteur : **592 passed, 5 skipped** ; `_check_veille.py` OK ; `Vérifier`
  run 52698318461 et CodeQL run 52698318510 verts après fusion.
- **Application — PR #19, merge `4f3753a`.** Ré-épinglage sur `215e0be` (`vendor/veille.py`
  564 335 octets, SHA-256
  `1f45c5a6000b2a53fe32917cce10aaf957d08ecae1cc396ce8d2be10ae4eb28d`), lien README mis à
  jour, `CHANGELOG` en `Unreleased`, test documentaire des rubriques ajusté sans retirer de
  contrôle. Le test de compatibilité
  `test_la_copie_vendorisee_declare_le_doctype_html` était **rouge** sur l'ancien moteur et
  est **vert** après le repin. Suite application : **916 passed, 26 skipped** (942 tests) ;
  CI PR #19 Windows 917/25, Linux 933/9 ; tests documentaires 10 passed ; Ruff vert ;
  cliquet 103/103 ; version 1.0.2 cohérente. `fetch_engine.py --verify` et `--reseau` OK.
- **Revue et clôture.** Run `2026-12-30-engine-doctype-vnu` (`5fb0b28..ee4b192`) : quatre
  rapports validés, **0 constat**. Run `2026-12-30-app-doctype-vnu`
  (`f7ffb4f..90aebb0`) : quatre rapports validés, **0 constat**. Aucun `critical`, `major`
  ou `vulnerability_candidate`, pas de Passe 2. CI post-fusion application sur `4f3753a` :
  `tests` run 52699732823 et CodeQL run 52699732836 verts ; 0 alerte Code Scanning ouverte
  sur l'application et le moteur. Aucun changement de version, aucun tag et aucune release
  1.0.3 : les deux changements restent dans `Unreleased`.

## 15. Pages Sociales, liens d’alertes et tâche de page seule (30 décembre 2026)

- **Origine et réparation immédiate.** Le lien
  `https://itsanewborn-git.github.io/SecDailyBrief/social/2026-12-30.html#alerte-CVE-2026-60004`
  répondait 404. Les données et le rapport du 30 existaient, mais les deux tâches Social
  historiques étaient **Disabled** depuis le 25 ; aucune page du 30 n’avait été publiée. La
  page et l’index ont été reconstruits depuis `alertes_publiees.json` et publiés seuls sur
  `gh-pages` (`bbbd60c`, 7 alertes), sans post ni écriture de `state/publications.json`. Une
  alerte livrée à 08:21 a ensuite été rattrapée par le nouveau mode (`gh-pages` `2a4fcde`,
  8 alertes, index 19→30).
- **Changement Social — PR #4, fusion `309a99a`.** Commits `c399bd1`, `6779575`, `edf65e4`,
  `65a403d`, `b397280`. La commande `pages` publie la page du jour et l’index sur `gh-pages`
  sans charger `env.cmd`, sans client de réseau social et sans état d’idempotence. Elle valide
  les dates de l’index, préserve une page complète quand le rapport devient illisible en
  poursuivant l’index et la publication, reconnaît les pages d’annonce héritées, reprend un
  commit local après un échec de push, avance par fast-forward un clone seulement en retard et
  recalcule alors l’index avec les pages distantes. Le lanceur `outils/tache_pages.cmd` ne
  charge aucun secret. Suite Social : **357 passed**, Ruff vert, gitleaks sans fuite. CI PR #4
  run `52710020746` et CI post-fusion `main` run `52710698970` vertes.
- **Run `2026-12-30-social-pages-seules` (`46facbc..c399bd1`).** Quatre rapports validés :
  **7 constats** (Sécurité 0, Logique 1 majeur, Qualité 3 dont 2 mineurs et 1 information, Adversaire
  3 dont 1 majeur). Acceptés et corrigés dans `6779575` : page complète préservée quand le
  rapport devient illisible (LOG-001, ADV-03) ; commit local repoussé après un échec de push
  (ADV-02) ; noms de dates invalides ignorés dans l’index (ADV-01) ; dossier de sortie non
  créé sans contenu (QUA-DOC-001) ; inventaire de commandes du module complété (QUA-DOC-002).
  **Refusé** : factorisation des trois lanceurs CMD (QUA-MAIN-001) — le lanceur de page reste
  volontairement séparé pour ne contenir aucun chargement de secrets, et les deux lanceurs
  historiques désactivés ne sont pas modifiés. Les six reproductions (faux noms de date,
  préservation avec et sans alerte, dossier vide, reprise de push, divergence distante) étaient
  rouges avant correction puis vertes.
- **Run `2026-12-30-social-pages-seules-corrections` (`c399bd1..6779575`).** Quatre rapports
  validés : **7 constats**, dont 2 majeurs de même racine (QUA-001, ADV-001) et LOG-001
  mineur : le retour anticipé de préservation sautait l’index et la publication. Autres
  constats : marqueur de page fondé sur une phrase visible (QUA-002), test de divergence trop
  large (QUA-003), page locale non UTF-8 non rattrapée (ADV-002), clone seulement en retard
  déclaré « à pousser » (ADV-003). Corrigés dans `edf65e4` : préservation sans sortie anticipée,
  marqueur `<meta>` structurel, `UnicodeDecodeError` rattrapé, fast-forward et recalcul de
  l’index, test de divergence resserré. Les cinq nouveaux scénarios étaient rouges avant
  correction puis verts ; suite à **355 passed**.
- **Run `2026-12-30-social-pages-seules-final` (`6779575..edf65e4`).** Quatre rapports
  validés : **5 constats**, dont 1 majeur : la nouvelle balise méta faisait classer les pages
  d’annonce de l’ancien format comme pages complètes (LOG-01 majeur, ADV-LEGACY-001 mineur).
  Qualité : détection des commits dupliquée (QUA-001 info), fixture Git trop couplée au moteur
  HTML (QUA-002 mineur), test de conservation sans changement d’index (QUA-003 mineur).
  Corrigés dans `65a403d` : reconnaissance de l’ancien texte d’attente encadrée par les titres
  du rapport complet, détection Git factorisée, fixtures de publication isolées, test d’index
  renforcé ; le test de page héritée était rouge avant correction puis vert ; suite à
  **356 passed**.
- **Contrôle final `2026-12-30-social-pages-seules-controle` (`edf65e4..65a403d`).** Quatre
  rapports validés : **2 constats** — Sécurité 0, Logique 0, Qualité 1 mineur (fixture
  héritée fabriquée avec le générateur courant), Adversaire 1 information (garde du marqueur
  méta asymétrique). Aucun majeur. Traités dans `b397280` : les marqueurs du rapport complet
  priment désormais sur tout marqueur d’alerte, la fixture héritée est un HTML littéral et un
  test unitaire du prédicat a été ajouté ; suite à **357 passed**. Ce commit est postérieur à
  la TETE du contrôle ; ses contrôles sont les tests et la CI, sans nouveau tour complet.
  Aucun `critical` ni `vulnerability_candidate` sur les quatre passes.
- **Tâche et état opérationnel.** `SecDailyBrief-social-Pages` est **Ready**, déclencheur
  unique toutes les 5 minutes (premier 30 décembre 2026 09:25, `StartWhenAvailable`, limite
  10 minutes), action `cmd.exe /c call "D:\Security Code GitHub\SecDailyBrief-social\outils\tache_pages.cmd"`.
  Essai manuel : code 0, `state\tache-pages.log` indique « Page GitHub Pages : rien de neuf ».
  Les tâches `SecDailyBrief-social-Alerte` et `SecDailyBrief-social-Jour` restent Disabled ;
  les trois tâches applicatives restent sur `SecDailyBrief-1.0.2-win64`, avec
  `SecDailyBrief-Alerte` active. Les canaux de l’application restent actifs. Aucune release
  applicative, aucun tag et aucun changement de version.
