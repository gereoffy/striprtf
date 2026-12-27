import unittest

from striprtf.striprtf import rtf_to_text


class TestTextRuns(unittest.TestCase):
    """Plain text is processed in runs, not character by character."""

    def assert_text(self, body, expected):
        self.assertEqual(expected, rtf_to_text(r"{\rtf1\ansi " + body + "}"))

    def test_unicode_fallback_is_the_beginning_of_a_run(self):
        self.assert_text(r"\u8364?uro", "\u20acuro")
        self.assert_text(r"\uc3\u8364 EURo", "\u20aco")

    def test_unicode_fallback_is_the_whole_run(self):
        self.assert_text(r"\uc3\u8364 EUR\'6f", "\u20aco")

    def test_unicode_fallback_spans_runs(self):
        # the line break between the runs is not a fallback character
        self.assert_text("\\uc3\\u8364 EU\nROk", "\u20acOk")
        # an escape is one fallback character
        self.assert_text(r"\uc4\u8364 E\'55ROk", "\u20ack")

    def test_unicode_fallback_ends_at_the_group(self):
        self.assert_text(r"{\uc9\u8364 E}uro", "\u20acuro")

    def test_run_in_an_ignored_group(self):
        self.assert_text(r"a{\pict 0123456789abcdef}b{\*\unknown text}c", "abc")

    def test_whitespace_and_line_breaks(self):
        self.assert_text("a\tb  c\r\nd\ne", "a\tb  cde")

    def test_backslash_at_the_end_of_the_text(self):
        self.assertEqual("text\\", rtf_to_text("{\\rtf1 text\\"))


if __name__ == "__main__":
    unittest.main()
