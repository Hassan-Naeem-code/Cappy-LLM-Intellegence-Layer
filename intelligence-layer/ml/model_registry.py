"""
Model registry for managing ML models
"""

import json
import os
from typing import Dict, Any, Optional, List
from datetime import datetime
from pathlib import Path


class ModelRegistry:
    """
    Registry for tracking and managing ML models.
    """

    def __init__(self, registry_path: str = "models/registry.json"):
        """
        Initialize model registry.

        Args:
            registry_path: Path to registry file
        """
        self.registry_path = Path(registry_path)
        self.registry_path.parent.mkdir(parents=True, exist_ok=True)

        # Load existing registry or create new
        self.registry = self._load_registry()

        print(f"✅ Model Registry initialized ({len(self.registry)} models)")

    def _load_registry(self) -> Dict[str, Any]:
        """Load registry from file"""
        if self.registry_path.exists():
            with open(self.registry_path, 'r') as f:
                return json.load(f)
        return {}

    def _save_registry(self):
        """Save registry to file"""
        with open(self.registry_path, 'w') as f:
            json.dump(self.registry, f, indent=2)

    def register_model(
        self,
        model_name: str,
        model_type: str,
        version: str,
        model_path: str,
        metadata: Dict[str, Any] = None
    ) -> str:
        """
        Register a new model.

        Args:
            model_name: Name of the model
            model_type: Type of model (embedding, classification, etc.)
            version: Model version
            model_path: Path to model files
            metadata: Additional metadata

        Returns:
            Model ID
        """
        model_id = f"{model_name}_{version}"

        self.registry[model_id] = {
            'name': model_name,
            'type': model_type,
            'version': version,
            'path': model_path,
            'metadata': metadata or {},
            'registered_at': datetime.utcnow().isoformat(),
            'status': 'active'
        }

        self._save_registry()

        print(f"✅ Registered model: {model_id}")
        return model_id

    def get_model_info(self, model_id: str) -> Optional[Dict[str, Any]]:
        """Get information about a model"""
        return self.registry.get(model_id)

    def list_models(
        self,
        model_type: Optional[str] = None,
        status: str = 'active'
    ) -> List[Dict[str, Any]]:
        """
        List registered models.

        Args:
            model_type: Filter by model type
            status: Filter by status

        Returns:
            List of model information
        """
        models = []

        for model_id, info in self.registry.items():
            if status and info.get('status') != status:
                continue
            if model_type and info.get('type') != model_type:
                continue

            models.append({
                'model_id': model_id,
                **info
            })

        return models

    def update_model_status(self, model_id: str, status: str):
        """Update model status"""
        if model_id in self.registry:
            self.registry[model_id]['status'] = status
            self._save_registry()

    def get_latest_version(self, model_name: str) -> Optional[str]:
        """Get the latest version of a model"""
        versions = [
            (model_id, info['version'])
            for model_id, info in self.registry.items()
            if info['name'] == model_name and info['status'] == 'active'
        ]

        if not versions:
            return None

        # Sort by version and return latest
        versions.sort(key=lambda x: x[1], reverse=True)
        return versions[0][0]
