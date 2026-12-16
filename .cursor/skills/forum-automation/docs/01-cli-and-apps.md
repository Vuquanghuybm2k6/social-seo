# CLI & Forum Apps Guide

## 1. Unified Command Pattern
Each forum is packaged as an independent Python app under `apps/<app_name>/`:

```powershell
python -m apps.<app_name>.cli <action> [options]
```

Supported `<action>` values across all **56 apps**:
- `login`: Authenticate with `--username` and `--password`; saves cookies to `sessions/<app_name>_cookies.json`.
- `list`: Fetch recent posts/threads (`--page`, `--limit`).
- `get`: Fetch post/thread content and existing comments (`<id | slug | url>`).
- `post`: Create a new post/thread (`"<title>" "<message>" --target <node_or_category_id>`).
- `comment`: Post a reply/comment (`"<id | slug | url>" "<message>"`).

## 2. Authentication & Session Management (`sessions/`)

### Option A: Direct CLI Login
```powershell
python -m apps.vibecode.cli login --username "email@example.com" --password "password"
```
Or via environment variables:
```powershell
$env:FORUM_USERNAME="email@example.com"
$env:FORUM_PASSWORD="password"
python -m apps.viblo.cli login
```

### Option B: Browser Cookie Import (Discourse / SSO / Cloudflare)
For Discourse forums or SSO/OAuth-gated sites:
1. Log in manually in a browser.
2. Export cookies as JSON (e.g., `_forum_session` and `_t` for Discourse) to `sessions/<app_name>_cookies.json`:
```json
[
  {"name": "_forum_session", "value": "...", "domain": "blenderartists.org", "path": "/"},
  {"name": "_t", "value": "...", "domain": "blenderartists.org", "path": "/"}
]
```
Or pass `--cookies path/to/cookies.json`.

## 3. Platform Examples

### Discourse (`n8n`, `blender`, `cardano`, `daynhauhoc`, `docker`, `shopify`, etc.)
```powershell
python -m apps.cardano.cli list --limit 5
python -m apps.cardano.cli get 158899
python -m apps.cardano.cli comment 158899 "Context-aware reply"
python -m apps.n8n.cli post "Post Title" "Post Body" --target 12
```

### XenForo (`vibecode`, `voz`, `tinhte`, `vnzoom`, `handheld`, `otofun`, `otosaigon`, `techrum`, `diendan_it`, `dembuon`)
```powershell
python -m apps.vibecode.cli list --limit 5
python -m apps.vibecode.cli comment "https://diendanvibecode.com/threads/slug.163/" "Context-aware reply"
python -m apps.vibecode.cli post "Post Title" "Post Body" --target "/forums/ban-tin-cong-nghe.2/"
```

### Viblo (`viblo`)
```powershell
python -m apps.viblo.cli list --limit 5
python -m apps.viblo.cli get oKLnqawGJQO
python -m apps.viblo.cli comment oKLnqawGJQO "Context-aware reply"
```

## 4. Common Error Handling
- **`403 Forbidden`**: Account lacks verification (e.g., `tinhte.vn/xacthuc`) or node is restricted; for `voz.vn`, import browser cookies.
- **`422 Unprocessable Entity`**:
  - Topic is `closed` or `archived` -> pick another open topic.
  - New `trust_level_0` account blocked from posting links (`bubble`, `cartalk`, `elastic`) -> post non-link comments first to reach `trust_level_1`.
- **`enqueued` (Discourse)**: Submission succeeded and is queued for moderator approval (`trust_level_0`).
