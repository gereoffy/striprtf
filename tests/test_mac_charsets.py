import codecs
import unittest

from striprtf.striprtf import charset_map, rtf_to_text


class TestMacCharsets(unittest.TestCase):
    def test_every_charset_has_a_codec(self):
        for charset, encoding in charset_map.items():
            with self.subTest(charset=charset, encoding=encoding):
                codecs.lookup(encoding)

    def test_letters(self):
        for charset, escaped, expected in (
            (78, r"\'82\'a0", "\u3042"),  # Japanese
            (79, r"\'a4\'a4", "\u4e2d"),  # Traditional Chinese
            (80, r"\'b0\'a1", "\uac00"),  # Korean
            (82, r"\'e0\'fa", "\u05d0\u05ea"),  # Hebrew
            (85, r"\'d6\'d0", "\u4e2d"),  # Simplified Chinese
            (86, r"\'af\'bf", "\u0218\u0219"),  # Romanian
            (87, r"\'80\'ba", "\u0410\u0407"),  # Ukrainian
            (88, r"\'a1\'d2", "\u0e01\u0e32"),  # Thai
            (89, r"\'ce\'f5", "\u0151\u0171"),  # Central European
        ):
            with self.subTest(charset=charset):
                rtf = (
                    r"{\rtf1\mac{\fonttbl{\f0\fcharset%d Font;}}\f0 %s}"
                    % (charset, escaped)
                )
                self.assertEqual(expected, rtf_to_text(rtf))


if __name__ == "__main__":
    unittest.main()
