# Tài liệu API các diễn đàn (từ `list các bài diễn đàn.docx`)

## 1. Nhóm đã đóng gói thành app trong `apps/`

| App | Domain | Nền tảng / API | Tài liệu / Endpoint chính |
|-----|--------|----------------|---------------------------|
| `voz` | `voz.vn` | XenForo 2.3 | `GET /whats-new/posts/`, `GET /t/{slug}.{id}/`, `POST /t/{slug}.{id}/add-reply` |
| `tinhte` | `tinhte.vn` | XenForo + `appforo` | `GET /appforo/index.php?threads/recent`, `GET /appforo/index.php?posts&thread_id={id}`, `POST /threads/{id}/add-reply` |
| `vnzoom` | `vn-z.vn` | XenForo 2 | `GET /whats-new/posts/`, `GET /threads/{slug}.{id}/`, `POST /threads/{slug}.{id}/add-reply` |
| `viblo` | `viblo.asia` | Laravel + `api.viblo.asia` | `GET https://api.viblo.asia/posts`, `POST /api/posts/{slug}/comments` (`comment_contents`), `POST /api/new-post` |
| `daynhauhoc` | `daynhauhoc.com` | Discourse API | `GET /latest.json`, `GET /t/{id}.json`, `POST /posts.json` (`https://docs.discourse.org/`) |
| `techpowerup` | `techpowerup.com/forums` | XenForo 2 (custom HTML) | `GET /whats-new/posts/`, `POST /login/login`, `POST /threads/{slug}.{id}/add-reply` |
| `devto` | `dev.to` | Forem REST API | `GET /api/articles`, `GET /api/comments?a_id={id}`, `POST /api/articles` (`https://developers.forem.com/api`) |
| `hackernews` | `news.ycombinator.com` | Firebase API + Web Form | `GET https://hacker-news.firebaseio.com/v0/newstories.json`, `GET /v0/item/{id}.json`, `POST /comment`, `POST /r` |

---

## 2. Nhóm còn lại (truy cập được `HTTP 200`, chưa đóng gói app riêng)

### A. 4 diễn đàn dùng chuẩn **Discourse API** (tài liệu: `https://docs.discourse.org/`)
Áp dụng giống nhau cho:
- **Hugging Face Forums** (`https://discuss.huggingface.co/`)
- **OpenAI Community** (`https://community.openai.com/`)
- **n8n Community** (`https://community.n8n.io/`)
- **LangChain Forum** (`https://forum.langchain.com/`)

Endpoints chuẩn:
- **Danh sách bài viết mới**: `GET /latest.json`
- **Chi tiết topic & bình luận**: `GET /t/{topic_id}.json`
- **Đăng bài / Bình luận**: `POST /posts.json` *(cần đăng nhập SSO/OAuth hoặc `Api-Key` + `Api-Username`)*

### B. 4 trang không có tài liệu API công khai riêng
- **Cộng đồng AI Việt Nam** (`https://congdongai.vn/forums/`): Giao diện web diễn đàn (XenForo/web), không công bố API docs riêng.
- **Diễn đàn Vibe Code** (`https://diendanvibecode.com/`): Giao diện web diễn đàn, không công bố API docs riêng.
- **My Digital Life** (`https://forums.mydigitallife.net/`): XenForo 2 (có `CF-Challenge`), không mở API docs công khai.
- **Indie Hackers** (`https://www.indiehackers.com/`): Web app (có `CF-Challenge`), không mở API docs công khai.
