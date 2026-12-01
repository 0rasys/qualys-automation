# Installation pas à pas

Ce guide part de zéro. Il suppose seulement que vous savez ouvrir un terminal. Comptez **15 à 20 minutes**.

> 🪟 Les commandes sont d'abord données pour **Windows (PowerShell)**. Les équivalents **Linux / macOS** sont indiqués juste en dessous lorsqu'ils diffèrent.

---

## Sommaire

0. [Avant de commencer : ce qu'il vous faut](#0-avant-de-commencer--ce-quil-vous-faut)
1. [Installer Python](#1-installer-python)
2. [Installer Git](#2-installer-git)
3. [Récupérer le projet](#3-récupérer-le-projet)
4. [Créer un environnement virtuel](#4-créer-un-environnement-virtuel)
5. [Installer les dépendances](#5-installer-les-dépendances)
6. [Renseigner vos identifiants Qualys (.env)](#6-renseigner-vos-identifiants-qualys-env)
7. [Vérifier la plateforme Qualys et le proxy](#7-vérifier-la-plateforme-qualys-et-le-proxy)
8. [Premier test](#8-premier-test)
9. [Utilisation au quotidien](#9-utilisation-au-quotidien)
10. [Mettre à jour l'outil](#10-mettre-à-jour-loutil)

---

## 0. Avant de commencer : ce qu'il vous faut

| Élément | Pourquoi | Comment l'obtenir |
|---|---|---|
| Un ordinateur Windows 10/11, Linux ou macOS | Pour exécuter l'outil | – |
| **Python 3.8 ou plus récent** | L'outil est écrit en Python | Étape 1 |
| **Git** | Pour télécharger le projet et ses mises à jour | Étape 2 |
| **Un compte Qualys avec l'accès API** | L'outil se connecte à Qualys en votre nom | Demandez à l'administrateur Qualys de votre organisation. L'option *API Access* doit être cochée sur le compte. |
| L'adresse de votre plateforme Qualys | Qualys a plusieurs serveurs dans le monde | Étape 7 |
| (Éventuellement) l'adresse de votre proxy | Si votre réseau impose un proxy pour sortir sur Internet | Votre équipe réseau / IT |

### Ouvrir un terminal

- **Windows** : appuyez sur `Windows`, tapez **PowerShell**, puis appuyez sur `Entrée`.
- **macOS** : `Cmd + Espace`, tapez **Terminal**, puis appuyez sur `Entrée`.
- **Linux** : `Ctrl + Alt + T` sur la plupart des distributions.

Dans ce guide, une ligne dans un bloc de code = une commande à taper (ou coller), puis valider avec `Entrée`. Les lignes commençant par `#` sont des commentaires : inutile de les taper.

---

## 1. Installer Python

### Vérifier si Python est déjà installé

```powershell
python --version
```

- Si vous voyez `Python 3.8.x` ou supérieur (par ex. `Python 3.12.4`), **passez à l'étape 2**.
- Si vous voyez une erreur, ou si le Microsoft Store s'ouvre, installez Python comme indiqué ci-dessous.

> Linux / macOS : utilisez `python3 --version`. Sur ces systèmes, remplacez `python` par `python3` dans **toutes** les commandes de ce guide (jusqu'à l'activation de l'environnement virtuel, étape 4).

### Installation sous Windows

1. Allez sur <https://www.python.org/downloads/> et cliquez sur **Download Python 3.x.x**.
2. Lancez le fichier téléchargé.
3. ⚠️ **Cochez la case « Add python.exe to PATH »** en bas de la première fenêtre. C'est l'erreur la plus fréquente : sans cette case, la commande `python` ne fonctionnera pas.
4. Cliquez sur **Install Now** et attendez la fin.
5. **Fermez puis rouvrez PowerShell**, puis vérifiez à nouveau : `python --version`.

### Installation sous Linux / macOS

```bash
# Debian / Ubuntu
sudo apt update && sudo apt install python3 python3-venv python3-pip

# macOS (avec Homebrew : https://brew.sh)
brew install python
```

---

## 2. Installer Git

```powershell
git --version
```

Si la commande affiche une version (par ex. `git version 2.47.0`), passez à l'étape 3. Sinon :

- **Windows** : téléchargez et installez <https://git-scm.com/download/win>. Les options par défaut conviennent. Rouvrez ensuite PowerShell.
- **Debian / Ubuntu** : `sudo apt install git`
- **macOS** : `xcode-select --install` (ou `brew install git`)

> 💡 **Pas de Git ?** Vous pouvez aussi télécharger le projet en ZIP depuis la page GitHub (bouton vert **Code** → **Download ZIP**), puis le décompresser. Vous ne pourrez cependant pas le mettre à jour avec `git pull`.

---

## 3. Récupérer le projet

Placez-vous dans le dossier où vous voulez installer l'outil (ici « Documents »), puis clonez le dépôt :

```powershell
cd $HOME\Documents
git clone https://github.com/0rasys/qualys-automation.git
cd qualys-automation
```

> Linux / macOS : `cd ~/Documents` au lieu de `cd $HOME\Documents`.

Le dépôt est **privé ou interne** ? Git vous demandera de vous authentifier. Le plus simple est d'installer [GitHub CLI](https://cli.github.com/) puis de lancer `gh auth login` avant le `git clone`.

Vérifiez que vous êtes au bon endroit : la commande `ls` doit afficher `main.py`, `config`, `src`, `docs`…

> ⚠️ **Toutes les commandes suivantes se lancent depuis ce dossier `qualys-automation`.**

---

## 4. Créer un environnement virtuel

Un **environnement virtuel** (ou *venv*) est un dossier qui contient une copie isolée de Python et des bibliothèques du projet. Cela évite les conflits avec d'autres programmes Python installés sur la machine. On le crée **une seule fois** :

```powershell
python -m venv venv
```

Un dossier `venv` apparaît dans le projet. Il faut ensuite l'**activer**, et cela **à chaque nouveau terminal** :

```powershell
# Windows (PowerShell)
.\venv\Scripts\Activate.ps1
```

```bash
# Linux / macOS
source venv/bin/activate
```

✅ Quand l'environnement est actif, `(venv)` s'affiche au début de la ligne de commande :

```text
(venv) PS C:\Users\vous\Documents\qualys-automation>
```

### ❗ Erreur « l'exécution de scripts est désactivée sur ce système » (Windows)

Par sécurité, Windows bloque par défaut les scripts PowerShell. Autorisez les scripts locaux **pour votre utilisateur uniquement**, puis réessayez :

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1
```

Répondez `O` (Oui) si une confirmation est demandée. Si votre poste est verrouillé par votre DSI, vous pouvez utiliser l'**Invite de commandes** (`cmd`) à la place de PowerShell : `venv\Scripts\activate.bat`.

---

## 5. Installer les dépendances

L'environnement virtuel étant **actif** (`(venv)` visible), installez les bibliothèques nécessaires :

```powershell
pip install -r requirements.txt
```

Cela installe deux bibliothèques :

- `requests`, pour dialoguer avec l'API Qualys ;
- `python-dotenv`, pour lire le fichier `.env`.

Le message final doit ressembler à `Successfully installed ... requests-2.x ... python-dotenv-1.x`.

> 🌐 **Derrière un proxy d'entreprise ?** `pip` aura lui aussi besoin du proxy :
> `pip install --proxy http://adresse-du-proxy:port -r requirements.txt`

---

## 6. Renseigner vos identifiants Qualys (.env)

Les identifiants ne sont **jamais** écrits dans le code. Ils sont stockés dans un fichier `.env` à la racine du projet, qui n'est pas envoyé sur GitHub.

1. Copiez le modèle :

   ```powershell
   Copy-Item .env.example .env       # Linux / macOS : cp .env.example .env
   ```

2. Ouvrez le fichier `.env` :

   ```powershell
   notepad .env                      # Linux / macOS : nano .env
   ```

3. Remplacez les deux valeurs d'exemple par vos identifiants :

   ```env
   QUALYS_USERNAME=abcde_xy12
   QUALYS_PASSWORD=MonMotDePasseQualys
   ```

   Règles à respecter :
   - **pas d'espace** autour du `=` ;
   - **pas de guillemets** ;
   - le fichier doit s'appeler exactement `.env`, et non `.env.txt`.

   > 🪟 **Notepad a ajouté `.txt` ?** Dans l'Explorateur, activez *Affichage → Afficher → Extensions de noms de fichiers*, puis renommez le fichier en `.env`.

4. Enregistrez et fermez.

---

## 7. Vérifier la plateforme Qualys et le proxy

Ouvrez `config/settings.json` avec un éditeur de texte (Notepad, VS Code…). Deux réglages sont à vérifier.

### a) L'adresse de l'API (`base_url`)

```json
"base_url": "qualysapi.qualys.eu",
```

Cette valeur doit correspondre à **votre** plateforme Qualys. Pour la trouver, regardez l'adresse que vous utilisez pour vous connecter à l'interface web Qualys, puis prenez l'adresse API correspondante :

| Vous vous connectez sur… | `base_url` à utiliser |
|---|---|
| `qualysguard.qualys.eu` | `qualysapi.qualys.eu` |
| `qualysguard.qg2.apps.qualys.eu` | `qualysapi.qg2.apps.qualys.eu` |
| `qualysguard.qualys.com` | `qualysapi.qualys.com` |
| `qualysguard.qg2.apps.qualys.com` | `qualysapi.qg2.apps.qualys.com` |

En cas de doute, la liste officielle se trouve sur <https://www.qualys.com/platform-identification/>. Votre administrateur Qualys peut aussi vous renseigner. Écrivez l'adresse **sans** `https://`.

### b) Le proxy

```json
"proxy": {
  "enabled": true,
  "url": "http://127.0.0.1:3128"
},
```

| Votre situation | Que faire |
|---|---|
| Vous **n'avez pas** de proxy (cas le plus courant à domicile) | Mettez `"enabled": false` |
| Votre entreprise impose un proxy | Laissez `"enabled": true` et mettez son adresse dans `"url"`, par ex. `"http://proxy.monentreprise.fr:8080"` |
| Vous utilisez un proxy local (tunnel, CNTLM…) sur le port 3128 | Laissez tel quel |

> ⚠️ Respectez la syntaxe JSON : guillemets doubles, virgules entre les éléments, `true` / `false` en minuscules **sans** guillemets. Une erreur de syntaxe provoque le message `JSON invalide dans …settings.json`.

Tous les autres réglages sont décrits dans [CONFIGURATION.md](CONFIGURATION.md).

---

## 8. Premier test

```powershell
python main.py --version
```

Cette commande doit afficher `Qualys Automation 0.6.0`. Lancez ensuite un vrai test (lecture seule, ne modifie rien dans Qualys) :

```powershell
python main.py --get30
```

Résultat attendu :

```text
🚀 Qualys Automation - Version 0.6.0
==================================================
Mode: Scans get30

⚙️  Chargement de la configuration...
   API: qualysapi.qualys.eu
   Proxy: Désactivé
🔗 Initialisation du client Qualys...
🔗 Vérification de la connexion API...
✅ Connexion API réussie
📊 Récupération des 30 derniers scans...

📋 Trouvé 12 scan(s) :
----------------------------------------------------------------------------------------------------
Titre                                              Date             Type     ID
----------------------------------------------------------------------------------------------------
#42 Scan mensuel serveurs                          28/11/2026 22:00 Scheduled scan/1764367200.12345
...
✅ Fichier sauvegardé: C:\Users\vous\Documents\qualys-automation\Downloads\last_30_scans_20261201_093000.csv
```

🎉 **Si vous voyez `✅ Connexion API réussie`, l'installation est terminée.**

Si un message `❌` apparaît, consultez [DEPANNAGE.md](DEPANNAGE.md) : chaque erreur y est expliquée.

---

## 9. Utilisation au quotidien

À chaque fois que vous voulez utiliser l'outil :

```powershell
cd $HOME\Documents\qualys-automation
.\venv\Scripts\Activate.ps1          # Linux/macOS : source venv/bin/activate
python main.py ...                   # votre commande
```

Pour quitter l'environnement virtuel : `deactivate`, ou fermez simplement le terminal.

La suite : **[UTILISATION.md](UTILISATION.md)**.

---

## 10. Mettre à jour l'outil

```powershell
cd $HOME\Documents\qualys-automation
git pull
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt      # au cas où les dépendances auraient changé
```

Votre `.env` n'est **pas** touché par la mise à jour. Si `git pull` signale un conflit sur `config/settings.json` (parce que vous l'avez modifié), voir [DEPANNAGE.md](DEPANNAGE.md#git-pull-refuse-de-mettre-à-jour). Lisez aussi le [CHANGELOG](../CHANGELOG.md) pour connaître les nouveautés.
