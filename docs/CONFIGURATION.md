# Référence de configuration

L'outil se règle avec **trois fichiers**, tous à la racine du projet :

| Fichier | Contenu | Versionné (git) ? |
|---|---|---|
| `.env` | Vos **identifiants** Qualys (secrets) | ❌ Non, jamais |
| `config/settings.json` | Les **réglages techniques** : API, proxy, lots, dossiers, logs | ✅ Oui |
| `config/templates.json` | Les **modèles de rapports** Qualys à utiliser | ✅ Oui |

> 📍 Les chemins relatifs (comme `Downloads` ou `logs/...`) sont toujours calculés **à partir du dossier du projet**, quel que soit le dossier depuis lequel vous lancez `main.py`.

> ✏️ **Syntaxe JSON** : guillemets doubles `"`, virgule entre deux éléments mais **pas après le dernier**, `true` / `false` en minuscules sans guillemets, nombres sans guillemets. Pour vérifier un fichier, ouvrez-le dans VS Code (les erreurs sont soulignées en rouge) ou lancez `python -m json.tool config\settings.json`.

Légende de la colonne « Utilisé ? » :

- ✅ le réglage a un effet ;
- ⏸️ le réglage est lu, mais **n'a actuellement aucun effet** (réservé pour une évolution future, ou hérité d'une ancienne version).

---

## Sommaire

