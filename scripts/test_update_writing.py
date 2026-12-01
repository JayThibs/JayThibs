import unittest

from update_writing import END, START, Post, parse_feed, render, replace_section


def item(title: str, slug: str, date: str) -> str:
    return (
        f"<item><title><![CDATA[{title}]]></title>"
        f"<link>https://jacquesthibodeau.com/{slug}/</link>"
        f"<pubDate>{date}</pubDate></item>"
    )


FEED = (
    '<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel>'
    "<title>Aligned to Flourish</title><link>https://jacquesthibodeau.com/</link>"
    + item("Older", "older", "Fri, 09 Jan 2026 00:00:00 GMT")
    + item("Newest & [best]", "newest", "Mon, 30 Nov 2026 00:00:00 GMT")
    + item("Second", "second", "Sat, 21 Nov 2026 00:00:00 GMT")
    + item("Third", "third", "Mon, 16 Nov 2026 00:00:00 GMT")
    + item("Fourth", "fourth", "Mon, 09 Nov 2026 00:00:00 GMT")
    + item("", "untitled", "Mon, 02 Nov 2026 00:00:00 GMT")
    + "<item><title>Elsewhere</title><link>https://example.com/x/</link>"
    "<pubDate>Tue, 01 Dec 2026 00:00:00 GMT</pubDate></item>"
    + "</channel></rss>"
)


class UpdateWritingTest(unittest.TestCase):
    def test_parse_sorts_newest_first_and_skips_bad_items(self):
        posts = parse_feed(FEED)
        self.assertEqual([p.title for p in posts], ["Newest & [best]", "Second", "Third", "Fourth", "Older"])
        self.assertEqual(posts[0].date, "Nov 30, 2026")
        self.assertEqual(posts[3].date, "Nov 9, 2026")

    def test_render_lists_the_newest_five(self):
        posts = parse_feed(FEED) + [Post("Sixth", "https://jacquesthibodeau.com/sixth/", "Jan 1, 2026")]
        lines = render(posts).splitlines()
        self.assertEqual(len(lines), 5)
        self.assertEqual(
            lines[0],
            "- [Newest &amp; \\[best\\]](https://jacquesthibodeau.com/newest/) <sub>Nov 30, 2026</sub>",
        )
        self.assertNotIn("Sixth", lines[-1])

    def test_render_refuses_an_empty_feed(self):
        with self.assertRaises(ValueError):
            render([])

    def test_replace_section_touches_only_the_block(self):
        readme = f"top\n{START}\nold\n{END}\nbottom\n"
        self.assertEqual(replace_section(readme, "new"), f"top\n{START}\nnew\n{END}\nbottom\n")

    def test_replace_section_needs_both_markers_once(self):
        with self.assertRaises(ValueError):
            replace_section("no markers", "new")
        with self.assertRaises(ValueError):
            replace_section(f"{START}{START}{END}", "new")


if __name__ == "__main__":
    unittest.main()
