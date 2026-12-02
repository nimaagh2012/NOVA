"""Tests for the AI model runtime manager."""

import asyncio
from typing import Any

import pytest

from nova.ai.runtime.base import BaseModelProvider
from nova.ai.runtime.manager import (
    ModelRuntimeError,
    ModelRuntimeManager,
)
from nova.ai.runtime.models import (
    ModelConfig,
    ModelStatus,
    ProviderType,
)


class MockProvider(BaseModelProvider):
    """Mock provider for runtime tests."""

    def __init__(self) -> None:
        self.loaded_models: set[str] = set()
        self.load_calls = 0
        self.unload_calls = 0
        self.predict_calls = 0
        self.should_fail_load = False
        self.should_fail_predict = False
        self.should_fail_unload = False

    async def load(self, config: ModelConfig) -> None:
        self.load_calls += 1
        if self.should_fail_load:
            raise RuntimeError("Load failed.")
        self.loaded_models.add(config.model_id)

    async def predict(self, model_id: str, inputs: Any) -> Any:
        self.predict_calls += 1
        if self.should_fail_predict:
            raise RuntimeError("Prediction failed.")
        return {"model_id": model_id, "inputs": inputs}

    async def unload(self, model_id: str) -> None:
        self.unload_calls += 1
        if self.should_fail_unload:
            raise RuntimeError("Unload failed.")
        self.loaded_models.discard(model_id)

    async def is_loaded(self, model_id: str) -> bool:
        return model_id in self.loaded_models


@pytest.fixture
def setup_runtime() -> tuple[ModelRuntimeManager, MockProvider, ModelConfig]:
    manager = ModelRuntimeManager()
    provider = MockProvider()
    config = ModelConfig(
        model_id="test-model",
        name="Test Model",
        provider=ProviderType.TENSORFLOW,
    )
    manager.register_provider(ProviderType.TENSORFLOW, provider)
    manager.register_model(config)
    return manager, provider, config


def test_register_model(
    setup_runtime: tuple[ModelRuntimeManager, MockProvider, ModelConfig],
) -> None:
    manager, _, config = setup_runtime

    assert manager.get_status(config.model_id) == ModelStatus.REGISTERED


def test_load_model(
    setup_runtime: tuple[ModelRuntimeManager, MockProvider, ModelConfig],
) -> None:
    manager, provider, config = setup_runtime

    asyncio.run(manager.load_model(config.model_id))

    assert manager.get_status(config.model_id) == ModelStatus.READY
    assert provider.load_calls == 1
    assert asyncio.run(provider.is_loaded(config.model_id))


def test_load_model_is_idempotent(
    setup_runtime: tuple[ModelRuntimeManager, MockProvider, ModelConfig],
) -> None:
    manager, provider, config = setup_runtime

    async def load_twice() -> None:
        await manager.load_model(config.model_id)
        await manager.load_model(config.model_id)

    asyncio.run(load_twice())

    assert provider.load_calls == 1
    assert manager.get_status(config.model_id) == ModelStatus.READY


def test_predict(
    setup_runtime: tuple[ModelRuntimeManager, MockProvider, ModelConfig],
) -> None:
    manager, provider, config = setup_runtime

    async def run_prediction() -> Any:
        await manager.load_model(config.model_id)
        return await manager.predict(
            config.model_id,
            {"text": "Hello NOVA"},
        )

    result = asyncio.run(run_prediction())

    assert result == {
        "model_id": "test-model",
        "inputs": {"text": "Hello NOVA"},
    }
    assert provider.predict_calls == 1
    assert manager.get_status(config.model_id) == ModelStatus.READY


def test_predict_unloaded_model_raises_error(
    setup_runtime: tuple[ModelRuntimeManager, MockProvider, ModelConfig],
) -> None:
    manager, _, config = setup_runtime

    with pytest.raises(ModelRuntimeError):
        asyncio.run(manager.predict(config.model_id, {"input": "test"}))


def test_unload_model(
    setup_runtime: tuple[ModelRuntimeManager, MockProvider, ModelConfig],
) -> None:
    manager, provider, config = setup_runtime

    async def load_and_unload() -> None:
        await manager.load_model(config.model_id)
        await manager.unload_model(config.model_id)

    asyncio.run(load_and_unload())

    assert manager.get_status(config.model_id) == ModelStatus.UNLOADED
    assert provider.unload_calls == 1
    assert not asyncio.run(provider.is_loaded(config.model_id))


