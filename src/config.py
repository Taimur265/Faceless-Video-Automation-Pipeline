"""
Configuration management for the video automation pipeline.
"""

import os
import re
from pathlib import Path
from typing import Any, Dict, Optional

import yaml
from dotenv import load_dotenv


class Config:
    """Configuration manager that loads from YAML and environment variables."""

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize configuration.

        Args:
            config_path: Path to YAML config file. Defaults to config.yaml in project root.
        """
        # Load environment variables
        load_dotenv()

        # Determine config path
        if config_path is None:
            config_path = Path(__file__).parent.parent / "config.yaml"
        else:
            config_path = Path(config_path)

        # Load YAML configuration
        self._config = self._load_yaml(config_path)

        # Resolve environment variables
        self._resolve_env_vars(self._config)

    def _load_yaml(self, path: Path) -> Dict[str, Any]:
        """Load YAML configuration file."""
        if not path.exists():
            raise FileNotFoundError(f"Configuration file not found: {path}")

        with open(path, "r") as f:
            return yaml.safe_load(f) or {}

    def _resolve_env_vars(self, config: Dict[str, Any]) -> None:
        """Recursively resolve environment variables in config values."""
        for key, value in config.items():
            if isinstance(value, dict):
                self._resolve_env_vars(value)
            elif isinstance(value, str):
                # Match ${VAR_NAME} pattern
                matches = re.findall(r'\$\{([^}]+)\}', value)
                for match in matches:
                    env_value = os.getenv(match, "")
                    value = value.replace(f"${{{match}}}", env_value)
                config[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a configuration value using dot notation.

        Args:
            key: Configuration key (e.g., 'tts.default_provider')
            default: Default value if key not found

        Returns:
            Configuration value or default
        """
        keys = key.split(".")
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def set(self, key: str, value: Any) -> None:
        """
        Set a configuration value using dot notation.

        Args:
            key: Configuration key (e.g., 'tts.default_provider')
            value: Value to set
        """
        keys = key.split(".")
        config = self._config

        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]

        config[keys[-1]] = value

    @property
    def api_keys(self) -> Dict[str, str]:
        """Get all API keys."""
        return self._config.get("api_keys", {})

    @property
    def tts_config(self) -> Dict[str, Any]:
        """Get TTS configuration."""
        return self._config.get("tts", {})

    @property
    def media_config(self) -> Dict[str, Any]:
        """Get media configuration."""
        return self._config.get("media", {})

    @property
    def video_config(self) -> Dict[str, Any]:
        """Get video configuration."""
        return self._config.get("video", {})

    @property
    def caption_config(self) -> Dict[str, Any]:
        """Get caption configuration."""
        return self._config.get("captions", {})

    @property
    def audio_config(self) -> Dict[str, Any]:
        """Get audio configuration."""
        return self._config.get("audio", {})

    @property
    def export_config(self) -> Dict[str, Any]:
        """Get export configuration."""
        return self._config.get("export", {})

    @property
    def pipeline_config(self) -> Dict[str, Any]:
        """Get pipeline configuration."""
        return self._config.get("pipeline", {})

    def get_export_preset(self, preset_name: str) -> Dict[str, Any]:
        """
        Get a specific export preset configuration.

        Args:
            preset_name: Name of the preset (e.g., 'youtube', 'tiktok')

        Returns:
            Preset configuration dictionary
        """
        presets = self._config.get("export", {}).get("presets", {})
        return presets.get(preset_name, {})

    def __repr__(self) -> str:
        return f"Config({list(self._config.keys())})"
