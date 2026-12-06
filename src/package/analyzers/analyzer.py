"""Модуль для хранения списка треков и применение к ним фильтров"""
from collections.abc import Callable, Iterable
from typing import Any

Track = dict[str, Any]
FilterFunc = Callable[[Track], bool]
class Playlist:

    def __init__(self, tracks: list):
        self._tracks = list(tracks)
        self._history = []

    def __call__(self, filter_func):
        self._tracks = [track for track in self._tracks if filter_func(track)]
        filter_name = getattr(filter_func, "__name__", "UnknownFilter")
        self._history.append(filter_name)
        return self

    def __len__(self):
        return len(self._tracks)

    def __str__(self):
        if not self._tracks:
            return "Пустой плейлист"
        pr_tracks = self._tracks[:3]
        titles = [track.get("title", " ") for track in pr_tracks]
        return f'Плейлист ({len(self._tracks)} треков). Первые треки: {", ".join(titles)}'

    def history(self):
        return self._history


tesyt = [
    {
        'title': 'Despacito',
        'genre': 'Reggaeton',
        'duration': 228,
        'bpm': 89
    },
    {
        'title': 'Shape of You',
        'genre': 'Pop',
        'duration': 233,
        'bpm': 96
    },
    {
        'title': 'Blinding Lights',
        'genre': 'Synthwave',
        'duration': 200,
        'bpm': 171
    },
    {
        'title': 'Macarena',
        'genre': 'Latin pop',
        'duration': 252,
        'bpm': 103
    },
    {
        'title': 'Billie Jean',
        'genre': 'Dance-pop',
        'duration': 294,
        'bpm': 117
    },
    {
        'title': 'Smells Like Teen Spirit',
        'genre': 'Grunge',
        'duration': 301,
        'bpm': 117
    },
    {
        'title': 'Get Lucky',
        'genre': 'Disco',
        'duration': 248,
        'bpm': 116
    },
    {
        'title': 'Take On Me',
        'genre': 'Synth-pop',
        'duration': 225,
        'bpm': 169
    },
    {
        'title': 'Gangnam Style',
        'genre': 'K-pop',
        'duration': 219,
        'bpm': 132
    },
    {
        'title': 'Bohemian Rhapsody',
        'genre': 'Progressive rock',
        'duration': 355,
        'bpm': 72
    }
]

def pop_filter(track):
    return "Pop" in track.get("genre", " ")


def short_filter(track):
    return track.get("duration", 0) < 240


# треки заданного жанра
def create_genre_filter(genre: str):
    def genre_filter(x):
        return genre in x.get("genre", "")

    genre_filter.__name__ = f"genre_filter({genre})"
    return genre_filter


# треки длительности не более n секунд
def create_duration_filter(max_seconds: int):
    def duration_filter(x):
        return x.get("duration", 0) <= max_seconds

    duration_filter.__name__ = f"duration_filter({max_seconds})"
    return duration_filter


# треки с темпом (BPM) в заданном диапазоне
def create_bpm_filter(min_bpm, max_bpm: int):
    def bpm_filter(x):
        return min_bpm <= x.get("bpm", 0) <= max_bpm

    bpm_filter.__name__ = f"bpm_filter({min_bpm}, {max_bpm})"
    return bpm_filter


# применение списка фильтров последовательно
def create_pipeline(filters):
    def pipeline(x):
        return all(f(x) for f in filters)  # все элементы True

    filters_names = ", ".join(getattr(f, "__name__", "filter") for f in filters)
    pipeline.__name__ = f"pipeline[{filters_names}]"
    return pipeline


# --- Проверка работы ---

my_playlist = Playlist(tesyt)

pop_f = create_genre_filter("Pop")
short_f = create_duration_filter(250)

my_playlist(pop_f)
my_playlist(short_f)

pipeline_playlist = Playlist(tesyt)
bpm_f = create_bpm_filter(80, 110)
my_pipeline = create_pipeline([pop_f, bpm_f])
pipeline_playlist(my_pipeline)

