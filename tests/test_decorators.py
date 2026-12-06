import unittest
from package.decorators import log_and_count, retry

class TestDecorators(unittest.TestCase):
    def test_log_and_count_works(self):
        @log_and_count
        def add(a: int, b: int) -> int:
            return a + b

        result = add(2, 3)
        self.assertEqual(result, 5)
        self.assertEqual(add.count_calls, 1)

    def test_retry_succeeds_after_failure(self):
        attempts = 0

        @retry(times=3)
        def unstable_func() -> str:
            nonlocal attempts
            attempts += 1
            if attempts < 2:
                raise ValueError("Временный сбой")
            return "OK"

        self.assertEqual(unstable_func(), "OK")
        self.assertEqual(attempts, 2)