def test_load_disabled_model_raises_error() -> None:
    manager = ModelRuntimeManager()
    config = ModelConfig(
        model_id="disabled-model",
        name="Disabled Model",
        provider=ProviderType.TENSORFLOW,
        enabled=False,
    )
    manager.register_model(config)

    with pytest.raises(ModelRuntimeError):
        asyncio.run(manager.load_model(config.model_id))


def test_missing_provider_raises_error() -> None:
    manager = ModelRuntimeManager()
    config = ModelConfig(
        model_id="missing-provider-model",
        name="Missing Provider Model",
        provider=ProviderType.ONNX,
    )
    manager.register_model(config)

    with pytest.raises(ModelRuntimeError):
        asyncio.run(manager.load_model(config.model_id))


def test_load_failure_sets_failed_status(
    setup_runtime: tuple[ModelRuntimeManager, MockProvider, ModelConfig],
) -> None:
    manager, provider, config = setup_runtime
    provider.should_fail_load = True

    with pytest.raises(ModelRuntimeError):
        asyncio.run(manager.load_model(config.model_id))

    assert manager.get_status(config.model_id) == ModelStatus.FAILED


def test_prediction_failure_restores_ready_status(
    setup_runtime: tuple[ModelRuntimeManager, MockProvider, ModelConfig],
) -> None:
    manager, provider, config = setup_runtime
    provider.should_fail_predict = True

    async def run_prediction() -> None:
        await manager.load_model(config.model_id)
        await manager.predict(config.model_id, {"input": "test"})

    with pytest.raises(ModelRuntimeError):
        asyncio.run(run_prediction())

    assert manager.get_status(config.model_id) == ModelStatus.READY


def test_unregister_loaded_model_is_rejected(
    setup_runtime: tuple[ModelRuntimeManager, MockProvider, ModelConfig],
) -> None:
    manager, _, config = setup_runtime
    asyncio.run(manager.load_model(config.model_id))

    with pytest.raises(ModelRuntimeError):
        manager.unregister_model(config.model_id)


def test_unregister_unloaded_model(
    setup_runtime: tuple[ModelRuntimeManager, MockProvider, ModelConfig],
) -> None:
    manager, _, config = setup_runtime

    removed = manager.unregister_model(config.model_id)

    assert removed == config
    assert len(manager.registry) == 0

@pytest.mark.asyncio
async def test_load_cancellation_sets_failed_status():
    manager = ModelRuntimeManager()
    provider = MockProvider()
    manager.register_provider(ProviderType.TENSORFLOW, provider)

    config = ModelConfig(
        model_id="test-model",
        name="Test Model",
        provider=ProviderType.TENSORFLOW,
    )
    manager.register_model(config)

    async def cancel_load(config):
        raise asyncio.CancelledError

    provider.load = cancel_load

    with pytest.raises(asyncio.CancelledError):
        await manager.load_model("test-model")

    assert manager.get_status("test-model") == ModelStatus.FAILED


@pytest.mark.asyncio
async def test_predict_cancellation_restores_ready_status():
    manager = ModelRuntimeManager()
    provider = MockProvider()
    manager.register_provider(ProviderType.TENSORFLOW, provider)

    config = ModelConfig(
        model_id="test-model",
        name="Test Model",
        provider=ProviderType.TENSORFLOW,
    )
    manager.register_model(config)
    await manager.load_model("test-model")

    async def cancel_predict(model_id, inputs):
        raise asyncio.CancelledError

    provider.predict = cancel_predict

    with pytest.raises(asyncio.CancelledError):
        await manager.predict("test-model", {"input": "test"})

    assert manager.get_status("test-model") == ModelStatus.READY


@pytest.mark.asyncio
async def test_unload_cancellation_sets_failed_status():
    manager = ModelRuntimeManager()
    provider = MockProvider()
    manager.register_provider(ProviderType.TENSORFLOW, provider)

    config = ModelConfig(
        model_id="test-model",
        name="Test Model",
        provider=ProviderType.TENSORFLOW,
    )
    manager.register_model(config)
    await manager.load_model("test-model")

    async def cancel_unload(model_id):
        raise asyncio.CancelledError

    provider.unload = cancel_unload

    with pytest.raises(asyncio.CancelledError):
        await manager.unload_model("test-model")

    assert manager.get_status("test-model") == ModelStatus.FAILED
