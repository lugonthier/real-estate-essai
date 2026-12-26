# Pratique : GitHub Actions

## Prérequis

| Outil | Version | Vérifier |
| --- | --- | --- |
| [Git](https://git-scm.com/downloads) | 2.23 ou plus récente, testé avec 2.54.0 | `git --version` |
| [compte GitHub](https://github.com/signup) | gratuit | `git push` fonctionne déjà vers un de vos dépôts |
| [uv](https://docs.astral.sh/uv/getting-started/installation/) | 0.11.24 ou plus récente | `uv --version` |
| [Docker Desktop](https://docs.docker.com/desktop/), pour la partie 2 | testé avec Docker 29.5.3 | `docker --version` |

Il faut savoir créer une branche et ouvrir une pull request. Pour envoyer du code à GitHub, Git a besoin d'une
[clé SSH](https://docs.github.com/authentication/connecting-to-github-with-ssh) ou de
[GitHub CLI](https://cli.github.com), avec `gh auth login`.

Clonez ce dépôt et ouvrez un terminal dans son dossier : toutes les commandes s'y lancent.

uv installe les paquets de l'application (`uv sync`) et la lance avec eux (`uv run`).

## GitHub Actions en bref

Sur votre machine, les tests passent. Mais qui les lance avant chaque changement ? Et l'image en production, qui l'a
construite, à partir de quel code ? Tant que ces gestes se font à la main, un oubli suffit pour servir un modèle que
personne n'a vérifié.

GitHub Actions lance ces gestes à votre place. À chaque changement du code, il exécute vos commandes sur une machine
neuve et affiche le résultat à côté du commit. Deux pratiques reposent sur lui :

| | Intégration continue | Livraison continue |
| --- | --- | --- |
| Question | ce changement peut-il entrer dans `main` ? | comment `main` arrive-t-elle en production ? |
| Moment | à chaque pull request | après chaque fusion |
| Résultat | des tests verts ou rouges | une image publiée, puis mise en service |

| Notion | C'est |
| --- | --- |
| workflow | un fichier YAML de `.github/workflows/`, qui dit quoi lancer et quand |
| événement | le déclencheur d'un workflow : un envoi de code, une pull request, un clic |
| job | une suite d'étapes, exécutée sur une seule machine. La première qui échoue l'arrête |
| runner | cette machine, prêtée par GitHub, neuve à chaque job |
| étape | une commande, ou une action |
| action | une étape toute faite, publiée sur GitHub |

```mermaid
flowchart LR
    push["git push"]
    repo[("dépôt GitHub<br/>code et workflows")]
    subgraph runner["runner"]
        s1["étape 1"] --> s2["étape 2"] --> s3["étape 3"]
    end
    result["résultat<br/>à côté du commit"]
    push --> repo
    repo -->|lance un job| runner
    runner --> result
```

## L'application

L'application `real-estate` estime le prix au m² d'un appartement.

| Élément | Contenu |
| --- | --- |
| `data/ventes.csv.gz` | les ventes d'appartements du Rhône en 2024 |
| `train.py` | entraîne le modèle sur les ventes de janvier à septembre, mesure son erreur (MAE) sur les autres et écrit `model/` |
| `api.py` | le service : `/price` estime un prix, `/version` donne la version qui tourne |
| `tests/` | des tests sur les données, le modèle et le service |
| `Dockerfile` | la recette de l'image du service |

`model/` est dans `.gitignore` : Git garde le code qui fabrique le modèle, pas le modèle.

Source des données : Demandes de valeurs foncières géolocalisées, data.gouv.fr, d'après la DGFiP, publication
2025-12, [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence).

`pytest` lance les fonctions `test_...` du dossier `tests/`. Chacune vérifie un fait avec `assert`, et échoue s'il est
faux :

```bash
uv sync
uv run train.py
uv run pytest
```

Le tout premier lancement peut prendre une minute, surtout sur un Mac, le temps que le système vérifie les paquets.

**Question.** Ouvrez `tests/test_model.py`. Quel modèle le premier test refuse-t-il ?

## Votre dépôt

GitHub Actions travaille sur un dépôt qui vous appartient. Sur GitHub, créez-en un nommé `real-estate`, **public** et
vide, sans README ni licence. Sur un compte gratuit, la protection de `main` et l'approbation avant la production sont
réservées aux dépôts publics.

Tout le monde pourra lire votre code, vos journaux et l'adresse e-mail de vos commits. GitHub en fournit une anonyme, dans
les réglages de votre compte, page **Emails**. `git config user.email <adresse>` la donne à ce dépôt.

Reliez votre clone à ce dépôt, puis envoyez-y le code. Avec une clé SSH, l'adresse est
`git@github.com:<votre-compte>/real-estate.git` :

```bash
git remote set-url origin https://github.com/<votre-compte>/real-estate.git
git push -u origin main
```

# Partie 1. L'intégration continue

Un test que l'on oublie de lancer ne sert à rien. L'intégration continue les lance tous, à chaque changement, et refuse
le changement si l'un d'eux échoue.

## 1.1 Un premier workflow

Avant de tester l'application, voyons où le code va s'exécuter. Un workflow s'écrit en YAML, avec quelques clés :

| Clé | Se place dans | Sert à |
| --- | --- | --- |
| `name` | le fichier | nommer le workflow |
| `on` | le fichier | dire quel événement le lance. `push` : chaque envoi de code |
| `jobs` | le fichier | lister les jobs, chacun sous le nom de votre choix |
| `runs-on` | un job | choisir le runner. `ubuntu-latest` est un Linux récent |
| `steps` | un job | lister les étapes, dans l'ordre |
| `run` | une étape | lancer une commande |

En YAML, une clé placée dans une autre est décalée de deux espaces, et chaque élément d'une liste commence par un tiret.

**À vous.** Créez `.github/workflows/ci.yml`. Ce workflow, `CI`, se lance à chaque envoi. Il a un job, `tests`, sur un
Linux récent, avec deux étapes : `ls -A`, qui liste les fichiers du dossier courant, et `uv --version`.

**Avant d'exécuter.** Que va afficher chacune de ces étapes ?

Envoyez le fichier dans un commit sur `main`, puis ouvrez l'onglet **Actions** de votre dépôt. Cliquez sur le run, sur
son job, puis sur chaque étape pour lire son journal.

Si GitHub refuse l'envoi en parlant de `workflow` scope, votre jeton n'a pas le droit d'envoyer des workflows :
`gh auth refresh -s workflow` le lui donne.

**Question.** Votre dépôt contient du code, et uv est installé chez vous. Comment expliquez-vous ces deux journaux ?

## 1.2 Lancer les tests : `uses`

Il faut donc préparer la machine à chaque fois. D'autres l'ont déjà écrit, sous forme d'actions.
`uses: propriétaire/nom@version` sert à en lancer une dans une étape, à la place de `run` :

| Action | Sert à |
| --- | --- |
| `actions/checkout@v7` | copier votre dépôt sur le runner |
| `astral-sh/setup-uv@v10.4.2` | installer uv |

**À vous.** Remplacez les deux étapes par celles qu'il faut pour tester l'application : préparer la machine, puis lancer
les trois commandes que vous avez lancées chez vous. Ajoutez `--locked` à `uv sync` : il échoue si `uv.lock` ne
correspond plus à `pyproject.toml`, au lieu de choisir d'autres versions. Envoyez le tout sur `main`.

**Vérifier.** Le run est vert, et le journal de l'étape `pytest` compte huit tests réussis.

**Question.** Pourquoi faut-il entraîner le modèle sur le runner avant de le tester ?

## 1.3 Un changement refusé : la pull request

Un modèle plus léger se charge plus vite. `MIN_SAMPLES_LEAF`, dans `train.py`, règle son poids : plus une feuille contient
de ventes, plus les arbres sont petits. On va proposer ce changement, sans toucher à `main`.

`on` accepte plusieurs événements. Chacun est alors une clé placée dans `on`, avec ses deux-points même sans réglage :

| Événement | Se produit |
| --- | --- |
| `pull_request` | à l'ouverture d'une pull request, puis à chaque envoi sur sa branche |
| `push`, avec `branches: [main]` | à chaque envoi sur `main` seulement, fusions comprises |

**À vous.** Sur une nouvelle branche, `lighter-model` :
1. Lancez le workflow à chaque pull request et à chaque envoi sur `main`.
2. Donnez 200 à `MIN_SAMPLES_LEAF`.
3. Envoyez la branche et ouvrez une pull request vers `main`. Ne la fusionnez pas.

**Vérifier.** La pull request affiche le résultat du job `tests`, avec un lien vers son journal.

**Questions.**
1. Quel test échoue, et de combien ?
2. Le bouton **Merge pull request** fonctionne-t-il encore ?

## 1.4 Protéger `main` : les règles

Un test rouge prévient, il n'interdit rien. On peut fusionner quand même, ou envoyer un commit sur `main` sans pull
request. Un **ruleset** sert à interdire les deux.

Dans votre dépôt, ouvrez **Settings**. Dans le menu de gauche, **Rulesets** contient une page du même nom : ouvrez-la.
Cliquez sur **New ruleset**, puis sur **New branch ruleset** :
1. Donnez-lui un nom, et passez **Enforcement status** de **Disabled** à **Active**.
2. Dans **Target branches**, ajoutez **Include default branch** : c'est `main`.
3. Cochez **Require a pull request before merging**. Laissez zéro approbation : l'auteur d'une pull request ne peut pas
   l'approuver, et vous êtes seul.
4. Cochez **Require status checks to pass**. Dans ses réglages, ajoutez `tests`, le nom de votre job.
5. Cliquez sur **Create**.

**Vérifier.** Rechargez la pull request : la fusion est bloquée.

## 1.5 Montrer l'erreur du modèle : le résumé

Un test vert dit que le modèle est accepté, pas s'il l'est de justesse. Avant de fusionner, on veut voir son erreur et son
poids sans fouiller les journaux.

`$GITHUB_STEP_SUMMARY` contient le chemin d'un fichier. GitHub affiche sur la page du run tout texte qu'on y ajoute. Dans
un terminal, `commande >> fichier` ajoute la sortie d'une commande à la fin d'un fichier.

**À vous.** Toujours sur `lighter-model`, ajoutez une étape qui écrit `model/metrics.json` dans ce résumé. On doit pouvoir
le lire même quand les tests échouent.

**Question.** Où l'avez-vous placée, et pourquoi ?

**À vous.** Sur votre machine, cherchez une valeur de `MIN_SAMPLES_LEAF` qui allège le modèle au moins de moitié et que
les tests acceptent. Envoyez-la, lisez le résumé de son run, puis fusionnez la pull request.

**Vérifier.** La fusion a lancé un nouveau run, sur `main`. Il est vert.

# Partie 2. La livraison continue

`main` ne contient plus que du code vérifié. Il reste à en faire une image Docker, à la publier, puis à la mettre en
service. Trois jobs se suivent :

```mermaid
flowchart TB
    tests["job tests"]
    image["job image"]
    production["job production"]
    registry[("ghcr.io<br/>images publiées")]
    server["votre machine<br/>docker run"]
    tests --> image
    image -->|"votre approbation"| production
    image -->|"étiquette du commit"| registry
    production -->|"étiquette production"| registry
    registry --> server
```

Votre machine tient le rôle du serveur de production.

## 2.1 Construire l'image : `needs`

Un second job construit l'image, avec Docker, déjà installé sur les runners. Par défaut, tous les jobs partent en même
temps. `needs: autre-job` sert à attendre la réussite d'un autre.

**À vous.** Mettez à jour votre `main`, puis créez une branche `delivery`. Ajoutez à `ci.yml` un job `image` qui attend
`tests`, copie le dépôt, et construit l'image avec `docker build --tag real-estate .`.

**Avant d'exécuter.** Le job `tests` vient d'entraîner le modèle. L'image va-t-elle se construire ?

Envoyez la branche et ouvrez une pull request.

**Question.** Que manque-t-il au job `image` ?

Un **artefact** est un ensemble de fichiers que GitHub garde avec le run. Deux actions s'en servent :

| Action | Sert à |
| --- | --- |
| `actions/upload-artifact@v7` | garder un dossier du runner |
| `actions/download-artifact@v8` | le rendre à un autre job |

```mermaid
flowchart LR
    tests["job tests"]
    artifact[("artefact<br/>model")]
    image["job image"]
    tests -->|upload| artifact
    artifact -->|download| image
```

`with` sert à donner des réglages à une action. Il se place dans la même étape, sous `uses`. Ici, `name` est le nom de
l'artefact, et `path` le dossier.

**À vous.** Gardez `model/` à la fin du job `tests`, et rendez-le au job `image` avant de construire.

**Vérifier.** Les deux jobs sont verts. En bas de la page du run, l'artefact `model` peut être téléchargé.

**Question.** On pourrait aussi entraîner le modèle dans le job `image`. Pourquoi l'éviter ?

## 2.2 Publier l'image : ghcr.io

Cette image a disparu avec son runner. Un **registre** garde les images et les donne à qui les demande. Celui de GitHub
est `ghcr.io`. Une image y porte un nom complet, en minuscules : `ghcr.io/<votre-compte>/real-estate:<étiquette>`.

Pour savoir de quel code vient une image, on prend pour étiquette l'identifiant du commit. Dans une étape `run`, il est
dans `$GITHUB_SHA`.

Pour publier, le job doit s'identifier. GitHub lui donne un jeton, `GITHUB_TOKEN`, valable le temps du job. Par défaut, il
permet seulement de lire.

| Clé | Se place dans | Sert à |
| --- | --- | --- |
| `env` | le fichier | définir des variables. `IMAGE: valeur` devient `$IMAGE` dans les étapes |
| `if` | un job | ne le lancer que si une condition est vraie, comme `github.ref == 'refs/heads/main'` |
| `permissions` | un job | donner ses droits au jeton : `contents: read` pour lire le code, `packages: write` pour publier |

`docker/login-action@v4` sert à ouvrir la session Docker. `${{ ... }}` lit une valeur connue de GitHub :

| Réglage | Valeur |
| --- | --- |
| `registry` | `ghcr.io` |
| `username` | `${{ github.actor }}`, l'auteur de l'envoi |
| `password` | `${{ secrets.GITHUB_TOKEN }}` |

**À vous.** Toujours sur `delivery` :
1. Définissez `IMAGE` pour tout le fichier : le nom complet de votre image, sans l'étiquette.
2. Ne lancez le job `image` que sur `main`, et donnez-lui les deux droits.
3. Ouvrez la session avant de construire.
4. Construisez l'image avec le commit pour étiquette. Ajoutez `--build-arg VERSION=...`, que le `Dockerfile` attend,
   avec le commit aussi.
5. Publiez-la avec `docker push`.

Envoyez, fusionnez quand les tests sont verts, puis suivez le run de `main`.

**Vérifier.** L'image a sa page, à l'adresse
`https://github.com/<votre-compte>/real-estate/pkgs/container/real-estate`.

**À vous.** Lancez cette image sur votre machine avec `docker run --rm`, en reliant le port 8000 du conteneur au vôtre.
Les runners ont un processeur Intel ou AMD : sur un Mac à puce Apple, ajoutez `--platform linux/amd64`.

Ouvrez <http://localhost:8000/version>, puis <http://localhost:8000/docs> pour estimer un prix. `code_commune` est un code
INSEE, comme `69383` pour le 3e arrondissement de Lyon.

**Question.** À quoi sert la réponse de `/version`, le jour où le service se trompe ?

## 2.3 Mettre en production : `environment`

Chaque fusion publie une image. La mettre en service est une autre décision, que quelqu'un doit prendre. On la note avec
une seconde étiquette, `production`, que l'on déplace d'une image à l'autre. Le serveur lance toujours l'image qui porte
cette étiquette.

Un **environnement** GitHub sert à protéger un job : il attend une approbation. Créez-le avant le job, sinon GitHub le crée
sans protection. Dans **Settings**, **Environments**, cliquez sur **New environment** et nommez-le `production`. Cochez
**Required reviewers**, ajoutez votre compte, puis **Save protection rules**.

`environment: nom` relie un job à cet environnement. `docker buildx imagetools create --tag nouvelle ancienne` sert à
ajouter une étiquette à une image du registre, sans la télécharger. Les deux noms sont complets.

**À vous.** Sur une nouvelle branche, ajoutez un job `production`. Il attend `image`, dépend de l'environnement
`production`, a le droit de publier, ouvre la session Docker, et donne l'étiquette `production` à l'image du commit.
Passez par une pull request et fusionnez-la.

**Question.** Le job `production` n'a pas de `if`. A-t-il tourné sur la pull request ? Pourquoi ?

Sur la page du run de `main`, le job attend. Cliquez sur **Review deployments**, cochez `production`, puis cliquez sur
**Approve and deploy**.

**Vérifier.** Sur la page de l'image, `production` accompagne l'étiquette du dernier commit.

Déplacer une étiquette ne change rien à un conteneur qui tourne déjà : le serveur doit relancer l'image.

**À vous.** Arrêtez le conteneur précédent avec Ctrl+C, puis lancez l'image par son étiquette `production`, avec son nom
complet. Ajoutez `--pull always`, qui demande au registre si l'étiquette a changé.

**Vérifier.** `/version` donne le commit de la fusion.

**Question.** Pourquoi ne pas reconstruire l'image au moment de la mettre en production ?

# Exercice final

Un jour, la version en production se trompera. Il faudra remettre la précédente tout de suite, et chercher l'erreur
ensuite. Vous allez préparer ce retour arrière. Aucune commande n'est donnée.

`workflow_dispatch` est l'événement d'un lancement à la main : un bouton **Run workflow** apparaît dans **Actions**, une
fois le fichier sur `main`. `inputs`, placé dedans, sert à demander des valeurs. Chacune a un nom, une `description` et
`required`. `${{ inputs.nom }}` la lit.

1. Écrivez un second workflow, `rollback.yml`, que l'on lance à la main et qui demande la version à remettre.
2. Il déplace l'étiquette `production` vers cette version, avec la même approbation que la mise en production.
3. Fusionnez-le, puis mettez en production la version que cette fusion publie.
4. Avec votre workflow, remettez en service la version d'avant.

**Vérifier.** Relancé, le service donne de nouveau l'ancien commit dans `/version`.

**Question.** Ce retour arrière n'a pas relancé les tests. Est-ce un problème ?

Pour finir, arrêtez le conteneur avec Ctrl+C. Si vous ne gardez pas ce dépôt, supprimez-le dans **Settings**, tout en
bas. L'image se supprime à part, dans les réglages du paquet.
