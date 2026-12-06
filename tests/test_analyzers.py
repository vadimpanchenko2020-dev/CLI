
import unittest
from package.factories import create_duration_filter, create_genre_filter
from package.analyzers import Playlist

class TestPlaylist(unittest.TestCase):
    def test_Playlist_filters_tracks_correcly(self):
        tracks = [
            {"title": "Shape of You", "genre": "Pop", "duration": 233, "bpm": 96},
            {"title": "Bohemian Rhapsody", "genre": "Rock", "duration": 355, "bpm": 72},
            {"title": "Take On Me", "genre": "Synth-pop", "duration": 225, "bpm": 169},
        ]

        playlist = Playlist(tracks)

        playlist(create_genre_filter("Pop"))
        playlist(create_duration_filter(230))

        self.assertEqual(len(playlist), 1)
        self.assertIn("Take On Me", str(playlist))

        self.assertEqual(playlist.history(), ["genre_filter(Pop)", "duration_filter(230)"])


    def test_empty_playlist(self):
        playlist = Playlist([])
        playlist(create_genre_filter("Pop"))

        self.assertEqual(len(playlist), 0)
        self.assertEqual(str(playlist), "Пустой плейлист")
        