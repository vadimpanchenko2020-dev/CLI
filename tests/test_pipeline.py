
import unittest
from package.factories import create_duration_filter, create_genre_filter
from package.pipeline import MusicPipeline


class TestMusicPipeline(unittest.TestCase):
    def test_pipeline_filters_tracks_correctly(self):
        tracks = [
            {"title": "Shape of You", "genre": "Pop", "duration": 233, "bpm": 96},
            {"title": "Bohemian Rhapsody", "genre": "Rock", "duration": 355, "bpm": 72},
            {"title": "Take On Me", "genre": "Synth-pop", "duration": 225, "bpm": 169},
        ]

        # Собираем конвейер из двух фильтров: жанр Pop и длительность до 250 сек
        pipeline = MusicPipeline([
            create_genre_filter("Pop"),
            create_duration_filter(250),
        ])

        result = pipeline(tracks)

        # Проверяем, что остались только 2 подходящих трека
        self.assertEqual(len(pipeline), 2)
        self.assertEqual(result[0]["title"], "Shape of You")
        self.assertEqual(result[1]["title"], "Take On Me")

    def test_empty_input(self):
        pipeline = MusicPipeline([create_genre_filter("Pop")])
        result = pipeline([])

        self.assertEqual(result, [])
        self.assertEqual(len(pipeline), 0)