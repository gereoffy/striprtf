import unittest

from striprtf.striprtf import rtf_to_text


class TestFcharsetDigits(unittest.TestCase):
    def test_huge_charset_uses_the_document_codepage(self):
        for digits in (4, 10, 11, 5000):
            with self.subTest(digits=digits):
                rtf = (
                    r"{\rtf1\ansi\ansicpg1252{\fonttbl{\f0\fcharset"
                    + "9" * digits
                    + r" Font;}}\f0 caf\'e9}"
                )
                self.assertEqual("caf\u00e9", rtf_to_text(rtf))


if __name__ == "__main__":
    unittest.main()
