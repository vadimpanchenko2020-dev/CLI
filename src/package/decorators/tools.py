"""Модуль добавления функциям обработки треков дополнительные возможности"""
import functools
import random
import logging
def retry(times=3):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == times - 1:
                        raise e
        return wrapper
    return decorator

logging.basicConfig(level="DEBUG")

def log_and_count(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.count_calls += 1
        logging.debug(func.__name__, args)
        return func(*args, **kwargs)
    wrapper.count_calls = 0
    return wrapper

# треки заданного жанра
def create_genre_filter(genre: str):
    @log_and_count
    def genre_filter(x):
        return genre in x.get('genre', '')
    return genre_filter

# треки длительности не более n секундсд
def create_duration_filter(max_seconds: int):
    @log_and_count
    def duration_filter(x):
        return x.get('duration', 0) <= max_seconds
    return duration_filter

# треки с темпом (BPM) в заданном диапазоне
def create_bpm_filter(min_bpm, max_bpm: int):
    @log_and_count
    def bpm_filter(x):
        return min_bpm <= x.get('bpm', 0) <= max_bpm
    return bpm_filter

# применение списка фильтров последовательно
def create_pipeline(filters):
    @log_and_count
    @retry(times=3)
    def pipeline(x):
        if random.random() < 0.5:
            raise RuntimeError('Сбой базы данных при обработке трека')
        return [track for track in tesyt if all(f(track) for f in filters)]
    return pipeline

tesyt = [
    {
        'title': 'Despacito',
        'genre': 'Disco',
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

genre_f = create_genre_filter('Disco')
duration_f = create_duration_filter(250)
bpm_f = create_bpm_filter(50, 200)
my_pipeline = create_pipeline([genre_f, duration_f, bpm_f])



