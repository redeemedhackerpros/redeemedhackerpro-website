"""Unit tests for content subject duplicate detection."""
import unittest

from content_dedup import find_duplicate_subject, normalize_subject


class ContentDedupTests(unittest.TestCase):
    def test_removes_editorial_prefix_and_normalizes(self):
        self.assertEqual(
            normalize_subject("Quick security tip: Review Connected Apps"),
            "review connected apps",
        )

    def test_exact_subject_is_blocked(self):
        self.assertIsNotNone(
            find_duplicate_subject(
                "Check links before signing in",
                {"check links before signing in"},
            )
        )

    def test_curated_subject_group_blocks_related_wording(self):
        self.assertIn(
            "topic group",
            find_duplicate_subject(
                "Review app permissions",
                {"review connected apps"},
                candidate_group="account-app-access-review",
                published_groups={"account-app-access-review"},
            ),
        )

    def test_near_identical_subject_is_blocked(self):
        self.assertIsNotNone(
            find_duplicate_subject(
                "Check website security warning",
                {"check website security warnings"},
            )
        )

    def test_different_subject_is_allowed(self):
        self.assertIsNone(
            find_duplicate_subject(
                "Create an incident contact plan",
                {"Report suspected phishing", "Use a password manager"},
            )
        )


if __name__ == "__main__":
    unittest.main()
