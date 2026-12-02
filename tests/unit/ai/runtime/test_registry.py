"""Tests for the AI model registry."""

import pytest

from nova.ai.runtime.models import ModelConfig, ProviderType
from nova.ai.runtime.registry import (
    ModelAlreadyRegisteredError,
    ModelNotRegisteredError,
    ModelRegistry,
)


@pytest.fixture
def registry() -> ModelRegistry:
    return ModelRegistry()


@pytest.fixture
def model_config() -> ModelConfig:
    return ModelConfig(
        model_id="test-model",
        name="Test Model",
        provider=ProviderType.TENSORFLOW,
    )


def test_register_and_get_model(
    registry: ModelRegistry,
    model_config: ModelConfig,
) -> None:
    registry.register(model_config)

    assert registry.get("test-model") == model_config


def test_duplicate_registration_raises_error(
    registry: ModelRegistry,
    model_config: ModelConfig,
) -> None:
    registry.register(model_config)

    with pytest.raises(ModelAlreadyRegisteredError):
        registry.register(model_config)


def test_get_unregistered_model_raises_error(
    registry: ModelRegistry,
) -> None:
    with pytest.raises(ModelNotRegisteredError):
        registry.get("missing-model")


def test_unregister_model(
    registry: ModelRegistry,
    model_config: ModelConfig,
) -> None:
    registry.register(model_config)

    removed = registry.unregister("test-model")

    assert removed == model_config
    assert len(registry) == 0


def test_unregister_unregistered_model_raises_error(
    registry: ModelRegistry,
) -> None:
    with pytest.raises(ModelNotRegisteredError):
        registry.unregister("missing-model")


def test_list_models(
    registry: ModelRegistry,
    model_config: ModelConfig,
) -> None:
    registry.register(model_config)

    assert registry.list_models() == (model_config,)


def test_empty_registry(
    registry: ModelRegistry,
) -> None:
    assert len(registry) == 0
    assert registry.list_models() == ()
