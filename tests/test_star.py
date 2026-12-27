import unittest

from striprtf.striprtf import rtf_to_text


class TestStar(unittest.TestCase):
    def assert_text(self, body, expected):
        self.assertEqual(expected, rtf_to_text(r"{\rtf1\ansi " + body + "}"))

    def test_star_inside_a_group_does_not_hide_the_text(self):
        # written by OpenOffice
        self.assert_text(r"a{\fs24\b\*\cs121\b text}b", "atextb")
        self.assert_text(r"a{x\*\cs121 text}b", "axtextb")

    def test_star_at_the_beginning_of_a_group(self):
        self.assert_text(r"a{\*\unknown text}b", "ab")
        self.assert_text(r"a{\*\unknown x{\b y}z}b", "ab")

    def test_star_after_a_line_break(self):
        self.assert_text("a{\r\n\\*\\unknown text}b", "ab")

    def test_destination_after_a_star_inside_a_group(self):
        # a known destination is ignored at any place
        self.assert_text(r"a{\object\objw1\*\objdata 0105}b", "ab")
        self.assert_text(r"a{\b\*\generator Writer;}b", "ab")

    def test_star_in_an_ignored_group(self):
        self.assert_text(r"a{\*\unknown{\b\*\cs1 text}}b", "ab")

    def test_text_box(self):
        self.assert_text(r"a{\shp{\*\shpinst{\shptxt box}}}b", "aboxb")
        self.assert_text("a{\\shp{\\*\n\\shpinst{\\shptxt box}}}b", "aboxb")


if __name__ == "__main__":
    unittest.main()
