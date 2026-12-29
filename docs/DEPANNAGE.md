# Dépannage, FAQ et glossaire

> 🔎 **Méthode générale** :
> 1. Lisez le message `❌` affiché ; la ligne `💡` en dessous donne une piste.
> 2. Cherchez ce message dans cette page (`Ctrl + F`).
> 3. Si besoin, consultez le log détaillé : `logs/qualys_automation.log`. Pour encore plus de détails, passez `"level": "DEBUG"` dans `config/settings.json` et relancez.

---

## Sommaire

- [Problèmes d'installation](#problèmes-dinstallation)
- [Erreurs de configuration](#erreurs-de-configuration)
- [Erreurs de connexion à l'API](#erreurs-de-connexion-à-lapi)
- [Erreurs pendant le traitement](#erreurs-pendant-le-traitement)
- [Problèmes de fichiers CSV](#problèmes-de-fichiers-csv)
- [FAQ](#faq)
- [Glossaire](#glossaire)

---

## Problèmes d'installation

### `python : Le terme « python » n'est pas reconnu…` / le Microsoft Store s'ouvre

Python n'est pas installé, ou n'est pas dans le `PATH`. Réinstallez-le en **cochant « Add python.exe to PATH »**, puis fermez et rouvrez le terminal. Voir [INSTALLATION.md, étape 1](INSTALLATION.md#1-installer-python). Sous Windows, la commande `py` fonctionne parfois à la place de `python`.

### `…Activate.ps1 ne peut pas être chargé car l'exécution de scripts est désactivée sur ce système`

```powershell
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

Voir [INSTALLATION.md, étape 4](INSTALLATION.md#4-créer-un-environnement-virtuel).

### `ModuleNotFoundError: No module named 'dotenv'` (ou `'requests'`)

Les dépendances ne sont pas installées **dans l'environnement utilisé**. C'est presque toujours parce que l'environnement virtuel **n'est pas activé** (pas de `(venv)` au début de la ligne).

```powershell
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### `pip install` échoue avec `ProxyError`, `SSLError` ou `Could not fetch URL`

Votre réseau impose un proxy : `pip install --proxy http://hote:port -r requirements.txt`.

### `git pull` refuse de mettre à jour

Message du type `Your local changes to the following files would be overwritten by merge: config/settings.json`. Vous avez modifié un fichier suivi par git. Mettez vos modifications de côté, faites la mise à jour, puis réappliquez-les :

```powershell
git stash          # met vos modifications de côté
git pull           # met à jour
git stash pop      # réapplique vos modifications (résolvez les conflits éventuels)
```

---

## Erreurs de configuration

### `❌ Erreur de configuration: Identifiants Qualys manquants…`

Le fichier `.env` est absent, mal nommé, ou ne contient pas `QUALYS_USERNAME` / `QUALYS_PASSWORD`. Vérifiez que :

- le fichier s'appelle exactement `.env` (et non `.env.txt`) et qu'il se trouve **à côté de `main.py`** ;
- les lignes sont de la forme `QUALYS_USERNAME=valeur`, sans espace ni guillemets.

Voir [INSTALLATION.md, étape 6](INSTALLATION.md#6-renseigner-vos-identifiants-qualys-env).

### `❌ Erreur de configuration: Fichier de configuration introuvable : …\config\settings.json`

Le fichier a été supprimé ou déplacé. Récupérez la version d'origine : `git checkout -- config/settings.json`.

### `❌ Erreur de configuration: JSON invalide dans …settings.json : Expecting ',' delimiter: line 12 column 5`

Erreur de syntaxe dans le fichier JSON. Le message indique la **ligne** et la **colonne** concernées. Les causes les plus fréquentes sont :

- une virgule manquante entre deux éléments ;
- une virgule **en trop** après le dernier élément ;
- des guillemets simples `'` au lieu de doubles `"` ;
- `True` avec une majuscule au lieu de `true` ;
- un `\` non doublé dans un chemin Windows (il faut écrire `\\`).

### `TypeError: ReportsConfig.__init__() got an unexpected keyword argument '…'`

Une clé inconnue a été ajoutée dans les sections `reports` ou `logging` de `settings.json`. Supprimez-la, ou voir [ARCHITECTURE.md §8](ARCHITECTURE.md#8-modifier-le-code--recettes).

---

## Erreurs de connexion à l'API

Ces erreurs apparaissent juste après `🔗 Vérification de la connexion API...`, sous la forme `❌ Erreur API Qualys: …`.

### `Invalid credentials or session expired`

Qualys refuse les identifiants (HTTP 401). Plusieurs causes possibles :

- l'identifiant ou le mot de passe est erroné dans `.env` ;
- **le compte n'a pas l'accès API** : demandez à votre administrateur Qualys d'activer *API Access* sur votre compte ;
- le mot de passe a expiré : connectez-vous une fois à l'interface web pour le changer ;
- le compte est verrouillé après trop d'échecs ;
- `base_url` pointe vers la **mauvaise plateforme** : un compte EU n'existe pas sur la plateforme US, par exemple.

### `… ProxyError('Unable to connect to proxy' …)`

L'outil essaie de passer par un proxy qui ne répond pas. Ouvrez `config/settings.json` :

- **pas de proxy** sur votre réseau : mettez `"enabled": false` ;
- **un proxy est nécessaire** : corrigez `"url"` et vérifiez que le proxy (ou le tunnel local sur `127.0.0.1:3128`) est bien démarré.

### `… NameResolutionError` / `getaddrinfo failed` / `Failed to resolve 'qualysapi…'`

L'adresse du serveur ne peut pas être résolue. Vérifiez :

- `base_url` : pas de faute de frappe, pas de `https://` ;
- votre connexion Internet ;
- si vous êtes derrière un proxy d'entreprise, il doit être activé dans `settings.json`.

### `… CERTIFICATE_VERIFY_FAILED` / `SSLError`

Votre entreprise inspecte probablement le trafic HTTPS avec son propre certificat. Demandez à votre équipe IT le fichier du **certificat racine de l'entreprise** (`.pem` ou `.crt`), puis indiquez-le à Python :

```powershell
$env:REQUESTS_CA_BUNDLE = "C:\chemin\vers\certificat-entreprise.pem"
python main.py --get30
```

### `… Read timed out` / `ConnectTimeout`

Le serveur met trop de temps à répondre. Augmentez `api.timeout` dans `settings.json` (par ex. `120`), ou `api.download_timeout` si l'erreur survient pendant un téléchargement, et vérifiez la qualité de votre connexion.

### `… 409 Client Error: Conflict`

Qualys refuse la requête car **trop d'appels simultanés** sont en cours sur le compte : un autre script ou un collègue utilise peut-être le même compte. L'outil patiente et réessaie tout seul ; si l'erreur persiste, attendez quelques minutes puis relancez. Vérifiez aussi que `api.download_timeout` n'est pas trop bas (600 s par défaut) : un téléchargement coupé trop tôt continue côté Qualys et bloque la tentative suivante. Réduisez aussi `batch_size` si l'erreur survient pendant la création des rapports.

### `⚠️ ATTENTION: Seulement X requêtes API restantes!` / `Continuer quand même? (oui/non)`

Le quota d'appels API du compte est presque épuisé. Répondez `non`, attendez sa réinitialisation (en général une heure), puis relancez. Pour consommer moins d'appels, augmentez `slot_check_interval`. Voir [UTILISATION.md §10](UTILISATION.md#10-quota-dappels-api).

### `⚠️ Rate limit atteint, attente avant nouvelle tentative...`

Le quota est dépassé (HTTP 429). L'outil attend 60 s puis réessaie tout seul : patientez.

---

## Erreurs pendant le traitement

### `❌ Erreur: Spécifiez --csv ou --pdf avec --scan-reseau`

Le mode `--scan-reseau` exige de choisir un format : `python main.py --scan-reseau scans.csv --pdf`.

### `main.py: error: one of the arguments --scan-reseau/-sr --scan-agent/-sa --get30 is required`

Vous n'avez indiqué aucun mode, ou en avez indiqué plusieurs. Choisissez-en un seul.

### `❌ Échec de création du rapport pour …`

Qualys a refusé la création du rapport sans renvoyer d'identifiant. Causes possibles :

- `template_id` inexistant ou inaccessible à votre compte (voir [CONFIGURATION.md](CONFIGURATION.md#trouver-le-template_id-dun-modèle-qualys)) ;
- `output_format` non compatible avec le modèle ;
- référence de scan (`id` dans le CSV) incorrecte ;
- droits insuffisants pour créer des rapports.

Consultez le log en niveau `DEBUG`, et essayez de créer le même rapport depuis l'interface web Qualys pour voir le message d'erreur.

### `⚠️ Rapport 1234567 en erreur: Error` (ou `Cancelled`)

Qualys n'a pas pu générer ce rapport, ou il a été annulé, par exemple depuis l'interface web. Regardez le détail dans *Reports* de l'interface Qualys. Les autres rapports continuent d'être traités.

### `⚠️ Timeout atteint: X rapport(s) non terminé(s)`

Les rapports n'étaient pas prêts au bout de `max_wait_for_slots` secondes. Ils continuent à se générer chez Qualys et peuvent être téléchargés depuis l'interface web. Pour la prochaine fois :

- augmentez `max_wait_for_slots` (par ex. `3600`) ;
- réduisez `batch_size` pour que chaque lot aille plus vite ;
- lancez l'outil à un moment où Qualys est moins chargé.

### `❌ Erreur lors du téléchargement … [Errno 13] Permission denied`

Le fichier de destination est **ouvert dans une autre application** (Excel, lecteur PDF…), ou vous n'avez pas le droit d'écrire dans ce dossier. Fermez le fichier ou choisissez un autre dossier avec `-O`.

### `❌ Erreur lors du téléchargement … No such file or directory` / `Invalid argument` (mode `--csv`)

Le **titre** de la ligne CSV contient un caractère interdit dans un nom de fichier (`\ / : * ? " < > |`). Corrigez le titre dans le fichier CSV d'entrée.

### Le fichier téléchargé contient du XML d'erreur au lieu des données

Ouvrez-le avec un éditeur de texte : le message de Qualys y est écrit, par exemple « scan not found ». En général, la référence du scan est incorrecte, ou le scan a été supprimé ou archivé.

### Le programme semble bloqué

- Il attend peut-être une réponse à `Continuer quand même? (oui/non)` : remontez un peu dans le terminal.
- En mode `--pdf` ou `--scan-agent`, l'attente des rapports peut durer de longues minutes. C'est normal. Suivez la progression dans le log : `Get-Content logs\qualys_automation.log -Wait -Tail 20 -Encoding utf8`.
- Pour interrompre : `Ctrl + C`. Les rapports déjà lancés continueront côté Qualys.

---

## Problèmes de fichiers CSV

### `❌ Erreur: Le fichier 'scans.csv' n'existe pas`

Le chemin est faux. Il est relatif au **dossier depuis lequel vous lancez la commande**. Utilisez un chemin complet en cas de doute : `--scan-reseau "C:\Users\vous\Desktop\scans.csv"`.

### `❌ Erreur: Le fichier CSV doit contenir au moins un en-tête et une ligne de données`

Le fichier est vide ou ne contient que la ligne d'en-tête.

### `❌ Erreur: Aucune donnée valide trouvée dans le fichier CSV` / résultats incohérents

Dans 9 cas sur 10, le fichier a été enregistré par Excel avec des **points-virgules** au lieu de virgules. Ouvrez-le avec Notepad pour vérifier. Pour corriger, ré-enregistrez-le depuis Excel en **« CSV UTF-8 (délimité par des virgules) »**, ou remplacez les `;` par des `,` dans Notepad.

### `UnicodeDecodeError: 'utf-8' codec can't decode byte …`

Le fichier n'est pas encodé en UTF-8. Dans Notepad : *Fichier → Enregistrer sous → Encodage : UTF-8*.

---

## FAQ

**L'outil modifie-t-il quelque chose dans Qualys ?**
`--get30` et `--scan-reseau … --csv` sont en **lecture seule**. `--scan-reseau … --pdf` et `--scan-agent` **créent des rapports**, visibles dans *Reports* de l'interface Qualys. Ils ne suppriment jamais rien.

**Où sont mes fichiers ?**
Dans `Downloads/`, à l'intérieur du dossier du projet, sauf si vous avez utilisé `-O`. Le chemin complet de chaque fichier est affiché après `✅`.

**Je ne retrouve plus mes fichiers après la mise à jour en 0.6.0.**
Avant la v0.6.0, les fichiers allaient dans le dossier *Téléchargements* de votre profil (`C:\Users\vous\Downloads`). Ils y sont toujours. Pour retrouver ce comportement, mettez `"download_path": "~/Downloads"` dans `settings.json`.

**Puis-je télécharger plusieurs fois le même scan ?**
Oui. Le fichier existant est écrasé.

**Combien de temps cela prend-il ?**
Quelques secondes pour `--get30`, quelques secondes à quelques minutes par scan pour `--csv`, et souvent 5 à 30 minutes ou plus pour `--pdf` et `--scan-agent`, car Qualys doit générer les rapports.

**Puis-je fermer le terminal pendant l'exécution ?**
Non : l'outil s'arrêterait. Les rapports déjà lancés seraient quand même générés côté Qualys, et resteraient téléchargeables depuis l'interface web.

**Puis-je l'exécuter automatiquement chaque mois ?**
Oui, voir [UTILISATION.md §11](UTILISATION.md#11-automatiser-tâche-planifiée).

**Comment savoir quelle version j'utilise ?**
`python main.py --version`.

**Mes identifiants sont-ils en sécurité ?**
Ils ne sont stockés que dans `.env`, sur votre poste, et ne sont envoyés qu'au serveur Qualys configuré (en HTTPS). Le fichier `.env` est exclu de git. Ne le partagez pas.

---

## Glossaire

| Terme | Définition |
|---|---|
| **Qualys** | Plateforme en ligne de gestion des vulnérabilités (VMDR) et de conformité. |
| **API** | Interface permettant à un programme, ici cet outil, de dialoguer avec Qualys sans passer par l'interface web. |
| **Plateforme / `base_url`** | Le serveur Qualys sur lequel votre compte est hébergé (EU, US…). Chacune a sa propre adresse API. |
| **Scan** | Analyse de sécurité d'un ensemble de machines à un instant donné. Il a un titre, une date et une référence. |
| **Scan réseau (VM/PC)** | Scan lancé à distance par un *scanner* Qualys, qui interroge les machines via le réseau. VM = vulnérabilités, PC = conformité (*Policy Compliance*). |
| **Agent / scan agent** | Petit logiciel Qualys installé sur chaque machine, qui remonte lui-même ses vulnérabilités, sans scan réseau. |
| **Référence de scan (`scan_ref`)** | Identifiant unique d'un scan, de la forme `scan/1700000000.12345`. |
| **Rapport** | Document (PDF, CSV…) généré par Qualys à partir de données de scan, selon un *modèle*. |
| **Modèle (*template*) / `template_id`** | Définit le contenu et la présentation d'un rapport. Il est identifié par un numéro (`template_id`). |
| **Rapport *scan-based*** | Rapport portant sur un ou plusieurs scans précis (mode `--pdf`). |
| **Rapport *host-based*** | Rapport portant sur un ensemble de machines, quelle que soit la façon dont elles ont été scannées (mode `--scan-agent`). |
| **Lot (*batch*)** | Groupe de rapports lancés ensemble avant d'attendre leur fin (`batch_size`). |
| **Quota API (*rate limit*)** | Nombre maximum d'appels API autorisés par période pour un compte. |
| **Proxy** | Serveur intermédiaire par lequel passe le trafic Internet dans certaines entreprises. |
| **Environnement virtuel (*venv*)** | Dossier contenant un Python isolé et les bibliothèques du projet. |
| **`.env`** | Fichier texte contenant les identifiants, lu au démarrage et jamais versionné. |
| **Log** | Journal détaillé de ce que fait le programme (`logs/qualys_automation.log`). |
| **CSV** | Fichier texte tabulaire (valeurs séparées par des virgules), lisible par Excel. |
