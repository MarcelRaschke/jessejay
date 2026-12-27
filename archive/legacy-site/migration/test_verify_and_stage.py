import unittest
from verify_and_stage import audit, navigation, stage_page


class StageTests(unittest.TestCase):
    def test_home_links(self):
        audit(navigation().decode())

    def test_legacy_links_rewrite(self):
        raw = b'<a href="contact.php">Booking</a><a href="music.php">Music</a>'
        rendered = stage_page(raw, "mythos.html").decode()
        self.assertIn("https://djjessejay.ch/BDSN/booking.html", rendered)
        self.assertIn("https://djjessejay.ch/BDSN/music.html", rendered)
        self.assertNotIn('href="contact.php"', rendered)

    def test_unsafe_rejected(self):
        for value in (
            '<script>alert(1)</script>',
            '<img src="https://example.org/a.png">',
            '<a href="javascript:alert(1)">x</a>',
            '<a href="data:text/html,x">x</a>',
            '<a href="../db.sql">x</a>',
            '<div onclick="x()">x</div>',
            '<style>@import "https://example.org/a.css";</style>',
            '<style>x{background:url(foo)}</style>',
            '<a href="#missing">x</a>',
            '<meta http-equiv="refresh" content="0;url=x">',
        ):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    audit(value)

    def test_new_file_denied(self):
        with self.assertRaises(ValueError):
            stage_page(b"<p>Test</p>", "private.html")

    def test_unexpected_link_in_other_page_denied(self):
        with self.assertRaises(ValueError):
            stage_page(b'<a href="contact.php">Contact</a>',
                       "anthropic-mythos.html")


if __name__ == "__main__":
    unittest.main()
