# Architecture et fonctionnement interne

Ce document s'adresse à ceux qui veulent **comprendre ou modifier le code**. Pour simplement utiliser l'outil, [UTILISATION.md](UTILISATION.md) suffit.

---

## Sommaire

1. [Vue d'ensemble](#1-vue-densemble)
2. [Arborescence et rôle des fichiers](#2-arborescence-et-rôle-des-fichiers)
3. [Démarrage d'une exécution](#3-démarrage-dune-exécution)
4. [Flux de chaque mode](#4-flux-de-chaque-mode)
5. [Le client API (`QualysClient`)](#5-le-client-api-qualysclient)
6. [Appels à l'API Qualys](#6-appels-à-lapi-qualys)
7. [Gestion des erreurs](#7-gestion-des-erreurs)
8. [Modifier le code : recettes](#8-modifier-le-code--recettes)
9. [Publier une nouvelle version](#publier-une-nouvelle-version)

---

## 1. Vue d'ensemble

```text
              ┌──────────────────────────────────────────────┐
 Utilisateur  │ main.py                                      │
 ───────────► │  • lit les arguments (argparse)              │
  (terminal)  │  • lit le CSV d'entrée                       │
              │  • orchestre : lots, attente, téléchargement │
              └───────┬───────────────────────────┬──────────┘
                      │ utilise                   │ utilise
                      ▼                           ▼
       ┌───────────────────────────┐   ┌───────────────────────────┐
       │ src/core/config.py        │   │ src/api/qualys_client.py  │      HTTPS (+ proxy)    ┌──────────────┐
       │  • .env                   │   │  • authentification       │ ──────────────────────► │  API Qualys  │
       │  • config/settings.json   │──►│  • requêtes + reprises    │ ◄────────────────────── │  (XML/CSV/PDF)│
       │  • config/templates.json  │   │  • analyse XML            │                         └──────────────┘
       └───────────────────────────┘   │  • écriture des fichiers  │
                                       └───────────────────────────┘
```

- **Aucune base de données**, aucun service : c'est un script qui s'exécute, fait son travail et s'arrête.
- Dépendances externes : uniquement `requests` (HTTP) et `python-dotenv` (lecture de `.env`). Le reste est la bibliothèque standard de Python (`argparse`, `csv`, `logging`, `xml.etree`, `pathlib`…).

---

## 2. Arborescence et rôle des fichiers

| Fichier | Rôle |
|---|---|
| [`main.py`](../main.py) | **Point d'entrée.** Analyse des arguments, configuration des logs, lecture du CSV d'entrée, puis une fonction par mode : `process_get_last_30_scans`, `process_network_scans_csv`, `process_network_scans_pdf`, `process_agent_scans`. Contient aussi `wait_for_reports_completion` (attente de la fin des rapports). |
| [`src/__init__.py`](../src/__init__.py) | Contient `__version__`, la **seule source** du numéro de version. |
| [`src/core/config.py`](../src/core/config.py) | `ConfigManager` lit les fichiers JSON et le `.env`. Il expose `config.api`, `config.reports`, `config.logging` (sous forme de *dataclasses*) et `get_scan_templates()` / `get_host_templates()`. Une instance globale `config` est créée à l'import. Contient aussi `PROJECT_ROOT` et `resolve_path()`. |
| [`src/core/exceptions.py`](../src/core/exceptions.py) | Les types d'erreurs de l'outil (voir [§7](#7-gestion-des-erreurs)). |
| [`src/api/qualys_client.py`](../src/api/qualys_client.py) | `QualysClient` : **tout** le dialogue avec Qualys (voir [§5](#5-le-client-api-qualysclient)). |
| `config/settings.json`, `config/templates.json` | Configuration (voir [CONFIGURATION.md](CONFIGURATION.md)). |
| `examples/scans_exemple.csv` | Exemple de fichier d'entrée. |

---

## 3. Démarrage d'une exécution

```text
python main.py --scan-reseau scans.csv --pdf
│
├─ 1. Console forcée en UTF-8 (sinon les emojis plantent sous Windows)
├─ 2. Import de src.core.config
│      └─ ConfigManager() : charge .env, settings.json, templates.json
│         (fichier absent ou JSON invalide → ConfigurationError → message ❌, sortie 1)
├─ 3. parse_arguments()         (--help et --version s'arrêtent ici)
├─ 4. setup_logging()           → logs/qualys_automation.log (rotation, UTF-8)
├─ 5. Contrôle : --scan-reseau exige --csv ou --pdf
├─ 6. config.api                → vérifie QUALYS_USERNAME / QUALYS_PASSWORD
├─ 7. QualysClient(...)         → session HTTP : authentification Basic, proxy
├─ 8. Test de connexion         → POST /msp/user_list.php (doit répondre 200)
└─ 9. Appel de la fonction du mode choisi
```

Les identifiants ne sont vérifiés qu'à l'étape 6. Ainsi, `--help` et `--version` fonctionnent même sans `.env`.

---

## 4. Flux de chaque mode

### `--get30` → `process_get_last_30_scans()`

```text
GET /api/2.0/fo/scan/?action=list            (scans des 30 derniers jours, défaut Qualys)
  └─ pour chaque <SCAN> : TITLE, LAUNCH_DATETIME, REF, TYPE
       ├─ affichage en tableau
       └─ écriture CSV  id=REF, title = TITLE ('#'→'IVS-') + '-' + AAAAMMJJ
```

### `--scan-reseau X --csv` → `process_network_scans_csv()`

```text
parse_csv(X) → [{id, title}, ...]
pour chaque scan :
  POST /api/2.0/fo/scan/  action=fetch, scan_ref=id, mode=extended, output_format=csv_extended
  └─ flux écrit dans <dossier>/<title>.csv
```

### `--scan-reseau X --pdf` → `process_network_scans_pdf()`

```text
parse_csv(X) ; template = scan_based_reports[0]
pour chaque lot de batch_size scans :
  pour chaque scan du lot :
     POST /api/2.0/fo/report/  action=launch, report_type=Scan, template_id, output_format=pdf,
                               report_refs=id, report_title=title      → ID du rapport
     pause pause_between_reports
  pause fixe 30 s
  wait_for_reports_completion(ids)
     tant qu'il reste des rapports et que le temps < max_wait_for_slots :
        pour chaque rapport : POST /api/2.0/fo/report/ action=list, id → STATUS/STATE
           Finished → terminé ; Error/Cancelled → abandonné ; autre → on attend
        pause slot_check_interval
  pour chaque rapport terminé : download_report(id)
     POST action=list (titre + format) puis POST action=fetch → <dossier>/<titre nettoyé>.<format>
```

### `--scan-agent` → `process_agent_scans()`

Identique au mode PDF, à deux différences près :

- il n'y a **pas de CSV d'entrée** ni de lots : un rapport est lancé par élément de `host_based_reports`, tous en même temps ;
- l'appel `launch` est fait **sans** `report_type` ni `report_refs` (rapport *host-based*, qui porte sur tout le périmètre défini dans le modèle).

---

## 5. Le client API (`QualysClient`)

| Méthode | Rôle |
|---|---|
| `_make_request(method, endpoint, **kwargs)` | **Point de passage unique** de toutes les requêtes. Il ajoute le timeout, vérifie le quota, réessaie en cas d'erreur réseau ou HTTP (`max_retries`, attente exponentielle 1-2-4 s), attend 60 s sur un HTTP 429, attend la durée indiquée par Qualys (sinon 30-60-90 s) sur un HTTP 409 et lève `AuthenticationError` sur un 401. |
| `_check_rate_limit()` / `_update_rate_limit_info()` | Lisent l'en-tête `X-RateLimit-Remaining` et alertent, voire demandent une confirmation, quand le quota est presque épuisé. |
| `_parse_xml_response()` | Analyse le XML renvoyé par Qualys (`ParsingError` en cas d'échec). |
| `_get_download_dir(path)` | Détermine le dossier de sortie (`--output-folder`, sinon `download_path`) et le crée. |
| `get_last_30_scans()` | Liste des scans. |
| `get_scan(scan_ref, output_format, filename, download_path)` | Téléchargement direct d'un scan. Utilisé par le mode `--csv`. |
| `download_scan(...)` | Variante de `get_scan` (nom de fichier = référence du scan). **Non utilisée** par `main.py`. |
| `create_report_scanbased(...)` / `create_report_hostbased(...)` | Lancement d'un rapport. Renvoient son ID, extrait de `ITEM_LIST/ITEM/VALUE`. |
| `check_report_status(id)` | Renvoie `Running`, `Finished`, `Error`, `Cancelled`… |
| `download_report(id, path)` | Télécharge un rapport terminé. |
| `get_report_info`, `get_running_reports(_count)`, `wait_for_report_slots`, `get_rate_limit_info` | Utilitaires disponibles mais **non utilisés** par `main.py` actuellement. |

**Authentification :** HTTP Basic (`Authorization: Basic base64(user:password)`), avec l'en-tête `X-Requested-With` exigé par l'API Qualys.

---

## 6. Appels à l'API Qualys

| Endpoint | Paramètres | Utilisé par |
|---|---|---|
| `POST /msp/user_list.php` | – | Test de connexion au démarrage |
| `GET /api/2.0/fo/scan/` | `action=list` | `--get30` |
| `POST /api/2.0/fo/scan/` | `action=fetch`, `scan_ref`, `mode=extended`, `output_format` | `--csv` |
| `POST /api/2.0/fo/report/` | `action=launch`, `template_id`, `output_format`, `report_title` (+ `report_type=Scan`, `report_refs`) | `--pdf`, `--scan-agent` |
| `POST /api/2.0/fo/report/` | `action=list`, `id` | Suivi de l'état, métadonnées avant téléchargement |
| `POST /api/2.0/fo/report/` | `action=fetch`, `id` | Téléchargement d'un rapport |

Documentation officielle : [Qualys VM/PC API User Guide](https://www.qualys.com/docs/qualys-api-vmpc-user-guide.pdf).

---

## 7. Gestion des erreurs

```text
QualysAutomationError            (base)
├── ConfigurationError           fichier de config absent/invalide, identifiants manquants
├── APIError                     échec réseau/HTTP après reprises, réponse inattendue
│   └── AuthenticationError      HTTP 401 (identifiants refusés)
└── ParsingError                 XML illisible
```

Principes :

- **Erreurs globales** (configuration, connexion API, Ctrl+C) : elles sont interceptées dans `main()`, qui affiche un message `❌` avec une piste `💡`, journalise l'erreur et sort avec le code 1.
- **Erreurs sur un élément** (un scan, un rapport) : elles sont interceptées dans la boucle. L'élément est signalé `❌` et **le traitement continue** avec les suivants.
- Toute erreur inattendue est journalisée avec la trace complète (`logger.exception`) dans le fichier de log.

---

## 8. Modifier le code : recettes

**Préparer un environnement de développement :** suivez [INSTALLATION.md](INSTALLATION.md), puis ouvrez le dossier dans VS Code et sélectionnez l'interpréteur `venv` (*Python: Select Interpreter*).

**Ajouter une option en ligne de commande :**

1. Déclarez-la dans `parse_arguments()` (`main.py`).
2. Utilisez `args.mon_option` dans `main()`.
3. Documentez-la dans `README.md` (tableau des options) et `docs/UTILISATION.md`.

**Ajouter un appel API :**

1. Ajoutez une méthode dans `QualysClient`, en passant **toujours** par `self._make_request(...)` pour bénéficier des reprises, du timeout et du suivi du quota.
2. Suivez le modèle existant : `try` / `except`, en relançant tel quel les `APIError`, `AuthenticationError` et `ParsingError`, et en enveloppant les autres exceptions dans une `APIError`.

**Ajouter un réglage :**

1. Ajoutez la clé dans `config/settings.json`.
2. S'il s'agit des sections `reports` ou `logging`, ajoutez **aussi** le champ dans la *dataclass* correspondante de `config.py` (`ReportsConfig`, `LoggingConfig`). Sinon, Python lèvera `TypeError: unexpected keyword argument`.
3. Documentez-le dans `docs/CONFIGURATION.md`.

**Tester sans risque :**

- `python main.py --help` et `--version` ne contactent pas Qualys ;
- `--get30` et `--csv` sont en lecture seule ;
- `--pdf` et `--scan-agent` **créent des rapports** dans Qualys.

---

## Publier une nouvelle version

1. Mettre à jour `__version__` dans [`src/__init__.py`](../src/__init__.py).
2. Ajouter une section `## [x.y.z] - AAAA-MM-JJ` en haut de [`CHANGELOG.md`](../CHANGELOG.md), et mettre à jour le pied de page du `README.md`.
3. Créer une branche `release/vx.y.z`, ouvrir une Pull Request vers `main`, puis la fusionner.
4. Créer et pousser le tag, puis la release GitHub :

   ```powershell
   git checkout main
   git pull
   git tag -a vx.y.z -m "Release vx.y.z"
   git push origin vx.y.z
   gh release create vx.y.z --title "vx.y.z" --notes-file notes.md
   ```

Numérotation ([SemVer](https://semver.org/lang/fr/)) : `x` pour un changement incompatible, `y` pour une nouvelle fonctionnalité ou un changement de comportement, `z` pour une simple correction.
