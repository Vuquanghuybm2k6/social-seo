# Tài liệu API các diễn đàn (từ `list các bài diễn đàn.docx`)

## MCP trên Vercel

Kết nối bằng Streamable HTTP tại `/mcp`. Dùng `GET /` để kiểm tra trạng thái.
Server trả JSON qua POST và trả HTTP 405 cho GET tại `/mcp` vì không mở luồng SSE.
MCP qua stdio dùng cùng 6 tool với HTTP.

Các ví dụ dưới đây là đối số của tool `forum_list_posts`.

| Mục đích | Đối số JSON |
|---|---|
| Liệt kê app | `{"mode":"list_apps"}` |
| Xem chức năng và tham số | `{"mode":"capabilities","app":"viblo"}` |
| Đọc danh sách bài viết | `{"app":"hackernews","page":1,"limit":5}` |

Các tool theo app có danh sách tên hợp lệ trong `inputSchema.properties.app.enum`.
Chế độ `capabilities` mô tả chức năng trong mã nguồn, không kiểm tra quyền của tài khoản.

Khi gọi `forum_create_post`, truyền `app`, `title`, `message` và thông tin đăng nhập theo yêu cầu của diễn đàn.
XenForo cần `target` là đường dẫn chuyên mục, Tinhte cần ID diễn đàn và Discourse nhận ID chuyên mục tùy chọn.
Hacker News và Viblo không cần `target`. Viblo nhận thêm `tags`, `category_id`, `locale` và `publish`.
Viblo mặc định xuất bản ngay. Đặt `publish` thành `false` để tạo bản nháp.

API cho phép sẵn `https://redai.vn` và các tên miền con HTTPS của `redai.vn` trên cổng 443.
Các yêu cầu cùng host hoặc không gửi Origin vẫn được chấp nhận.
Để cho phép thêm frontend khác, đặt biến môi trường `MCP_ALLOWED_ORIGINS` trên Vercel
thành danh sách origin cách nhau bằng dấu phẩy, ví dụ `https://app.example.com,http://localhost:3000`.
Không thêm đường dẫn hay dấu gạch chéo cuối. Triển khai lại sau khi đổi biến.

### Tra cứu lỗi MCP

Khi tool báo lỗi, đọc JSON trong `result.content[0].text`. Tìm `trace_id` trong Vercel Logs.
Nếu RedAI chỉ hiện `SKILL_EXECUTION_FAILED`, tìm `mcp_failure` theo giờ gọi, tên tool và app.
Mã theo dõi do MCP tạo riêng cho từng lần gọi, khác với `tool_call_id` của RedAI.
Log chẩn đoán bỏ qua tham số, URL, nội dung phản hồi, cookie và token.

| Trường | Ý nghĩa |
|---|---|
| `stage` | `validate` kiểm tra đối số, `prepare` chuẩn bị, `read` đọc, `comment` bình luận, `create` tạo bài, `publish` xuất bản |
| `effect: not_sent` | Chưa gửi thao tác ghi tới diễn đàn |
| `effect: unknown` | Kiểm tra bài và bình luận trên diễn đàn trước khi thử lại |
| `created: true` | Viblo đã trả mã bài, bước xuất bản chưa được xác nhận. Kiểm tra cả bản nháp và bài đã xuất bản |
| `AUTH_REQUIRED` | Thiếu phiên đăng nhập, bị chuyển sang trang đăng nhập hoặc nhận HTTP 401 |
| `ACCESS_DENIED` | Máy chủ từ chối với HTTP 403. Mã này không xác định lý do cụ thể |
| `FORM_TOKEN_MISSING` | Không tìm thấy thông tin xác thực biểu mẫu. Có thể do phiên hoặc giao diện thay đổi |
| `UNCONFIRMED_RESPONSE` | Phản hồi không đủ để xác nhận kết quả |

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
