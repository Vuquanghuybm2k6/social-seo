"""Unit tests for Tiered Backlink, Cross-Posting, and Cross-Commenting."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from apps.link_manager import ContentLinkManager, ContentRegistry, ContentSuggester


class TestLinkManagerMatrix(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp.name) / "test.db"
        self.reg = ContentRegistry(db_path=self.db_path)
        self.links = ContentLinkManager(db_path=self.db_path)
        self.suggester = ContentSuggester(db_path=self.db_path)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_eight_matrix_cases_and_tier_paths(self) -> None:
        # Tier 1: Post A on n8n -> redai.vn
        post_a = self.reg.add_content(
            "Post", "n8n", "Intro to RedAI automation https://redai.vn",
            title="RedAI on n8n", topic="AI automation",
            url="https://community.n8n.io/t/redai/100", permalink="https://community.n8n.io/t/redai/100",
        )
        self.links.add_link(post_a["id"], "POST_TO_WEBSITE", "https://redai.vn", "n8n", "website")

        # Tier 1: Comment A on n8n -> redai.vn
        comment_a = self.reg.add_content(
            "Comment", "n8n", "Check out https://redai.vn", parent_id=post_a["id"],
            topic="AI automation", url="https://community.n8n.io/t/redai/100",
            permalink="https://community.n8n.io/t/redai/100/2",
        )
        self.links.add_link(comment_a["id"], "COMMENT_TO_WEBSITE", "https://redai.vn", "n8n", "website")

        # 1 & 2: Post -> Post (same platform n8n->n8n, cross platform vibecode->n8n)
        post_b_same = self.reg.add_content("Post", "n8n", "Ref Post A", title="Workflow tips", topic="AI", url="https://community.n8n.io/t/tips/101", permalink="https://community.n8n.io/t/tips/101")
        self.links.add_link(post_b_same["id"], "POST_TO_POST", post_a["url"], "n8n", "n8n", target_content_id=post_a["id"])

        post_b_cross = self.reg.add_content("Post", "vibecode", "Ref Post A", title="Vibe AI", topic="AI", url="https://diendanvibecode.com/threads/162/", permalink="https://diendanvibecode.com/threads/162/")
        self.links.add_link(post_b_cross["id"], "POST_TO_POST", post_a["url"], "vibecode", "n8n", target_content_id=post_a["id"])

        # 3 & 4: Post -> Comment (same & cross)
        self.links.add_link(post_b_same["id"], "POST_TO_COMMENT", comment_a["permalink"], "n8n", "n8n", target_content_id=comment_a["id"])
        self.links.add_link(post_b_cross["id"], "POST_TO_COMMENT", comment_a["permalink"], "vibecode", "n8n", target_content_id=comment_a["id"])

        # 5 & 6: Comment -> Post (same & cross)
        comment_b_same = self.reg.add_content("Comment", "n8n", "See Post A", parent_id=post_b_same["id"], url=post_b_same["url"], permalink="https://community.n8n.io/t/tips/101/2")
        comment_b_cross = self.reg.add_content("Comment", "vibecode", "See Post A", parent_id=post_b_cross["id"], url=post_b_cross["url"], permalink="https://diendanvibecode.com/posts/227/")
        self.links.add_link(comment_b_same["id"], "COMMENT_TO_POST", post_a["url"], "n8n", "n8n", target_content_id=post_a["id"])
        self.links.add_link(comment_b_cross["id"], "COMMENT_TO_POST", post_a["url"], "vibecode", "n8n", target_content_id=post_a["id"])

        # 7 & 8: Comment -> Comment (same & cross)
        self.links.add_link(comment_b_same["id"], "COMMENT_TO_COMMENT", comment_a["permalink"], "n8n", "n8n", target_content_id=comment_a["id"])
        self.links.add_link(comment_b_cross["id"], "COMMENT_TO_COMMENT", comment_a["permalink"], "vibecode", "n8n", target_content_id=comment_a["id"])

        paths = self.links.get_tier_paths("redai.vn")
        self.assertEqual(len(paths["tier1"]), 2)
        self.assertEqual(len(paths["tier2"]), 8)

        # Suggester & duplicate detection
        suggestions = self.suggester.suggest("AI automation workflow with RedAI", topic="AI")
        self.assertTrue(len(suggestions) >= 1)
        self.assertEqual(len(self.links.detect_duplicate_links(post_a["id"], "https://redai.vn")), 1)


if __name__ == "__main__":
    unittest.main()
