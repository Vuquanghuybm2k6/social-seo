# Tiered Backlink, Cross-Posting & Cross-Commenting Guide

`apps/link_manager/` uses SQLite (`data/forum_links.db` or `FORUM_DB_PATH`) to track published content and 2-tier link relationships.

## 1. Two-Tier Link Model
- **Tier 1 (Direct)**: Post or comment linking directly to the target website (`POST_TO_WEBSITE`, `COMMENT_TO_WEBSITE`).
- **Tier 2 (Indirect)**: Post or comment referencing a Tier 1 post/comment (`POST_TO_POST`, `POST_TO_COMMENT`, `COMMENT_TO_POST`, `COMMENT_TO_COMMENT`), both same-platform and cross-platform.

## 2. Standard Publishing Workflow

### Step 1: Find Relevant References (`suggest`)
```powershell
python -m apps.forum_cli suggest "AI Agent workflow automation" --topic "AI" --limit 5
```
Returns matching items from `contents` with keyword match reasons and `duplicate_url` flags.

### Step 2: Preview Final Content (`--preview`)
```powershell
python -m apps.vibecode.cli post "Title" "Body..." --target "/forums/ban-tin-cong-nghe.2/" --ref-ids "1" --website "https://redai.vn" --topic "AI Agent" --preview
```

### Step 3: Publish & Save to Registry (`--save-registry`)
```powershell
# Tier 1 post pointing to target website
python -m apps.vibecode.cli post "Title" "Body mentioning https://redai.vn" --target "/forums/ban-tin-cong-nghe.2/" --website "https://redai.vn" --topic "AI Agent" --save-registry

# Tier 2 cross-comment referencing Registry ID 1
python -m apps.viblo.cli comment oKLnqawGJQO "Context-aware comment..." --ref-ids "1" --topic "AI Agent" --save-registry
```

## 3. Link Management & Monitoring
```powershell
python -m apps.forum_cli registry list
python -m apps.forum_cli registry get 1
python -m apps.forum_cli links list
python -m apps.forum_cli links paths "redai.vn"
python -m apps.forum_cli monitor 1
```
