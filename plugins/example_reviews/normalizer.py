from __future__ import annotations

from typing import Any

from workers.normalizers.base_normalizer import BaseNormalizer


class ExampleReviewsNormalizer(BaseNormalizer):
    def normalize(self, data: dict[str, Any]) -> dict[str, Any]:
        return {
            "text": self.clean_text(data.get("text")),
            "date": self.parse_date(data.get("date")),
        }
