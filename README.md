# Qualys Automation

> Outil en ligne de commande (Python) qui **télécharge automatiquement des scans et des rapports depuis Qualys**, sans passer par l'interface web.

![Version](https://img.shields.io/badge/version-0.6.0-blue) ![Python](https://img.shields.io/badge/python-3.8%2B-green) ![Usage](https://img.shields.io/badge/usage-interne%20Orasys-lightgrey)

---

## 📌 Sommaire

1. [À quoi sert cet outil ?](#-à-quoi-sert-cet-outil-)
2. [Démarrage rapide (5 étapes)](#-démarrage-rapide-5-étapes)
3. [Les commandes disponibles](#-les-commandes-disponibles)
4. [Où sont mes fichiers ?](#-où-sont-mes-fichiers-)
5. [Documentation détaillée](#-documentation-détaillée)
6. [Structure du projet](#-structure-du-projet)
7. [Sécurité](#-sécurité)
8. [Contribuer](#-contribuer)

---

## 🎯 À quoi sert cet outil ?

**Qualys** est une plateforme de gestion des vulnérabilités : elle *scanne* des machines (serveurs, postes…) et produit des *rapports* listant les failles de sécurité trouvées.

Récupérer ces résultats à la main dans l'interface web Qualys est long et répétitif (cliquer sur chaque scan, lancer chaque rapport, attendre, télécharger…). **Qualys Automation fait tout cela pour vous en une seule commande**, via l'API Qualys :

| Besoin | Commande | Résultat |
|---|---|---|
| Savoir quels scans existent | `python main.py --get30` | Tableau des scans des 30 derniers jours + fichier CSV réutilisable |
| Récupérer les résultats bruts de scans réseau | `python main.py --scan-reseau scans.csv --csv` | Un fichier **CSV** par scan |
| Obtenir des rapports PDF de scans réseau | `python main.py --scan-reseau scans.csv --pdf` | Un rapport **PDF** par scan (créé, attendu puis téléchargé automatiquement) |
| Récupérer les rapports agents (PCI) | `python main.py --scan-agent` | Les rapports *host-based* configurés, en PDF et CSV |

Fonctionnalités incluses : gestion automatique des lots de rapports, reprise sur erreur réseau, surveillance du quota d'appels API, prise en charge d'un proxy, journalisation (logs) complète.

---

## 🚀 Démarrage rapide (5 étapes)

> 💡 **Première fois ?** Suivez plutôt le guide pas à pas : **[docs/INSTALLATION.md](docs/INSTALLATION.md)**. Il explique chaque commande, pour Windows, Linux et macOS.

**Prérequis :** Python 3.8 ou plus récent, Git, et un compte Qualys **avec l'accès API activé**.

```powershell
# 1. Récupérer le projet
git clone https://github.com/0rasys/qualys-automation.git
cd qualys-automation

# 2. Créer et activer un environnement Python isolé
python -m venv venv
.\venv\Scripts\Activate.ps1          # Linux/macOS : source venv/bin/activate

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Renseigner vos identifiants Qualys
Copy-Item .env.example .env          # Linux/macOS : cp .env.example .env
notepad .env                         # remplacer your_username_here / your_password_here

# 5. Tester
python main.py --get30
```

> ⚠️ **Proxy :** par défaut, l'outil passe par le proxy `http://127.0.0.1:3128`. **Si vous n'avez pas de proxy**, ouvrez `config/settings.json` et mettez `"enabled": false` dans la section `proxy`. Détails : [docs/CONFIGURATION.md](docs/CONFIGURATION.md#section-api).

Si l'étape 5 affiche `✅ Connexion API réussie` puis un tableau de scans, **tout fonctionne** 🎉.

---

## 🧰 Les commandes disponibles

Toutes les commandes se lancent depuis un terminal, avec l'environnement virtuel activé :

```text
python main.py <MODE> [OPTIONS]
```

### Modes (un seul à la fois, obligatoire)

| Mode | Forme courte | Description |
|---|---|---|
| `--get30` | – | Liste les scans des 30 derniers jours et crée un fichier `last_30_scans_<date>.csv` directement réutilisable avec `--scan-reseau`. |
| `--scan-reseau FICHIER.csv` | `-sr` | Télécharge les scans réseau (VM/PC) listés dans le fichier CSV. **Nécessite `--csv` ou `--pdf`.** |
| `--scan-agent` | `-sa` | Génère et télécharge tous les rapports agents définis dans `config/templates.json`. |

### Options

| Option | Forme courte | Description |
|---|---|---|
| `--csv` | – | Avec `--scan-reseau` : télécharge les résultats bruts au format CSV (rapide). |
| `--pdf` | – | Avec `--scan-reseau` : génère des rapports PDF (plus long, car Qualys doit les fabriquer). |
| `--output-folder DOSSIER` | `-O` | Enregistre les fichiers dans `DOSSIER` au lieu du dossier par défaut. |
| `--version` | `-V` | Affiche la version de l'outil. |
| `--help` | `-h` | Affiche l'aide. |

### Exemples

```powershell
# Le workflow typique en 2 temps :
python main.py --get30                                        # 1) lister les scans → crée Downloads\last_30_scans_20261201_093000.csv
python main.py --scan-reseau Downloads\last_30_scans_20261201_093000.csv --pdf   # 2) télécharger leurs PDF

# Résultats CSV dans un dossier précis
python main.py --scan-reseau examples\scans_exemple.csv --csv -O C:\Rapports\Decembre

# Rapports agents
python main.py --scan-agent
```

Toutes les explications (ce qui se passe à l'écran, durée, nommage des fichiers, format du CSV d'entrée) : **[docs/UTILISATION.md](docs/UTILISATION.md)**.

---

## 📂 Où sont mes fichiers ?

| Quoi | Où (par défaut) | Modifiable via |
|---|---|---|
| Fichiers téléchargés | `Downloads/` **dans le dossier du projet** | `--output-folder` ou `reports.download_path` dans `config/settings.json` |
| Journal d'exécution (logs) | `logs/qualys_automation.log` | `logging.file` dans `config/settings.json` |

> ℹ️ Changement en v0.6.0 : auparavant, les fichiers allaient dans le dossier `Téléchargements` de votre profil Windows (`~/Downloads`).

---

## 📚 Documentation détaillée

| Document | Contenu |
|---|---|
| [docs/INSTALLATION.md](docs/INSTALLATION.md) | Installation pas à pas (Windows, Linux, macOS), du tout début jusqu'au premier test. |
| [docs/UTILISATION.md](docs/UTILISATION.md) | Chaque mode expliqué en détail, format du fichier CSV, fichiers produits, workflow recommandé. |
| [docs/CONFIGURATION.md](docs/CONFIGURATION.md) | Toutes les clés de `settings.json`, `templates.json` et `.env`, une par une. |
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | Fonctionnement interne : modules, flux d'exécution, appels API Qualys. Pour ceux qui veulent modifier le code. |
| [docs/DEPANNAGE.md](docs/DEPANNAGE.md) | Messages d'erreur courants et leurs solutions, FAQ, glossaire. |
| [CHANGELOG.md](CHANGELOG.md) | Historique des versions. |

---

## 🏗️ Structure du projet

```text
qualys-automation/
├── main.py                  # Point d'entrée : c'est le fichier que l'on exécute
├── requirements.txt         # Liste des bibliothèques Python nécessaires
├── .env.example             # Modèle du fichier d'identifiants (à copier en .env)
├── .env                     # VOS identifiants (à créer, jamais versionné)
├── config/
│   ├── settings.json        # Réglages : URL API, proxy, lots, logs…
│   └── templates.json       # Modèles de rapports Qualys à utiliser
├── src/
│   ├── __init__.py          # Numéro de version
│   ├── api/
│   │   └── qualys_client.py # Tous les échanges avec l'API Qualys
│   └── core/
│       ├── config.py        # Lecture de la configuration et du .env
│       └── exceptions.py    # Types d'erreurs propres à l'outil
├── examples/
│   └── scans_exemple.csv    # Exemple de fichier d'entrée pour --scan-reseau
├── docs/                    # Documentation détaillée
├── Downloads/               # (créé automatiquement) fichiers téléchargés
└── logs/                    # (créé automatiquement) journaux d'exécution
```

---

## 🔒 Sécurité

- 🔑 Vos identifiants sont **uniquement** dans `.env`, qui est exclu de git par `.gitignore`. **Ne le commitez jamais, ne l'envoyez jamais par e-mail ou messagerie.**
- 📄 Les dossiers `Downloads/` et `logs/`, ainsi que tous les fichiers `*.csv` et `*.pdf` (sauf `examples/`), sont aussi exclus de git : les résultats de scans contiennent des informations sensibles sur votre infrastructure.
- 👤 Utilisez de préférence un compte Qualys dédié à l'API, avec uniquement les droits nécessaires (lecture des scans, création de rapports).

---

## 🤝 Contribuer

1. Créer une branche : `git checkout -b feature/ma-modification`
2. Faire et tester ses modifications (`python main.py --help`, puis un vrai test avec `--get30`)
3. Mettre à jour `CHANGELOG.md` et, si besoin, la documentation dans `docs/`
4. Commit, push, puis ouvrir une Pull Request vers `main`

Pour publier une nouvelle version, suivez la procédure décrite dans [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md#publier-une-nouvelle-version).

---

## 📜 Licence

Usage interne Orasys. Aucune licence open source n'est accordée.

---

**Version :** 0.6.0 · **Dernière mise à jour :** 2026-12-01 · **Dépôt :** [github.com/0rasys/qualys-automation](https://github.com/0rasys/qualys-automation)