- [.env](#env)
- [settings.json](#settingsjson)
  - [Section `api`](#section-api)
  - [Section `reports`](#section-reports)
  - [`reports.creation_controls`](#reportscreation_controls)
  - [Section `logging`](#section-logging)
- [templates.json](#templatesjson)
  - [Trouver le `template_id` d'un modèle Qualys](#trouver-le-template_id-dun-modèle-qualys)
- [Exemples de configurations](#exemples-de-configurations)

---

## .env

Créé en copiant `.env.example` (voir [INSTALLATION.md, étape 6](INSTALLATION.md#6-renseigner-vos-identifiants-qualys-env)).

| Variable | Obligatoire | Utilisé ? | Description |
|---|---|---|---|
| `QUALYS_USERNAME` | **Oui** | ✅ | Identifiant du compte Qualys. Le compte doit avoir l'**accès API** activé. |
| `QUALYS_PASSWORD` | **Oui** | ✅ | Mot de passe de ce compte. |
| `ENVIRONMENT`, `DEBUG` | Non | ⏸️ | Non utilisées. Pour plus de détails dans les logs, utilisez `logging.level` à la place. |
| `DATABASE_URL`, `RT_BASE_URL`, `RT_USERNAME`, `RT_PASSWORD` | Non | ⏸️ | Réservées aux évolutions futures (base de données, intégration Request Tracker). |

**Alternative au fichier `.env` :** les variables peuvent aussi être définies comme variables d'environnement du système. C'est pratique pour un serveur ou une tâche planifiée. Une variable déjà définie dans l'environnement **prend le dessus** sur le fichier `.env`.

```powershell
$env:QUALYS_USERNAME = "abcde_xy12"     # valable pour la session PowerShell en cours
```

**Si une variable manque**, l'outil s'arrête avec :

```text
❌ Erreur de configuration: Identifiants Qualys manquants. Renseignez QUALYS_USERNAME et QUALYS_PASSWORD dans le fichier ...\.env
```

---

## settings.json

Fichier complet livré par défaut :

```json
{
  "api": {
    "base_url": "qualysapi.qualys.eu",
    "timeout": 30,
    "download_timeout": 600,
    "max_retries": 3,
    "proxy": {
      "enabled": true,
      "url": "http://127.0.0.1:3128"
    },
    "rate_limiting": {
      "max_requests_per_hour": 300,
      "warning_threshold": 50,
      "critical_threshold": 10,
      "pause_on_limit": true
    }
  },
  "reports": {
    "max_concurrent": 8,
    "max_running_reports": 8,
    "download_path": "Downloads",
    "formats": ["pdf", "csv"],
    "cleanup_after_days": 30,
    "creation_controls": {
      "check_slots_before_creation": true,
      "max_wait_for_slots": 1800,
      "slot_check_interval": 30,
      "pause_between_reports": 2,
      "batch_size": 4
    }
  },
  "logging": {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": "logs/qualys_automation.log",
    "max_bytes": 10485760,
    "backup_count": 5
  }
}
```

### Section `api`

| Clé | Type | Défaut | Utilisé ? | Description |
|---|---|---|---|---|
| `base_url` | texte | `qualysapi.qualys.eu` | ✅ | Adresse du serveur API de **votre** plateforme Qualys, **sans** `https://`. Voir le tableau de correspondance dans [INSTALLATION.md, étape 7](INSTALLATION.md#a-ladresse-de-lapi-base_url). |
| `timeout` | nombre (s) | `30` | ✅ | Temps maximum d'attente d'une réponse du serveur, hors téléchargements. |
| `download_timeout` | nombre (s) | `600` | ✅ | Idem pour les téléchargements de scans et de rapports, que Qualys peut mettre plus de 30 s à préparer. Une valeur trop basse provoque des erreurs `409 Conflict`. |
| `max_retries` | nombre | `3` | ✅ | Nombre de nouvelles tentatives après une erreur réseau ou HTTP. Les tentatives sont espacées de 1 s, 2 s, 4 s… |
| `proxy.enabled` | `true`/`false` | `true` | ✅ | `true` = passer par le proxy indiqué dans `url`. **Mettez `false` si vous n'avez pas de proxy.** |
| `proxy.url` | texte | `http://127.0.0.1:3128` | ✅ | Adresse du proxy, sous la forme `http://hote:port`. Si le proxy demande une authentification : `http://utilisateur:motdepasse@hote:port`. |
| `rate_limiting.*` | – | – | ⏸️ | Non utilisé. Les seuils d'alerte du quota API sont fixés dans le code : alerte sous 10 requêtes restantes, confirmation demandée sous 5. Voir [UTILISATION.md §10](UTILISATION.md#10-quota-dappels-api). |

### Section `reports`

| Clé | Type | Défaut | Utilisé ? | Description |
|---|---|---|---|---|
| `download_path` | texte | `Downloads` | ✅ | Dossier où sont enregistrés les fichiers **quand `--output-folder` n'est pas utilisé**. Un chemin relatif est calculé depuis le dossier du projet. Un chemin absolu (`C:\\Rapports` ; attention, en JSON le `\` s'écrit `\\`) ou `~/Rapports` sont aussi acceptés. |
| `max_running_reports` | nombre | `8` | ⏸️ | Utilisé uniquement par une fonction interne d'attente de « places libres » (`wait_for_report_slots`), qui n'est pas appelée actuellement. |
| `max_concurrent` | nombre | `8` | ⏸️ | Non utilisé. La concurrence réelle se règle avec `creation_controls.batch_size`. |
| `formats` | liste | `["pdf","csv"]` | ⏸️ | Non utilisé. Le format est choisi par `--csv` / `--pdf` ou par `templates.json`. |
| `cleanup_after_days` | nombre | `30` | ⏸️ | Non utilisé. Aucun fichier n'est supprimé automatiquement. |

### `reports.creation_controls`

Ces réglages pilotent la génération des rapports en modes `--pdf` et `--scan-agent`.

| Clé | Type | Défaut | Utilisé ? | Description |
|---|---|---|---|---|
| `batch_size` | nombre | `4` | ✅ | Mode `--pdf` uniquement : nombre de rapports lancés **en même temps** (un « lot »). Qualys limite le nombre de rapports simultanés par compte (8 en général). Baissez cette valeur si des rapports partent en erreur. |
| `pause_between_reports` | nombre (s) | `2` | ✅ | Mode `--pdf` : pause entre deux demandes de création de rapport. |
| `slot_check_interval` | nombre (s) | `30` | ✅ | Intervalle entre deux vérifications de l'état des rapports. Plus grand = moins d'appels API, mais détection plus lente de la fin. |
| `max_wait_for_slots` | nombre (s) | `1800` | ✅ | Temps maximum d'attente qu'un lot de rapports soit terminé (`1800` = 30 min). Au-delà, l'outil abandonne ce lot et passe au suivant. Augmentez cette valeur (par ex. `3600`) pour les très gros rapports. |
| `check_slots_before_creation` | `true`/`false` | `true` | ⏸️ | Non utilisé actuellement. |

> ⏱️ Quelle que soit la configuration, l'outil attend aussi **30 secondes fixes** après la création d'un lot, avant la première vérification.

### Section `logging`

| Clé | Type | Défaut | Utilisé ? | Description |
|---|---|---|---|---|
| `level` | texte | `INFO` | ✅ | Niveau de détail du fichier de log : `DEBUG` (le plus bavard), `INFO`, `WARNING`, `ERROR`, `CRITICAL`. |
| `format` | texte | *(voir ci-dessus)* | ✅ | Format de chaque ligne de log, selon la [syntaxe du module `logging` de Python](https://docs.python.org/fr/3/library/logging.html#logrecord-attributes). |
| `file` | texte | `logs/qualys_automation.log` | ✅ | Chemin du fichier de log, relatif au dossier du projet. Le dossier est créé automatiquement. |
| `max_bytes` | nombre (octets) | `10485760` | ✅ | Taille maximale du fichier de log (10 Mo) avant rotation. |
| `backup_count` | nombre | `5` | ✅ | Nombre d'anciens fichiers de log conservés (`.log.1` à `.log.5`). |

> Les messages affichés à l'écran (avec emojis) sont indépendants du niveau de log : ils s'affichent toujours.

---

## templates.json

Ce fichier indique quels **modèles de rapport** (*report templates*) Qualys utiliser. Un modèle définit le contenu et la mise en page d'un rapport. Il est créé par un administrateur dans l'interface Qualys, puis l'outil y fait référence par son **identifiant numérique** (`template_id`).

```json
{
  "scan_based_reports": [
    { "name": "Standard PDF Report", "template_id": "92297436", "output_format": "pdf", "description": "Rapport standard PDF pour auditeurs" },
    { "name": "Analysis CSV Report", "template_id": "92297455", "output_format": "csv", "description": "Rapport CSV pour analyse et tickets" }
  ],
  "host_based_reports": [
    { "name": "#19-PCI-HostBased_Distribution_Report",   "template_id": "92297434", "output_format": "pdf", "description": "..." },
    { "name": "#19-PCI-HostBased_Distribution_Report",   "template_id": "92297443", "output_format": "csv", "description": "..." },
    { "name": "#20-PCI-HostBased_NoDistribution_Report", "template_id": "92297435", "output_format": "pdf", "description": "..." },
    { "name": "#20-PCI-HostBased_NoDistribution_Report", "template_id": "92297457", "output_format": "csv", "description": "..." }
  ]
}
```

| Liste | Utilisée par | Comment |
|---|---|---|
| `scan_based_reports` | `--scan-reseau … --pdf` | **Seul le premier élément** de la liste est utilisé, pour tous les scans du fichier CSV. Les suivants sont ignorés. Le rapport est toujours demandé au format PDF. |
| `host_based_reports` | `--scan-agent` | **Chaque élément** produit un rapport : 4 éléments = 4 rapports. |

Champs de chaque élément :

| Champ | Obligatoire | Description |
|---|---|---|
| `name` | Oui | Nom lisible. En mode `--scan-agent`, il sert aussi de **titre du rapport** dans Qualys et de **nom du fichier** téléchargé. |
| `template_id` | Oui | Identifiant du modèle dans Qualys, **entre guillemets**. |
| `output_format` | Oui | Format demandé à Qualys : `pdf`, `csv`, `html`, `xml`… Il doit être compatible avec le modèle choisi. |
| `description` | Non | Simple commentaire, ignoré par l'outil. |

> ⚠️ Les `template_id` sont **propres à chaque abonnement Qualys**. Ceux fournis correspondent à l'abonnement Orasys. Sur un autre abonnement, remplacez-les par les vôtres.

### Trouver le `template_id` d'un modèle Qualys

**Depuis l'interface web :**

1. Connectez-vous à Qualys, module **VM/VMDR**.
2. Ouvrez **Reports → Templates**.
3. Repérez le modèle voulu. Son identifiant apparaît dans **Info** (menu *Quick Actions* du modèle) ou dans l'adresse de la page quand vous l'éditez.

**Depuis l'API** (liste tous les modèles avec leur `ID`) :

```powershell
curl.exe -u "UTILISATEUR:MOTDEPASSE" -H "X-Requested-With: curl" "https://qualysapi.qualys.eu/msp/report_template_list.php"
```

(Ajoutez `-x http://127.0.0.1:3128` si vous passez par un proxy. Adaptez l'adresse à votre plateforme.)

---

## Exemples de configurations

### Poste sans proxy, plateforme EU 2

```json
"api": {
  "base_url": "qualysapi.qg2.apps.qualys.eu",
  "timeout": 30,
  "max_retries": 3,
  "proxy": { "enabled": false, "url": "" },
  ...
}
```

### Rapports PDF très volumineux, quota API serré

```json
"creation_controls": {
  "check_slots_before_creation": true,
  "max_wait_for_slots": 3600,
  "slot_check_interval": 90,
  "pause_between_reports": 5,
  "batch_size": 2
}
```

### Fichiers enregistrés sur un partage réseau

```json
"download_path": "\\\\serveur\\partage\\Qualys",
```

(En JSON, chaque `\` s'écrit `\\`. Ceci correspond à `\\serveur\partage\Qualys`.)

### Ajouter un rapport agent

Ajoutez un élément à `host_based_reports`, sans oublier la virgule après l'élément précédent :

```json
    {
      "name": "#21-Rapport-Mensuel-Agents",
      "template_id": "92299999",
      "output_format": "pdf",
      "description": "Nouveau rapport mensuel"
    }
```
