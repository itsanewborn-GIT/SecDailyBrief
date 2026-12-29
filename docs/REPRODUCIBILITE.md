# Reproductibilité des archives

La provenance SLSA et `SHA256SUMS` restent les preuves publiées d'une release. Ce document
décrit la mesure complémentaire : deux constructions propres du **même commit**, avec le
même runner, le même Python et les mêmes dépendances, produisent-elles les mêmes octets ?
Une réponse positive sur ce périmètre ne prétend pas à la reproductibilité bit-à-bit entre
plateformes, ni entre versions de Python ou de PyInstaller.

## Ce qui est normalisé

- `SOURCE_DATE_EPOCH` vient de l'environnement, sinon de la date du dernier commit
  (`git log -1 --format=%ct`). Les scripts `build/build.ps1` et `build/build.sh` refusent
  une valeur qui n'est pas un entier Unix positif. PyInstaller 6.22.3 utilise cette valeur
  pour le timestamp PE du binaire Windows.
- `PYTHONHASHSEED=0`, `TZ=UTC`; sous Linux `LC_ALL=C.UTF-8` et `umask 022`.
- `tools/reproductibilite.py zip` remplace `Compress-Archive` : chemins triés, date ZIP
  fixe issue de `SOURCE_DATE_EPOCH` (bornée à 1980–2107), permissions normalisées en
  0644/0755 selon le bit exécutable source, système d'exploitation ZIP fixe, pas de
  commentaire ni de champ extra. Les mtimes et l'ordre d'écriture locaux ne changent plus
  l'archive ; modifier un contenu la change, comme attendu.
- `tools/reproductibilite.py tar` remplace `tar -czf` : membres triés, racine explicite,
  `uid=gid=0`, `uname=gname=""`, mtime fixe, modes normalisés, en-tête gzip sans nom et
  `mtime=SOURCE_DATE_EPOCH`. Les **liens symboliques internes** créés par PyInstaller sont
  conservés tels quels (cible relative qui reste sous la racine) ; une cible absolue ou qui
  sort de l'arbre est refusée. Une boucle directe de liens est refusée par `Path.resolve` sur
  Python 3.12.14 (vérifié) ; la détection des cycles dépend de la version de Python
  (`>=3.12` est supporté) et n'est pas garantie sur toutes (WSL 3.14.4 accepte un cycle
  interne comme lien, sans traversée hors racine). Le parcours ne suit jamais un lien ; les
  jonctions et autres points de réparation Windows sont refusés avant de descendre, et un
  ZIP refuse les liens.
- Les fichiers temporaires sont créés exclusivement avec un nom imprévisible dans le
  dossier de destination ; un fichier préexistant ne peut pas être un lien piégé exploité
  par une écriture tronquante, et `os.replace` ne publie qu'une archive complète.
- `tools/reproductibilite.py comparer` calcule le SHA-256 de chaque archive, puis la
  liste ordonnée des membres (nom, taille, SHA-256 du contenu). Il répond 0 si les octets
  sont identiques, 1 sinon, et affiche les noms des membres différents (doublons comptés).

La signature Authenticode, si elle est ajoutée plus tard, modifiera nécessairement les
octets signés et le timestamp de signature : la mesure se fait **avant** signature, et le
hash publié après signature diffère. La signature de tag est une autre preuve, indépendante
de ce protocole.

## Protocole de mesure

Construire deux fois depuis le même commit et le même dossier de sortie, en supprimant
complètement le dossier entre les deux constructions. Conserver seulement les archives du
premier essai avant le second.

```powershell
$env:SDB_SORTIE = 'D:\temporaire\repro-win'
$env:GITHUB_TOKEN = '...'  # contrôle d'origine du moteur ; ne pas l'écrire dans un fichier
powershell -NoProfile -ExecutionPolicy Bypass -File build\build.ps1
Copy-Item "$env:SDB_SORTIE\dist\SecDailyBrief-*.zip" 'D:\temporaire\run1\'
Remove-Item -Recurse -Force $env:SDB_SORTIE
powershell -NoProfile -ExecutionPolicy Bypass -File build\build.ps1
python tools\reproductibilite.py comparer `
  'D:\temporaire\run1\SecDailyBrief-1.8.60-win64.zip' `
  "$env:SDB_SORTIE\dist\SecDailyBrief-1.8.60-win64.zip"
```

Sous Linux, remplacer les deux appels par `bash build/build.sh`, puis comparer les deux
`*.tar.gz`. Un build local hors tag porte le numéro 1.8.60 du `pyproject.toml` : ces
archives de mesure restent dans un dossier temporaire et ne sont **jamais** publiées.

## Résultat mesuré — premier lot, Windows

Mesure effectuée le 21 décembre 2026 sur le poste Windows de construction, depuis le commit
`7eb1a303e9584bfd5ba04e0cd721ffed5268edf9`, avec Python 3.12.14, PyInstaller 6.22.3 et zlib 1.3.2,
`SOURCE_DATE_EPOCH=1797884138`. Le dossier `D:\Security Code GitHub\.tmp\repro-win` a été
supprimé intégralement entre les deux constructions.

| Archive | Taille | SHA-256 (les deux constructions) | Membres | Verdict |
|---|---:|---|---:|---|
| `SecDailyBrief-1.8.60-win64.zip` | 25 609 672 octets | `dce466dbf399ab9a26990a03086cf25870139ce42455dffe87e0529c00cbee7c` | 1646 | identique octet pour octet |
| `SecDailyBrief-1.8.60-win64-portable.zip` | 25 609 776 octets | `9cc86848af9d5e7c2a482c4e13ff96a263672a01afe94483b83f770d22dbb645` | 1647 | identique octet pour octet |

Ces empreintes sont celles de la mesure temporaire sous Windows ; elles diffèrent de celles
des archives publiées 1.8.60 (construites avant cette normalisation). Une archive publiée
reste vérifiée par son digest, `SHA256SUMS`, l'attestation SLSA et le workflow. **La mesure
Linux/WSL n'a pas été refaite après normalisation** : le helper est testé sur les deux
plateformes et le script Linux est relu/testé, mais aucune revendication bit-à-bit Linux
n'est faite tant que deux constructions propres n'ont pas été comparées.

Le dossier de mesure contient une copie du premier essai
(`D:\Security Code GitHub\.tmp\repro-win-commit-run1`) et l'essai final
(`D:\Security Code GitHub\.tmp\repro-win\dist`). Ce sont des artefacts locaux, non suivis, non
publiés. Refaire la mesure depuis le même commit avec le même `SOURCE_DATE_EPOCH` et les
mêmes versions doit produire ces SHA-256 ; un autre Python, PyInstaller, zlib ou une autre
plateforme peut différer, ce qui n'est pas une altération.
