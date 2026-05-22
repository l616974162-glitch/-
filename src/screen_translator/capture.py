from __future__ import annotations

from dataclasses import dataclass

from PIL import Image, ImageGrab


@dataclass(frozen=True)
class CaptureRegion:
    left: int
    top: int
    right: int
    bottom: int

    @property
    def is_valid(self) -> bool:
        return self.right > self.left and self.bottom > self.top

    def normalized(self) -> "CaptureRegion":
        return CaptureRegion(
            min(self.left, self.right),
            min(self.top, self.bottom),
            max(self.left, self.right),
            max(self.top, self.bottom),
        )

    def to_bbox(self) -> tuple[int, int, int, int]:
        region = self.normalized()
        return region.left, region.top, region.right, region.bottom


class ScreenCapture:
    def grab(self, region: CaptureRegion) -> Image.Image:
        normalized = region.normalized()
        if not normalized.is_valid:
            raise ValueError("框选区域太小。")
        return ImageGrab.grab(bbox=normalized.to_bbox(), all_screens=True)

