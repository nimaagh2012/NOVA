"""Core data models for NOVA's AI runtime."""

from enum import StrEnum
from pathlib import Path

from pydantic import BaseModel, ConfigDict, Field


class ProviderType(StrEnum):
    """Supported AI execution providers."""

    TENSORFLOW = "tensorflow"
    ONNX = "onnx"
    OLLAMA = "ollama"


class ModelStatus(StrEnum):
    """Lifecycle states of an AI model."""

    REGISTERED = "registered"
    LOADING = "loading"
    READY = "ready"
    RUNNING = "running"
    UNLOADING = "unloading"
    UNLOADED = "unloaded"
    FAILED = "failed"


class ModelConfig(BaseModel):
    """Configuration and metadata for an AI model."""

    model_config = ConfigDict(
        frozen=True,
        extra="forbid",
    )

    model_id: str = Field(min_length=1)
    name: str = Field(min_length=1)
    provider: ProviderType
    model_path: Path | None = None
    model_version: str | None = None
    description: str = ""
    device: str = "auto"
    enabled: bool = True
    metadata: dict[str, str] = Field(default_factory=dict)
