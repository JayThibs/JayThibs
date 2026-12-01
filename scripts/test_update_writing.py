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
        self.assertEqual([p.slug for p in posts], ["newest", "second", "third", "fourth", "older"])
        self.assertEqual(posts[0].date, "Nov 30, 2026")
        self.assertEqual(posts[3].date, "Nov 9, 2026")

    def test_render_makes_cards_then_a_list(self):
        block = render(parse_feed(FEED))
        self.assertEqual(block.count("<img "), 4)
        self.assertIn('src="https://jacquesthibodeau.com/og/newest/image.png"', block)
        self.assertIn('alt="Newest &amp; [best] (Nov 30, 2026)"', block)
        self.assertEqual(block.count("<br>"), 1)
        self.assertIn("- [Older](https://jacquesthibodeau.com/older/) <sub>Jan 9, 2026</sub>", block)

    def test_list_titles_escape_markdown_brackets(self):
        posts = [Post(f"T{i}", f"https://jacquesthibodeau.com/t{i}/", "Jan 1, 2026") for i in range(4)]
        posts.append(Post("A [bracket] & more", "https://jacquesthibodeau.com/b/", "Jan 1, 2026"))
        self.assertIn("- [A \\[bracket\\] &amp; more](https://jacquesthibodeau.com/b/)", render(posts))

    def test_render_refuses_a_short_feed(self):
        with self.assertRaises(ValueError):
            render(parse_feed(FEED)[:3])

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
