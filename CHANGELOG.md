# Changelog

Toutes les évolutions notables de ce projet sont documentées ici.

Le format suit [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/) et le projet utilise le [versionnage sémantique](https://semver.org/lang/fr/).

---

## [0.6.1] - 2026-12-29

### 🐛 Corrigé
- `--scan-reseau --csv` échouait avec `409 Client Error: Conflict`. Le timeout de 30 s, réellement appliqué depuis la v0.6.0, coupait les téléchargements de scans plus longs ; la nouvelle tentative était alors refusée par Qualys, le premier appel étant encore en cours.
- Après un HTTP 409, l'outil attend la durée indiquée par Qualys (sinon 30, 60 puis 90 s) avant de réessayer, au lieu de 1, 2 puis 4 s.

### ✨ Ajouté
- `api.download_timeout` (600 s par défaut) : timeout propre aux téléchargements de scans et de rapports.

---

## [0.6.0] - 2026-12-01

### 📚 Documentation
- **README entièrement réécrit** : présentation pour débutants, démarrage rapide en 5 étapes, tableau des commandes, emplacement des fichiers. Les références à des fichiers inexistants (`src/ui/menu_manager.py`, `data/qualys_vuln.db`, `LICENSE`) ont été retirées.
- **Nouveau dossier `docs/`** :
  - `INSTALLATION.md` : installation pas à pas (Windows, Linux, macOS), de l'installation de Python jusqu'au premier test.
  - `UTILISATION.md` : chaque mode en détail, format du CSV d'entrée, fichiers produits, logs, quota API, automatisation.
  - `CONFIGURATION.md` : référence de toutes les clés de `settings.json`, `templates.json` et `.env`, en précisant celles qui sont réellement utilisées.
  - `ARCHITECTURE.md` : fonctionnement interne, flux de chaque mode, appels API, procédure de release.
  - `DEPANNAGE.md` : erreurs courantes et solutions, FAQ, glossaire.
- `.env.example` est commenté pas à pas.
- Ajout d'un fichier d'exemple : `examples/scans_exemple.csv`.

### ✨ Ajouté
- Mode `--get30` : liste les scans des 30 derniers jours et produit un CSV (`id,title`) directement réutilisable avec `--scan-reseau`.
- Option `--version` (`-V`).
- Le numéro de version est centralisé dans `src/__init__.py` (`__version__`).
- Rotation automatique du fichier de log (`max_bytes`, `backup_count`), avec écriture en UTF-8.

### 🔄 Modifié
- **Dossier de téléchargement par défaut** : sans `--output-folder`, les fichiers sont désormais enregistrés dans `reports.download_path` de `settings.json`, soit par défaut `<projet>/Downloads`. Avant, ils allaient dans `~/Downloads`. Pour retrouver l'ancien comportement : `"download_path": "~/Downloads"`.
- Les chemins (`config/`, `.env`, `logs/`, `Downloads/`) sont résolus à partir du dossier du projet : l'outil peut être lancé depuis n'importe quel dossier.
- `--help` et `--version` fonctionnent sans fichier `.env`.
- Les erreurs de configuration (fichier absent, JSON invalide, identifiants manquants) affichent un message clair au lieu d'une trace Python.

### 🐛 Corrigé
- `api.timeout` n'avait aucun effet. Il est maintenant appliqué à chaque requête.
- Plantage possible à l'affichage des emojis sur les consoles Windows (encodage cp1252).
- Création des dossiers de sortie imbriqués (`mkdir` avec `parents=True`).

### 🗑️ Supprimé
- Dépendance `inquirer`, qui n'était pas utilisée.

---

## [0.5.0] - 2025-09-30

Refactoring majeur.

### 🔒 Sécurité
- Ajout de `.gitignore` : exclusion de `.env`, des logs, des téléchargements, des bases de données et des caches Python.
- Ajout de `.env.example` : les identifiants ne sont plus dans le dépôt.

### ✨ Ajouté
- Système de logging (fichier) configuré par `settings.json`.
- `wait_for_reports_completion()` : suivi de l'état des rapports, avec timeout et détection des rapports en erreur ou annulés.

### 🔧 Modifié
- Code découpé en fonctions par mode : `process_network_scans_csv`, `process_network_scans_pdf`, `process_agent_scans`.
- Utilisation de la configuration (`batch_size`, `pause_between_reports`, `max_wait_for_slots`, `slot_check_interval`) à la place de valeurs écrites en dur.
- Gestion d'erreurs renforcée : le traitement continue en cas d'échec sur un élément.
- Parser CSV : validation du fichier et messages d'erreur détaillés.
- Annotations de type et docstrings sur toutes les fonctions.

### 🐛 Corrigé
- Suppression d'une fonction `main()` dupliquée.

---

## [0.3] - 2025-07-29

Versions initiales (branche `dev-v0.3`) : téléchargement de scans réseau CSV/PDF et de rapports agents.

[0.6.1]: https://github.com/0rasys/qualys-automation/releases/tag/v0.6.1
[0.6.0]: https://github.com/0rasys/qualys-automation/releases/tag/v0.6.0
