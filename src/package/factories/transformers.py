
"""Модуль фабрики фильтров треков."""

from collections.abc import Callable, Iterable
from typing import Any

Track = dict[str, Any]
FilterFunc = Callable[[Track], bool]


def create_genre_filter(genre: str) -> FilterFunc:

    def genre_filter(track: Track) -> bool:
        return genre.lower() in str(track.get("genre", "")).lower()

    genre_filter.__name__ = f"genre_filter({genre})"
    return genre_filter


def create_duration_filter(max_seconds: int) -> FilterFunc:

    def duration_filter(track: Track) -> bool:
        return int(track.get("duration", 0)) <= max_seconds

    duration_filter.__name__ = f"duration_filter({max_seconds})"
    return duration_filter


def create_bpm_filter(min_bpm: int, max_bpm: int) -> FilterFunc:

    def bpm_filter(track: Track) -> bool:
        return min_bpm <= int(track.get("bpm", 0)) <= max_bpm

    bpm_filter.__name__ = f"bpm_filter({min_bpm}, {max_bpm})"
    return bpm_filter


def create_pipeline(filters: Iterable[FilterFunc]) -> FilterFunc:

    filter_list: list[FilterFunc] = list(filters)

    def pipeline(track: Track) -> bool:
        return all(f(track) for f in filter_list)

    names: str = ", ".join(getattr(f, "__name__", "filter") for f in filter_list)
    pipeline.__name__ = f"pipeline[{names}]"
    return pipeline
