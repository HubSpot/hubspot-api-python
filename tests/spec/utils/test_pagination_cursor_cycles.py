from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import Mock

from hubspot.utils.objects import fetch_all


def make_page(result, next_cursor=None):
    paging = None
    if next_cursor is not None:
        paging = SimpleNamespace(next=SimpleNamespace(after=next_cursor))
    return SimpleNamespace(results=[result], paging=paging)


class TestPaginationCursorCycles(TestCase):
    def test_rejects_repeated_cursor(self):
        for cursors in [("a", "a"), ("a", "b", "a")]:
            with self.subTest(cursors=cursors):
                api = Mock()
                api.get_page.side_effect = [
                    make_page(i, cursor) for i, cursor in enumerate(cursors)
                ]

                with self.assertRaisesRegex(ValueError, "repeated pagination cursor"):
                    fetch_all(api)

                self.assertEqual(
                    [call.kwargs["after"] for call in api.get_page.call_args_list],
                    [None, *cursors[:-1]],
                )

    def test_stops_at_limit_before_following_repeated_cursor(self):
        api = Mock()
        api.get_page.side_effect = [make_page(1, "a"), make_page(2, "a")]

        self.assertEqual(fetch_all(api, limit=2), [1, 2])
        self.assertEqual(api.get_page.call_count, 2)

    def test_collects_distinct_pages(self):
        api = Mock()
        api.get_page.side_effect = [make_page(1, "a"), make_page(2, "b"), make_page(3)]

        self.assertEqual(fetch_all(api), [1, 2, 3])
