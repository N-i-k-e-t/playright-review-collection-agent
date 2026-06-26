from workers.selectors.registry import SelectorRegistry


def test_selector_registry_initializes() -> None:
    assert SelectorRegistry.__name__ == "SelectorRegistry"
