"""Пакет для анаиза и фильтрации обработанных музакальных треков"""

from .analyzers import FilterFunc, Playlist, Track, pop_filter, short_filter
from .decorators import log_and_count, retry
from .factories import (
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
    create_pipeline,
)
from .pipeline import MusicPipeline

__version__: str = "0.1.0"

__all__: list[str] = [
    "FilterFunc",
    "MusicPipeline",
    "Playlist",
    "Track",
    "create_bpm_filter",
    "create_duration_filter",
    "create_genre_filter",
    "create_pipeline",
    "log_and_count",
    "pop_filter",
    "retry",
    "short_filter",
]