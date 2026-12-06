"""Модуль применения фильтров к трекам последовательно"""
class MusicPipeline:
    
    def __init__(self, filters):
        self.filters = list(filters)
        self.filter_list = []

    def procces(self, tracks):
        self.filter_list = []
        for track in tracks:
            if all(f(track) for f in self.filters):
                self.filter_list.append(track)
        return self.filter_list

    def __call__(self, tracks):
        return self.procces(tracks)
    
    def __len__(self):
        return len(self.filter_list)

    def __iter__(self):
        return iter(self.filter_list)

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

my_music = MusicPipeline([create_genre_filter('Reggaeton'), create_duration_filter(230), create_bpm_filter(85, 120)])

result = my_music(tesyt)

