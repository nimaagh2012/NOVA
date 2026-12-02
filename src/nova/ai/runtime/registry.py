"""Registry for AI model configurations."""

from nova.ai.runtime.models import ModelConfig


class ModelAlreadyRegisteredError(Exception):
    """Raised when a model ID is already registered."""


class ModelNotRegisteredError(Exception):
    """Raised when a requested model ID does not exist."""


class ModelRegistry:
    """Stores and retrieves AI model configurations."""

    def __init__(self) -> None:
        self._models: dict[str, ModelConfig] = {}

    def register(self, config: ModelConfig) -> None:
        """Register a model configuration."""
        if config.model_id in self._models:
            raise ModelAlreadyRegisteredError(
                f"Model '{config.model_id}' is already registered."
            )

        self._models[config.model_id] = config

    def get(self, model_id: str) -> ModelConfig:
        """Retrieve a registered model configuration."""
        try:
            return self._models[model_id]
        except KeyError:
            raise ModelNotRegisteredError(
                f"Model '{model_id}' is not registered."
            ) from None

    def unregister(self, model_id: str) -> ModelConfig:
        """Remove and return a registered model configuration."""
        try:
            return self._models.pop(model_id)
        except KeyError:
            raise ModelNotRegisteredError(
                f"Model '{model_id}' is not registered."
            ) from None

    def list_models(self) -> tuple[ModelConfig, ...]:
        """Return all registered model configurations."""
        return tuple(self._models.values())

    def __len__(self) -> int:
        """Return the number of registered models."""
        return len(self._models)
