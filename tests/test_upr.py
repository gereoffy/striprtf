import unittest

from striprtf.striprtf import rtf_to_text


class TestUpr(unittest.TestCase):
    def test_ud_in_the_header_does_not_hide_the_document(self):
        source = r"{\rtf1\ansi\ansicpg1252\ud1\deff0 Hello \b World\b0\par}"
        self.assertEqual("Hello World\n", rtf_to_text(source))

    def test_ud_without_star_does_not_hide_the_rest_of_the_group(self):
        self.assertEqual("before after", rtf_to_text(r"{\rtf1 before {\ud after}}"))

    def test_upr_group_is_ignored(self):
        # {\upr{ANSI text}{\*\ud{Unicode text}}}: the result is the same as before
        source = r"{\rtf1 a{\upr{ansi}{\*\ud{\u117 ?nicode}}}b}"
        self.assertEqual("ab", rtf_to_text(source))

    def test_starred_ud_is_ignored(self):
        self.assertEqual("ab", rtf_to_text(r"{\rtf1 a{\*\ud{unicode}}b}"))


if __name__ == "__main__":
    unittest.main()
