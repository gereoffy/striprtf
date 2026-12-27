import unittest

from striprtf.striprtf import rtf_to_text

# \f0 (the default font) is cp1250, \f1 is cp1252, \f2 is cp1251:
# \'f5 is U+0151, U+00F5 and U+0445 in them
HEADER = (
    r"{\rtf1\ansi\ansicpg1250\deff0"
    r"{\fonttbl{\f0\fcharset238 Times;}{\f1\fcharset0 Arial;}{\f2\fcharset204 Arial;}}"
)


class TestPlain(unittest.TestCase):
    def assert_text(self, body, expected):
        self.assertEqual(expected, rtf_to_text(HEADER + body + "}"))

    def test_plain_selects_the_default_font(self):
        self.assert_text(r"\f1 \'f5\plain \'f5", "\u00f5\u0151")

    def test_font_after_plain(self):
        self.assert_text(
            r"\f1 \'f5\plain\f2 \'f5\plain\fs24 \'f5", "\u00f5\u0445\u0151"
        )

    def test_plain_is_scoped_to_the_group(self):
        self.assert_text(r"\f1 \'f5{\plain \'f5}\'f5", "\u00f5\u0151\u00f5")

    def test_pard_keeps_the_font(self):
        # \pard resets only the paragraph formatting
        self.assert_text(r"\f1 \'f5\pard \'f5", "\u00f5\u00f5")

    def test_plain_without_default_font(self):
        # no \deff: the document codepage is used
        source = (
            r"{\rtf1\ansi\ansicpg1250{\fonttbl{\f1\fcharset0 Arial;}}"
            r"\f1 \'f5\plain \'f5}"
        )
        self.assertEqual("\u00f5\u0151", rtf_to_text(source))


if __name__ == "__main__":
    unittest.main()
