"""
Configuration manager for Qualys Automation
Handles loading of settings, templates, and environment variables
"""
import os
import json
from pathlib import Path
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from dotenv import load_dotenv

from .exceptions import ConfigurationError


# Racine du projet (dossier contenant main.py). Tous les chemins relatifs
# (config/, .env, logs/, Downloads/) sont résolus à partir d'ici, ce qui
# permet de lancer le script depuis n'importe quel dossier.
PROJECT_ROOT = Path(__file__).resolve().parents[2]


def resolve_path(path: str) -> Path:
    """Retourne un chemin absolu : les chemins relatifs partent de la racine du projet."""
    p = Path(path).expanduser()
    return p if p.is_absolute() else PROJECT_ROOT / p


@dataclass
class APIConfig:
    """Configuration for Qualys API"""
    base_url: str
    username: str
    password: str
    proxy_url: Optional[str] = None
    timeout: int = 30
    download_timeout: int = 600
    max_retries: int = 3


@dataclass
class ReportsConfig:
    """Configuration for reports handling"""
    max_concurrent: int = 8
    max_running_reports: int = 8
    download_path: str = "Downloads"
    formats: List[str] = None
    cleanup_after_days: int = 30
    creation_controls: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.formats is None:
            self.formats = ["pdf", "csv"]
        if self.creation_controls is None:
            self.creation_controls = {
                "check_slots_before_creation": True,
                "max_wait_for_slots": 1800,
                "slot_check_interval": 30,
                "pause_between_reports": 2,
                "batch_size": 4
            }


@dataclass
class LoggingConfig:
    """Configuration for logging"""
    level: str = "INFO"
    format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    file: str = "logs/qualys_automation.log"
    max_bytes: int = 10485760
    backup_count: int = 5


class ConfigManager:
    """Central configuration manager"""
    
    def __init__(self, config_dir: str = "config"):
        self.config_dir = resolve_path(config_dir)

        # Load environment variables from <projet>/.env
        load_dotenv(PROJECT_ROOT / ".env")

        # Load configuration files
        self._settings = self._load_json("settings.json")
        self._templates = self._load_json("templates.json")

    def _load_json(self, filename: str) -> Dict[str, Any]:
        """Load a JSON configuration file from the config directory"""
        path = self.config_dir / filename

        if not path.exists():
            raise ConfigurationError(f"Fichier de configuration introuvable : {path}")

        try:
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as e:
            raise ConfigurationError(f"JSON invalide dans {path} : {e}")

    def _validate_credentials(self):
        """Validate that required credentials are present"""
        username = os.getenv("QUALYS_USERNAME")
        password = os.getenv("QUALYS_PASSWORD")

        if not username or not password:
            raise ConfigurationError(
                "Identifiants Qualys manquants. Renseignez QUALYS_USERNAME et QUALYS_PASSWORD "
                f"dans le fichier {PROJECT_ROOT / '.env'} (copie de .env.example)"
            )

    @property
    def api(self) -> APIConfig:
        """Get API configuration (validates credentials first)"""
        self._validate_credentials()
        api_config = self._settings["api"]

        return APIConfig(
            base_url=api_config["base_url"],
            username=os.getenv("QUALYS_USERNAME"),
            password=os.getenv("QUALYS_PASSWORD"),
            proxy_url=api_config["proxy"]["url"] if api_config["proxy"]["enabled"] else None,
            timeout=api_config.get("timeout", 30),
            download_timeout=api_config.get("download_timeout", 600),
            max_retries=api_config.get("max_retries", 3)
        )
    
    @property
    def reports(self) -> ReportsConfig:
        """Get reports configuration"""
        reports_config = dict(self._settings["reports"])
        reports_config["download_path"] = str(
            resolve_path(reports_config.get("download_path", "Downloads"))
        )
        return ReportsConfig(**reports_config)

    @property
    def logging(self) -> LoggingConfig:
        """Get logging configuration"""
        logging_config = dict(self._settings["logging"])
        logging_config["file"] = str(
            resolve_path(logging_config.get("file", "logs/qualys_automation.log"))
        )
        return LoggingConfig(**logging_config)
    
    def get_scan_templates(self) -> List[Dict[str, Any]]:
        """Get scan-based report templates"""
        return self._templates["scan_based_reports"]
    
    def get_host_templates(self) -> List[Dict[str, Any]]:
        """Get host-based report templates"""
        return self._templates["host_based_reports"]
    
    def get_template_by_id(self, template_id: str) -> Optional[Dict[str, Any]]:
        """Get a specific template by ID"""
        all_templates = self.get_scan_templates() + self.get_host_templates()
        
        for template in all_templates:
            if template["template_id"] == template_id:
                return template
        
        return None
    
# Global configuration instance
config = ConfigManager()