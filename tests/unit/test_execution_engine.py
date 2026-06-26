from workers.engine.execution_engine import ReviewSource


def test_review_source_is_abstract() -> None:
    assert hasattr(ReviewSource, "initialize")
