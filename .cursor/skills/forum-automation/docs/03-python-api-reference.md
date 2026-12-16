# Python API Reference

Import forum clients and link management modules directly in Python.

## 1. Forum Clients
```python
from apps.vibecode import VibeCodeClient
from apps.cardano import CardanoClient

# XenForo
vc = VibeCodeClient()
vc.load_cookies()
posts = vc.list_posts(page=1)[:5]
detail = vc.get_post(posts[0]["url"])
# vc.comment(posts[0]["url"], "Context-aware reply")

# Discourse
cc = CardanoClient()
cc.load_cookies()
topics = cc.list_posts(page=0)[:5]
topic_detail = cc.get_post(topics[0]["topic_id"])
# cc.comment(topics[0]["topic_id"], "Context-aware reply")
```

## 2. Content Registry, Link Manager, Suggester & Monitor
```python
from apps.link_manager import (
    ContentRegistry,
    ContentLinkManager,
    ContentSuggester,
    LinkMonitor,
)

reg = ContentRegistry()
links = ContentLinkManager()
suggester = ContentSuggester()
monitor = LinkMonitor()

# 1. Register Tier 1 post
p1 = reg.add_content(
    "Post", "vibecode", "Post body...",
    title="Title", topic="AI Agent",
    url="https://diendanvibecode.com/threads/163/",
    permalink="https://diendanvibecode.com/threads/163/",
)
links.add_link(p1["id"], "POST_TO_WEBSITE", "https://redai.vn", "vibecode", "website")

# 2. Suggest references
refs = suggester.suggest("AI Agent workflow", topic="AI", limit=3)

# 3. Query Tier 1 & Tier 2 paths
paths = links.get_tier_paths("redai.vn")

# 4. Verify URL health & rel attributes
status = monitor.check_url("https://diendanvibecode.com/threads/163/", target_href="redai.vn")
```
