import unittest
from package.factories import (
    create_bpm_filter,
    create_duration_filter,
    create_genre_filter,
    create_pipeline,
)


class TestFactories(unittest.TestCase):
    def test_filters_correctly(self):
        duration_f = create_duration_filter(230)
        genre_f = create_genre_filter("Pop")
        bpm_f = create_bpm_filter(90, 130)

        good_track = {"title": "Test", "genre": "Pop", "duration": 200, "bpm": 110}
        long_track = {"title": "Long", "genre": "Pop", "duration": 300, "bpm": 110}

        self.assertTrue(duration_f(good_track))
        self.assertFalse(duration_f(long_track))
        self.assertTrue(genre_f(good_track))
        self.assertTrue(bpm_f(good_track))

    def test_pipeline_and_empty_input(self):
        pipeline = create_pipeline([create_duration_filter(230), create_genre_filter("Pop")])
        self.assertFalse(pipeline({}))