# Modèle de menace — SecDailyBrief, moteur et social

Document court et daté du 25 décembre 2026. Il fixe les frontières de confiance communes aux
trois dépôts ; les décisions datées et les risques acceptés restent dans
`docs/HANDOVER.md`, `docs/RELEASE.md` et les rapports d'audit. Toute nouvelle surface (destination
réseau, secret, plafond, fichier persisté, parseur, comparaison de versions) passe par les six
questions de `docs/RELEASE.md` avant le commit.

## Ce que l'on protège

- Le mot de passe SMTP, les clés d'API (NVD, VulnCheck, abuse.ch, OTX, GitHub, Ransomware.live)
  et les jetons de webhook Slack/Discord/Telegram.
- La stack, les produits et versions inventoriés, les pays suivis, les notes et les profils
  d'édition : ils peuvent révéler l'organisation et son exposition.
- L'historique local (`stats.db`, `seen.json`, archives, journaux) et l'intégrité des rapports.
- L'intégrité du binaire livré, du moteur vendu et de la chaîne de publication.

## Frontières de confiance

1. **Internet → moteur.** Une source RSS/API, sa redirection, sa page HTML ou son JSON est une
   donnée hostile. Le moteur borne chaque réponse (taille, durée, décompression), valide les URL
   et les redirections, n'exécute aucun contenu. Un flux peut mentir : le score et la
   corroboration sont des mesures, pas une autorité.
2. **Application → moteur épinglé.** `vendor/veille.py` est vérifié par SHA-256 contre
   `vendor/engine.json` avant exécution. Une empreinte différente n'exécute pas le fichier.
   L'application injecte sa configuration par l'environnement et le tube de secrets, sans
   éditer le code du moteur.
3. **Utilisateur → application.** Les champs de l'interface sont validés avant l'écriture. Un
   fichier de configuration édité à la main est une entrée non fiable : une erreur devient un
   message nommant le champ, jamais une trace non traitée. Les secrets sont saisis dans des
   champs masqués et vivent dans le magasin chiffré (DPAPI Windows, Secret Service Linux, repli
   base64 documenté sous Linux sans trousseau).
4. **Application → canaux.** Le courriel, les webhooks et Telegram transportent les secrets dans
   des en-têtes ou l'URL ; une redirection qui changerait d'origine les abandonnerait. Les
   requêtes authentifiées refusent les redirections ; le webhook HTTP en clair exige un
   consentement explicite.
5. **Dépôt → CI → publication.** GitHub Actions construit et signe (attestation de provenance,
   SBOM) à partir d'un tag dont l'annotation de revue est vérifiée avant toute construction.
   Les actions sont épinglées par SHA ; les dépendances Python par empreintes. Un tag déplacé,
   une PR de rapport ou un tag sans verdict n'atteint pas la publication.
6. **État local au repos.** Le dossier de données est réservé au compte (0700/DPAPI). En portable,
   les secrets restent liés au compte DPAPI/trousseau ; le repli base64 Linux portable voyage en
   clair et doit être traité comme tel.

## Hypothèses et hors périmètre

- Un attaquant qui contrôle le compte système, le processus, l'administrateur ou le débogueur
  peut lire les secrets déchiffrés : la protection au repos ne protège pas d'un code malveillant
  qui tourne sous la même identité.
- Un mainteneur compromis ou un jeton GitHub volé peut publier ce que la plateforme autorise ;
  les protections de branche/règles et la revue réduisent l'erreur, elles ne remplacent pas une
  identité de publication séparée.
- Compromission d'une source amont, d'un miroir, d'une dépendance ou du DNS : les bornes, la
  provenance et le choix explicite des sources limitent la portée, sans faire du contenu une
  vérité.
- Le rendu HTML/PDF/JPG est un consommateur de texte tiers : le contenu est échappé avant
  insertion ; un lien n'est cliquable que s'il est http(s).
- Le projet ne promet ni sandbox parfaite, ni anonymat réseau, ni résistance à un serveur
  compromis qui sert de faux contenus.

## Points de vigilance datés (voir le handover pour le détail)

- Le scan secret GitHub (gitleaks) est désormais exécuté par la CI applicative et la CI
  sociale ; il reste à vérifier que les required checks le retiennent après la migration.
- Le compte GitHub historique est suspendu : les workflows de cette passe n'ont pas été exécutés
  sur GitHub ; aucun réglage GitHub n'a été modifié.
- Un dépôt privé n'accepte pas une contribution externe par fork sans accès : le modèle
  « contributeur externe » suppose une invitation ou une ouverture publique différée.
- Les secrets du dépôt social passent encore par `env.cmd` hors dépôt (ACL du compte courant) :
  à reprendre avec le même magasin que l'application.
- En mode proxy, un nom non résolu localement peut être accepté par le proxy et une redirection
  cross-host reste possible : limite acceptée (M-3) mais à revoir si un collecteur authentifié
  l'expose.

## Note compte privé

Les protections du compte public (secret scanning, push protection, alertes CodeQL, signalement
privé) ne sont pas supposées actives sur un autre compte ou dépôt : les vérifier après la
migration et, à défaut, conserver les contrôles locaux/CI (gitleaks, OSV, garde-fous). Ne jamais
donner à un job de PR issu d'un fork un jeton privilégié.
