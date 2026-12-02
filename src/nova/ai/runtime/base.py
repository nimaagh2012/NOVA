"""Abstract interface for AI model providers."""

from abc import ABC, abstractmethod
from typing import Any

from nova.ai.runtime.models import ModelConfig


class BaseModelProvider(ABC):
    """Common contract for all AI execution providers."""

    @abstractmethod
    async def load(self, config: ModelConfig) -> None:
        """Load a model into the runtime."""
        raise NotImplementedError

    @abstractmethod
    async def predict(
        self,
        model_id: str,
        inputs: Any,
    ) -> Any:
        """Run inference using a loaded model."""
        raise NotImplementedError

    @abstractmethod
    async def unload(self, model_id: str) -> None:
        """Release model resources."""
        raise NotImplementedError

    @abstractmethod
    async def is_loaded(self, model_id: str) -> bool:
        """Check whether a model is currently loaded."""
        raise NotImplementedError
