from workers.normalizers.base_normalizer import BaseNormalizer


def test_normalizer_hash_payload() -> None:
    payload = {"text": "hello"}
    assert len(BaseNormalizer.hash_payload(payload)) == 64
