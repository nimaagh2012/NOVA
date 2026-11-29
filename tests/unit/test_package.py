from importlib import import_module


def test_nova_package_imports() -> None:
    modules = [
        "nova",
        "nova.core",
        "nova.infrastructure",
        "nova.security",
        "nova.shared",
    ]

    for module in modules:
        import_module(module)
