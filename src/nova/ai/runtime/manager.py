"""Lifecycle manager for AI models."""

import asyncio
from typing import Any

from nova.ai.runtime.base import BaseModelProvider
from nova.ai.runtime.models import ModelConfig, ModelStatus, ProviderType
from nova.ai.runtime.registry import ModelRegistry


class ModelRuntimeError(Exception):
    """Raised when a model runtime operation fails."""


class ModelRuntimeManager:
    """Manages AI model providers and model lifecycles."""

    def __init__(self, registry: ModelRegistry | None = None) -> None:
        self.registry = registry or ModelRegistry()
        self._providers: dict[ProviderType, BaseModelProvider] = {}
        self._statuses: dict[str, ModelStatus] = {}
        self._locks: dict[str, asyncio.Lock] = {}

    def register_provider(
        self,
        provider_type: ProviderType,
        provider: BaseModelProvider,
    ) -> None:
        """Register an execution provider."""
        if provider_type in self._providers:
            raise ModelRuntimeError(
                f"Provider '{provider_type}' is already registered."
            )

        self._providers[provider_type] = provider

    def register_model(self, config: ModelConfig) -> None:
        """Register a model configuration."""
        self.registry.register(config)
        self._statuses[config.model_id] = ModelStatus.REGISTERED
        self._locks[config.model_id] = asyncio.Lock()

    def get_status(self, model_id: str) -> ModelStatus:
        """Return the current lifecycle status of a model."""
        self.registry.get(model_id)
        return self._statuses[model_id]

    async def load_model(self, model_id: str) -> None:
        """Load a registered model through its provider."""
        config = self.registry.get(model_id)
        lock = self._locks[model_id]

        async with lock:
            status = self._statuses[model_id]

            if status == ModelStatus.READY:
                return

            if not config.enabled:
                raise ModelRuntimeError(
                    f"Model '{model_id}' is disabled."
                )

            provider = self._get_provider(config.provider)
            self._statuses[model_id] = ModelStatus.LOADING

            try:
                await provider.load(config)
            except asyncio.CancelledError:
                self._statuses[model_id] = ModelStatus.FAILED
                raise
            except Exception as exc:
                self._statuses[model_id] = ModelStatus.FAILED
                raise ModelRuntimeError(
                    f"Failed to load model '{model_id}'."
                ) from exc
            else:
                self._statuses[model_id] = ModelStatus.READY

    async def predict(self, model_id: str, inputs: Any) -> Any:
        """Run inference using a loaded model."""
        config = self.registry.get(model_id)
        lock = self._locks[model_id]

        async with lock:
            if self._statuses[model_id] != ModelStatus.READY:
                raise ModelRuntimeError(
                    f"Model '{model_id}' is not ready."
                )

            provider = self._get_provider(config.provider)
            self._statuses[model_id] = ModelStatus.RUNNING

            try:
                return await provider.predict(model_id, inputs)
            except asyncio.CancelledError:
                raise
            except Exception as exc:
                raise ModelRuntimeError(
                    f"Inference failed for model '{model_id}'."
                ) from exc
            finally:
                self._statuses[model_id] = ModelStatus.READY

    async def unload_model(self, model_id: str) -> None:
        """Unload a model and release its resources."""
        config = self.registry.get(model_id)
        lock = self._locks[model_id]

        async with lock:
            status = self._statuses[model_id]

            if status == ModelStatus.UNLOADED:
                return

            if status == ModelStatus.REGISTERED:
                self._statuses[model_id] = ModelStatus.UNLOADED
                return

            provider = self._get_provider(config.provider)
            self._statuses[model_id] = ModelStatus.UNLOADING

            try:
                await provider.unload(model_id)
            except asyncio.CancelledError:
                self._statuses[model_id] = ModelStatus.FAILED
                raise
            except Exception as exc:
                self._statuses[model_id] = ModelStatus.FAILED
                raise ModelRuntimeError(
                    f"Failed to unload model '{model_id}'."
                ) from exc
            else:
                self._statuses[model_id] = ModelStatus.UNLOADED

    def unregister_model(self, model_id: str) -> ModelConfig:
        """Unregister a model that is not currently active."""
        status = self.get_status(model_id)

        if status not in {
            ModelStatus.REGISTERED,
            ModelStatus.UNLOADED,
        }:
            raise ModelRuntimeError(
                f"Cannot unregister model '{model_id}' "
                f"while its status is '{status}'."
            )

        config = self.registry.unregister(model_id)
        self._statuses.pop(model_id)
        self._locks.pop(model_id)
        return config

    def _get_provider(
        self,
        provider_type: ProviderType,
    ) -> BaseModelProvider:
        """Retrieve a registered provider."""
        try:
            return self._providers[provider_type]
        except KeyError:
            raise ModelRuntimeError(
                f"Provider '{provider_type}' is not registered."
            ) from None
