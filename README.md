# Forum Automation Tools

Packaged per-app Python tools for listing posts, reading threads/comments, and commenting across 5 Vietnamese tech forums:

- `apps/voz/` — `voz.vn` (XenForo 2.3)
- `apps/tinhte/` — `tinhte.vn` (XenForo + `appforo` JSON API)
- `apps/vnzoom/` — `vn-z.vn` (XenForo 2)
- `apps/viblo/` — `viblo.asia` (`accounts.viblo.asia` + `api.viblo.asia`)
- `apps/daynhauhoc/` — `daynhauhoc.com` (Discourse JSON API)

## Quick Start

```powershell
# Login (saves cookies to sessions/<app>_cookies.json)
python -m apps.forum_cli tinhte login --username "<email>" --password "<password>"
python -m apps.forum_cli vnzoom login --username "<email>" --password "<password>"
python -m apps.forum_cli viblo login --username "<email>" --password "<password>"

# List posts
python -m apps.forum_cli voz list --limit 5
python -m apps.forum_cli tinhte list --limit 5
python -m apps.forum_cli vnzoom list --limit 5
python -m apps.forum_cli viblo list --limit 5
python -m apps.forum_cli daynhauhoc list --limit 5

# Read post/thread & comments
python -m apps.forum_cli viblo get oKLnqawGJQO

# Comment (requires authenticated session)
python -m apps.forum_cli viblo comment oKLnqawGJQO "Nội dung bình luận"
```
