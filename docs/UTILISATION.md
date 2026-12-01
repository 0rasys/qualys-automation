# Guide d'utilisation

Ce guide explique **chaque mode** de l'outil : ce qu'il fait, ce qui s'affiche, combien de temps il prend et quels fichiers il produit.

> Prérequis : l'outil est installé et `python main.py --get30` fonctionne (voir [INSTALLATION.md](INSTALLATION.md)). Toutes les commandes se lancent **depuis le dossier du projet, avec l'environnement virtuel activé** (`(venv)` visible dans le terminal).

---

## Sommaire

1. [Vue d'ensemble](#1-vue-densemble)
2. [Le workflow recommandé](#2-le-workflow-recommandé)
3. [Mode `--get30` : lister les scans récents](#3-mode---get30--lister-les-scans-récents)
4. [Le fichier CSV d'entrée](#4-le-fichier-csv-dentrée)
5. [Mode `--scan-reseau … --csv` : résultats bruts](#5-mode---scan-reseau----csv--résultats-bruts)
6. [Mode `--scan-reseau … --pdf` : rapports PDF](#6-mode---scan-reseau----pdf--rapports-pdf)
7. [Mode `--scan-agent` : rapports agents](#7-mode---scan-agent--rapports-agents)
8. [Choisir le dossier de sortie](#8-choisir-le-dossier-de-sortie)
9. [Lire les logs](#9-lire-les-logs)
10. [Quota d'appels API](#10-quota-dappels-api)
11. [Automatiser (tâche planifiée)](#11-automatiser-tâche-planifiée)

---

## 1. Vue d'ensemble

```text
python main.py  --get30                              → liste des scans (+ CSV)
python main.py  --scan-reseau FICHIER.csv  --csv     → résultats bruts CSV
python main.py  --scan-reseau FICHIER.csv  --pdf     → rapports PDF
python main.py  --scan-agent                         → rapports agents (PCI)
                [--output-folder DOSSIER]            → (option) où enregistrer
```

Quel que soit le mode, l'outil commence toujours par :

1. charger la configuration (`config/settings.json`, `config/templates.json`, `.env`) ;
2. **vérifier la connexion à l'API Qualys**. En cas d'échec, il s'arrête immédiatement, avant toute autre action.

```text
⚙️  Chargement de la configuration...
   API: qualysapi.qualys.eu
   Proxy: Activé
🔗 Initialisation du client Qualys...
🔗 Vérification de la connexion API...
✅ Connexion API réussie
```

> Un *mode* est obligatoire, et un seul à la fois. `python main.py` seul affiche une erreur d'utilisation.

---

## 2. Le workflow recommandé

Le plus simple pour récupérer les rapports des scans récents :

```text
 ┌──────────────────────┐     ┌───────────────────────────┐     ┌────────────────────────────────┐
 │ 1. python main.py    │     │ 2. Ouvrir le CSV produit  │     │ 3. python main.py              │
 │    --get30           │ ──► │    et supprimer les lignes│ ──► │    --scan-reseau <fichier.csv> │
 │                      │     │    des scans inutiles     │     │    --pdf   (ou --csv)          │
 └──────────────────────┘     └───────────────────────────┘     └────────────────────────────────┘
```

1. `--get30` crée `Downloads/last_30_scans_<date>_<heure>.csv`, qui contient **tous** les scans des 30 derniers jours.
2. Ouvrez ce fichier (Excel, Notepad…) et **supprimez les lignes** des scans dont vous n'avez pas besoin. Gardez la première ligne `id,title`. Vous pouvez aussi modifier les titres : ils serviront de noms de fichiers.
   > ⚠️ Avec Excel, enregistrez en **CSV UTF-8 (délimité par des virgules)**. Un Excel français enregistre parfois avec des `;` : le fichier ne serait alors pas reconnu.
3. Lancez le téléchargement avec ce fichier.

---

## 3. Mode `--get30` : lister les scans récents

```powershell
python main.py --get30
python main.py --get30 -O C:\Rapports      # enregistre le CSV ailleurs
```

**Ce qu'il fait :**

- demande à Qualys la liste des scans. Par défaut, l'API Qualys renvoie les scans lancés **au cours des 30 derniers jours**, d'où le nom de l'option ;
- les affiche sous forme de tableau (titre, date, type, identifiant) ;
- enregistre un fichier `last_30_scans_AAAAMMJJ_HHMMSS.csv`.

**Le fichier produit** est directement utilisable avec `--scan-reseau`. Les titres y sont légèrement transformés pour faire de bons noms de fichiers :

| Dans Qualys | Dans le CSV |
|---|---|
| titre `#42 Scan mensuel`, lancé le 28/11/2026 | `IVS-42 Scan mensuel-20261128` |

Concrètement, le `#` devient `IVS-`, et la date de lancement est ajoutée à la fin au format `AAAAMMJJ`.

Exemple de contenu :

```csv
id,title
scan/1764367200.12345,IVS-42 Scan mensuel serveurs-20261128
scan/1764280800.12346,IVS-43 Scan DMZ-20261127
```

**Durée :** quelques secondes. **Modifie Qualys :** non (lecture seule).

---

## 4. Le fichier CSV d'entrée

Le mode `--scan-reseau` prend en paramètre un fichier CSV qui indique **quels scans** télécharger. Trois formats sont reconnus automatiquement.

### Format 1 : colonnes `id` et `title` (recommandé)

C'est le format produit par `--get30`. Un modèle est fourni : [`examples/scans_exemple.csv`](../examples/scans_exemple.csv).

```csv
id,title
scan/1700000000.12345,IVS-Exemple-Scan-Production-20261101
scan/1700000000.12346,IVS-Exemple-Scan-Recette-20261102
```

- `id` : la **référence du scan** Qualys (`scan/…`). Dans l'interface Qualys, elle s'affiche dans les détails du scan (*Scans → clic sur un scan → Reference*).
- `title` : le nom que vous voulez donner au fichier téléchargé.
- Le nom et l'ordre des colonnes sont libres, du moment qu'il y a une colonne `id` et une colonne `title` (majuscules/minuscules indifférentes). Les autres colonnes sont ignorées.

### Format 2 : une seule colonne d'identifiants

```csv
scan_id
scan/1700000000.12345
scan/1700000000.12346
```

La première ligne (en-tête) est ignorée, quel que soit son contenu. Le titre est généré automatiquement : `Scan 1700000000.12345`.

> ⚠️ Dans ce format, le préfixe `scan/` est **retiré** de l'identifiant (`1700000000.12345`). Si Qualys refuse ces identifiants, utilisez plutôt le format 1.

### Format 3 : au moins deux colonnes, noms quelconques

```csv
reference,nom
scan/1700000000.12345,Scan Production
```

La **1re colonne** est lue comme identifiant et la **2e** comme titre. Les colonnes suivantes sont ignorées.

### Règles communes

- Séparateur : **virgule** (`,`). Le point-virgule n'est pas supporté.
- Encodage : **UTF-8**.
- Au moins une ligne d'en-tête et une ligne de données ; les lignes vides sont ignorées.
- Évitez les caractères interdits dans les noms de fichiers Windows (`\ / : * ? " < > |`) dans les titres du mode `--csv`, car le titre y est utilisé tel quel comme nom de fichier.
- Évitez les virgules à l'intérieur des titres (formats 2 et 3).

---

## 5. Mode `--scan-reseau … --csv` : résultats bruts

```powershell
python main.py --scan-reseau examples\scans_exemple.csv --csv
```

**Ce qu'il fait :** pour chaque ligne du CSV, il télécharge directement les résultats du scan au format **CSV étendu** (`csv_extended`) : une ligne par vulnérabilité détectée, avec tous les détails.

**Affichage :**

```text
📊 Traitement de 2 scan(s) réseau au format CSV...
📥 Téléchargement du scan: IVS-Exemple-Scan-Production-20261101 (ID: scan/1700000000.12345)
✅ Fichier sauvegardé: C:\...\qualys-automation\Downloads\IVS-Exemple-Scan-Production-20261101.csv
📥 Téléchargement du scan: IVS-Exemple-Scan-Recette-20261102 (ID: scan/1700000000.12346)
✅ Fichier sauvegardé: C:\...\qualys-automation\Downloads\IVS-Exemple-Scan-Recette-20261102.csv

📈 Résumé: 2/2 scan(s) téléchargé(s) avec succès
```

**Fichiers produits :** `<title>.csv`. Un fichier existant du même nom est **écrasé**.

**Durée :** de quelques secondes à quelques minutes par scan, selon sa taille. **Modifie Qualys :** non.

Si un scan échoue, l'outil affiche `❌` pour celui-ci et **continue avec les suivants**.

---

## 6. Mode `--scan-reseau … --pdf` : rapports PDF

```powershell
python main.py --scan-reseau examples\scans_exemple.csv --pdf
```

**Ce qu'il fait :** contrairement au mode CSV, un PDF n'existe pas tout fait dans Qualys. Il faut demander à Qualys de **générer un rapport** à partir d'un *modèle* (template), attendre qu'il soit prêt, puis le télécharger. L'outil enchaîne tout cela, **par lots** pour ne pas saturer Qualys :

```text
Pour chaque lot de 4 scans (batch_size) :
  1. Demande la création d'un rapport PDF par scan   (pause de 2 s entre chaque)
  2. Attend 30 s que Qualys démarre la génération
  3. Vérifie l'état des rapports toutes les 30 s     (slot_check_interval)
     jusqu'à ce qu'ils soient « Finished »,
     ou au maximum 30 min                            (max_wait_for_slots)
  4. Télécharge les rapports terminés
Puis lot suivant.
```

Le modèle de rapport utilisé est le **premier** de la liste `scan_based_reports` de `config/templates.json` (voir [CONFIGURATION.md](CONFIGURATION.md#templatesjson)).

**Affichage :**

```text
📊 Traitement de 6 scan(s) réseau au format PDF...

📦 Batch 1/2 (4 scans)
📝 Création du rapport pour: IVS-42 Scan mensuel serveurs-20261128
📝 Création du rapport pour: IVS-43 Scan DMZ-20261127
...
⏳ Attente du démarrage des rapports (30s)...
✅ Rapport 1234567 terminé
✅ Rapport 1234568 terminé
...
✅ Rapport téléchargé: C:\...\Downloads\IVS-42_Scan_mensuel_serveurs-20261128.pdf
...
📦 Batch 2/2 (2 scans)
...
📈 Résumé: 6/6 rapport(s) téléchargé(s) avec succès
```

**Fichiers produits :** `<titre nettoyé>.pdf`. Le nettoyage garde uniquement les lettres, les chiffres, les espaces, `-` et `_`, puis remplace les espaces par `_`.

**Durée :** de quelques minutes à plusieurs dizaines de minutes, selon le nombre de scans et la charge de Qualys. **Laissez le terminal ouvert.**

**Modifie Qualys :** oui. Les rapports générés apparaissent dans *Reports* de l'interface Qualys et y restent, conformément à la politique de rétention de votre compte.

**Rapports en erreur ou trop longs :**

- un rapport à l'état `Error` ou `Cancelled` est signalé par `⚠️` puis ignoré ;
- si des rapports ne sont pas terminés après `max_wait_for_slots` secondes, l'outil affiche `⚠️ Timeout atteint` et **passe au lot suivant**. Ces rapports continueront de se générer côté Qualys, et vous pourrez les télécharger depuis l'interface web.

---

## 7. Mode `--scan-agent` : rapports agents

```powershell
python main.py --scan-agent
```

**Ce qu'il fait :** les *agents* Qualys sont des logiciels installés sur les machines, qui remontent eux-mêmes leurs vulnérabilités. Il n'y a donc pas de « scan » à choisir : l'outil génère **un rapport par modèle** listé dans `host_based_reports` de `config/templates.json`, attend qu'ils soient prêts, puis les télécharge. Aucun fichier CSV n'est nécessaire en entrée.

Avec la configuration fournie, 4 rapports sont produits (Distribution / NoDistribution, chacun en PDF et en CSV) :

```text
📊 Traitement de 4 rapport(s) agent...
📝 Création du rapport: #19-PCI-HostBased_Distribution_Report
📝 Création du rapport: #19-PCI-HostBased_Distribution_Report
📝 Création du rapport: #20-PCI-HostBased_NoDistribution_Report
📝 Création du rapport: #20-PCI-HostBased_NoDistribution_Report
⏳ Attente du démarrage des rapports (30s)...
...
✅ Rapport téléchargé: C:\...\Downloads\19-PCI-HostBased_Distribution_Reportpdf.pdf
✅ Rapport téléchargé: C:\...\Downloads\19-PCI-HostBased_Distribution_Reportcsv.csv
...
📈 Résumé: 4/4 rapport(s) téléchargé(s) avec succès
```

**Fichiers produits :** le nom du modèle nettoyé (le `#` et le point sont supprimés), suivi de l'extension. Par exemple `19-PCI-HostBased_Distribution_Reportpdf.pdf`.

**Durée :** souvent plusieurs minutes, car ces rapports couvrent tout le parc. **Modifie Qualys :** oui (rapports créés). Contrairement au mode PDF, les rapports ne sont pas traités par lots : ils sont tous lancés en même temps.

Pour ajouter, retirer ou modifier les rapports produits, éditez `host_based_reports` (voir [CONFIGURATION.md](CONFIGURATION.md#templatesjson)).

---

## 8. Choisir le dossier de sortie

Par ordre de priorité :

1. l'option `--output-folder DOSSIER` (ou `-O DOSSIER`), si elle est donnée ;
2. sinon, `reports.download_path` de `config/settings.json`, qui vaut `Downloads` par défaut, c'est-à-dire `<dossier du projet>/Downloads`.

Le dossier est **créé automatiquement** s'il n'existe pas, sous-dossiers compris.

```powershell
python main.py --scan-agent -O "C:\Rapports Qualys\2026-12"     # guillemets si le chemin contient des espaces
python main.py --scan-reseau scans.csv --pdf -O ..\rapports      # chemin relatif au dossier courant
```

---

## 9. Lire les logs

Chaque exécution est tracée dans `logs/qualys_automation.log`. On y trouve plus de détails qu'à l'écran : horodatage, identifiants des rapports, erreurs complètes.

```powershell
# Afficher les 50 dernières lignes
Get-Content logs\qualys_automation.log -Tail 50 -Encoding utf8     # Linux/macOS : tail -n 50 logs/qualys_automation.log

# Suivre le log en direct pendant une exécution (dans un 2e terminal)
Get-Content logs\qualys_automation.log -Wait -Tail 20 -Encoding utf8   # Linux/macOS : tail -f logs/qualys_automation.log
```

Exemple de ligne :

```text
2026-12-01 09:31:12,345 - __main__ - INFO - Rapport téléchargé: C:\...\Downloads\IVS-43_Scan_DMZ-20261127.pdf
```

Le fichier « tourne » automatiquement : au-delà de 10 Mo, il est renommé `.log.1`, `.log.2`… et les 5 plus récents sont conservés. Pour plus de détails, passez `logging.level` à `"DEBUG"` (voir [CONFIGURATION.md](CONFIGURATION.md#section-logging)).

---

## 10. Quota d'appels API

Qualys limite le nombre d'appels API par compte et par période. Quand Qualys transmet cette information, l'outil affiche le nombre d'appels restants :

```text
📊 Requêtes API restantes: 287
```

- **Moins de 10 restants :** un avertissement `⚠️ ATTENTION` s'affiche.
- **Moins de 5 restants :** l'outil **s'arrête et vous demande** `Continuer quand même? (oui/non)`. Répondez `non` pour préserver votre quota, puis relancez plus tard (le quota se réinitialise en général au bout d'une heure).
- **Quota dépassé** (erreur HTTP 429) : l'outil attend 60 secondes puis réessaie automatiquement.

Chaque scan téléchargé en CSV coûte 1 appel. Chaque rapport PDF ou agent en coûte plusieurs : 1 pour la création, 1 par vérification d'état toutes les 30 s, puis 2 pour le téléchargement. Pour de gros volumes, augmentez `slot_check_interval` (voir [CONFIGURATION.md](CONFIGURATION.md#reportscreation_controls)).

---

## 11. Automatiser (tâche planifiée)

L'outil peut être lancé automatiquement, par exemple chaque 1er du mois avec `--scan-agent`.

**Windows (Planificateur de tâches)** : créez une tâche avec les paramètres suivants.

- **Programme** : `C:\Users\vous\Documents\qualys-automation\venv\Scripts\python.exe` (le Python **du venv**, pour ne pas avoir à l'activer)
- **Arguments** : `main.py --scan-agent -O "D:\Rapports\Agents"`
- **Commencer dans** : `C:\Users\vous\Documents\qualys-automation`

**Linux (cron)** :

```cron
0 6 1 * *  cd /opt/qualys-automation && ./venv/bin/python main.py --scan-agent -O /data/rapports >> logs/cron.log 2>&1
```

> ⚠️ En exécution automatique, personne ne peut répondre à la question `Continuer quand même? (oui/non)` du quota API. Planifiez donc les exécutions en dehors des périodes de forte utilisation de l'API.

> ℹ️ Le code de retour vaut `0` si l'exécution s'est terminée, même si certains téléchargements ont échoué : vérifiez la ligne `📈 Résumé` ou les logs. Il vaut `1` en cas d'erreur de configuration, d'erreur de connexion à l'API ou d'interruption.
