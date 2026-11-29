# ADR-001: Primary Machine Learning Framework

## Status
Accepted

## Decision

TensorFlow is the primary machine learning framework of NOVA.

Keras is the preferred high-level API for neural network development.

## Architecture

- TensorFlow: model training and development.
- Keras: neural network architecture and training APIs.
- TensorFlow Runtime: execution of compatible models.
- ONNX Runtime: cross-framework model inference.
- llama.cpp: local language model inference.
- LiteRT: lightweight and edge deployment.
- PyTorch: optional isolated compatibility support.

## Design Principles

1. The system must not depend on a single model runtime.
2. Model training and inference must remain separate.
3. Every model must have a defined runtime and compatibility profile.
4. GPU and CPU execution must both be supported.
5. Model selection must consider hardware resources.
6. Model evaluation must be independent of model training.

## Consequences

TensorFlow becomes the primary framework for NOVA's
Model Factory and neural network development.

The Model Manager must support multiple runtimes.
