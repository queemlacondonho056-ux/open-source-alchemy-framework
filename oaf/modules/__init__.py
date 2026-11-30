"""模块。"""

from .base import Module
from .memory import InMemoryMemoryModule
from .personality import BlankPersonalityModule
from .wishes import SimpleWishModule

__all__ = ["Module", "BlankPersonalityModule", "InMemoryMemoryModule", "SimpleWishModule"]
