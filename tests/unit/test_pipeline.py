from workers.storage.pipeline import AsyncBatchPipeline


def test_pipeline_class_exists() -> None:
    assert AsyncBatchPipeline.__name__ == "AsyncBatchPipeline"
