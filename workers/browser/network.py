from __future__ import annotations

from playwright.async_api import BrowserContext


class NetworkPolicy:
    def __init__(self, block_images: bool = True, block_fonts: bool = True, block_media: bool = True):
        self.block_images = block_images
        self.block_fonts = block_fonts
        self.block_media = block_media

    async def apply(self, context: BrowserContext) -> None:
        await context.route("**/*", self._route_handler)

    async def _route_handler(self, route, request):
        resource_type = request.resource_type
        if (self.block_images and resource_type == "image") or (self.block_fonts and resource_type == "font") or (self.block_media and resource_type == "media"):
            await route.abort()
            return
        await route.continue_()
