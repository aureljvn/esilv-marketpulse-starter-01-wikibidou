# TD13 - Workflow CI en trois étapes : lint, tests, tag automatique

Aurélien Juvin (aureljvn) - Dépôt : https://github.com/aureljvn/esilv-marketpulse-starter-01-wikibidou

## Ce qui a été réalisé

| Livrable | Réalisation | Preuve |
|---|---|---|
| 1. `ci.yml` : job `lint` puis job `test` | `ruff check .` + `ruff format --check .`, puis `pytest -q` (`needs: lint`) | `01_ci_green.png` |
| 2. Au moins 4 tests verts | 10 tests dans `tests/` : nominal, valeur connue, cas limite, cas d'erreur, parametrize, fixture | `01_ci_green.png` |
| 3. `release.yml` | appelle `ci.yml`, puis `version`, puis `tag` | `02_release_workflow.png` |
| 4. `scripts/next_version.sh` exécutable | fourni dans l'énoncé, commité en mode 100755 | `02_release_workflow.png` |
| 5. `main` protégée | ruleset : PR obligatoire + checks `lint` et `test` requis | `03_pr18_blocked.png` |
| 6. Au moins 3 tags automatiques | v0.1.0, v0.2.0, v0.2.1, v1.0.0 | `04_tags.png` |

- Lint cassé volontairement (`import os` inutile) : `lint` rouge, `test` non lancé, règle **F401**.
- Test cassé volontairement (`+` au lieu de `-`) : `lint` vert, `test` rouge (`assert 14.0 == 6.0`).
- Scénario : PR `feat:` -> v0.2.0, PR `fix:` -> v0.2.1, PR `docs:` -> aucun tag, PR `fix:` cassée -> CI rouge et merge bloqué (#18).
- Bonus : PR `feat!:` (changement de signature de `calculate_relative_performance`) -> v1.0.0, et publication d'une GitHub Release avec notes générées.

## Réponses aux questions

**Question 1 - Pourquoi la CI lance `ruff format --check .` et non `ruff format .` ?**

`ruff format .` reformate les fichiers, mais il le ferait sur la machine de la CI, qui est détruite à la fin du run :
les corrections ne reviendraient jamais dans le dépôt, et la commande réussirait toujours, donc la CI serait verte
même avec du code mal formaté. `ruff format --check .` ne modifie rien : il vérifie seulement et renvoie un code de
sortie non nul si un fichier n'est pas formaté, ce qui fait échouer le job. Le formatage est fait en local par le
développeur (`ruff format .`), qui commite le résultat ; la CI ne fait que contrôler.

**Question 2 - Un fichier de test contient `def check_result():` et la CI est verte. Pourquoi est-ce un problème ?**

pytest ne collecte que les fonctions dont le nom commence par `test_`, dans des fichiers `test_*.py` ou `*_test.py`.
`check_result()` n'est donc jamais exécutée : ses `assert` ne sont jamais évalués. La CI est verte alors que ce
comportement n'est pas vérifié du tout. C'est une fausse sécurité : un bug dans le code testé passerait la CI sans
être détecté.

**Question 3 - Pourquoi le job `version` a-t-il besoin de `fetch-depth: 0` alors que les jobs de CI n'en ont pas besoin ?**

Par défaut, `actions/checkout` fait un clone superficiel : il ne récupère que le dernier commit, sans l'historique
ni les tags. Cela suffit au lint et aux tests, qui n'ont besoin que de l'état actuel du code. Le job `version`, lui,
exécute `next_version.sh`, qui doit trouver le dernier tag (`git describe --tags`) puis lire les messages de commit
depuis ce tag (`git log <tag>..HEAD`). Sans l'historique complet et les tags, le script ne trouverait aucun tag,
repartirait de v0.0.0 et calculerait une mauvaise version. `fetch-depth: 0` récupère tout l'historique et les tags.

**Question 4 - Pourquoi `release.yml` appelle `ci.yml` avec `uses:` au lieu de laisser `ci.yml` tourner aussi sur main ?**

Deux fichiers de workflow déclenchés par le même push tournent en parallèle et indépendamment : `release.yml` ne
pourrait pas attendre le résultat de `ci.yml`, et un tag pourrait être créé même si le lint ou les tests échouent
sur main. En appelant `ci.yml` comme workflow réutilisable (`uses: ./.github/workflows/ci.yml`, rendu possible par
`workflow_call`) et en mettant `needs: ci` sur le job suivant, la CI fait partie du même workflow : si elle est
rouge, les jobs `version` et `tag` ne s'exécutent pas, et aucune version n'est publiée. Cela évite aussi de lancer
la CI deux fois sur main, d'où le `branches-ignore: [main]` dans `ci.yml`.
