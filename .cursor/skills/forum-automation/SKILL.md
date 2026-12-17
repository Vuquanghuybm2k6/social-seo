---
name: forum-automation
description: >-
  Automate listing posts, reading threads/comments, and posting replies across
  Vietnamese tech forums (VOZ, Tinh tế, VN-Zoom, Viblo, Dạy Nhau Học) using
  packaged per-app Python CLIs. Use when the user asks to scrape, list, read,
  or comment on voz.vn, tinhte.vn, vn-z.vn, viblo.asia, or daynhauhoc.com.
disable-model-invocation: true
---

# Forum Automation Skill

## Documentation (`docs/`)

- [01-cli-and-apps.md](docs/01-cli-and-apps.md): Hướng dẫn chi tiết cách dùng CLI, nạp cookie phiên, ví dụ cho từng nền tảng và xử lý lỗi (`403`, `422`, `enqueued`).
- [02-tiered-backlink-and-cross-linking.md](docs/02-tiered-backlink-and-cross-linking.md): Hướng dẫn đầy đủ quy trình Tiered Backlink (Tier 1 & Tier 2), Cross-Posting, Cross-Commenting, `suggest`, `--preview`, `registry`, `links`, `monitor`.
- [03-python-api-reference.md](docs/03-python-api-reference.md): Tài liệu import và gọi trực tiếp các class Python.

## Content Quality & Context Rules (Mandatory)

Before running `post` or `comment` on any forum, you MUST follow these rules:

1. **Pick AI/Automation-relevant threads first (`list` + `get`)**: Do NOT blindly comment on the first random thread (e.g., music, cooking, unrelated support). Scan `list` results to find a thread whose topic genuinely relates to AI, automation, workflows, productivity, or software—or create a new thread in the appropriate category.
2. **Read context first (`get`)**: Always run `get` on the target thread/post to read the title, body, and existing comments before writing. Your comment must directly address the post's specific points or the user comment you are replying to.
3. **Weave the target link (`https://redai.vn` or Tier 1 URL) naturally**: Include the link as a genuinely helpful reference tied to the discussion, never as a generic copy-paste template. On strict Discourse sites with `trust_level_0`, prefer Tier 2 cross-links or build 1-2 non-link replies first to avoid automated spam flags.
4. **Match the platform's topic & language (`list`)**: Match the forum's language (Vietnamese vs. English), tone, and category/node (`--target`).
5. **Preview before publishing**: Use `suggest` and `--preview` to verify the final text and references before publishing.

Each supported forum is packaged as an independent Python app under `apps/`:

| App | Domain | Platform | Module |
|-----|--------|----------|--------|
| \blender\ | \https://blenderartists.org\ | DiscourseClient | \pps/blender/\ |
| \bubble\ | \https://forum.bubble.io\ | DiscourseClient | \pps/bubble/\ |
| \cardano\ | \https://forum.cardano.org\ | DiscourseClient | \pps/cardano/\ |
| \cartalk\ | \https://community.cartalk.com\ | DiscourseClient | \pps/cartalk/\ |
| \daynhauhoc\ | \https://daynhauhoc.com\ | BaseForumClient | \pps/daynhauhoc/\ |
| \dembuon\ | \https://dembuon.vn\ | XenForoClient | \pps/dembuon/\ |
| \docker\ | \https://forums.docker.com\ | DiscourseClient | \pps/docker/\ |
| \elastic\ | \https://discuss.elastic.co\ | DiscourseClient | \pps/elastic/\ |
| \elektronauts\ | \https://www.elektronauts.com\ | DiscourseClient | \pps/elektronauts/\ |
| \endeavouros\ | \https://forum.endeavouros.com\ | DiscourseClient | \pps/endeavouros/\ |
| \ethereum\ | \https://ethereum-magicians.org\ | DiscourseClient | \pps/ethereum/\ |
| \fedora\ | \https://discussion.fedoraproject.org\ | DiscourseClient | \pps/fedora/\ |
| \glide\ | \https://community.glideapps.com\ | DiscourseClient | \pps/glide/\ |
| \gnome\ | \https://discourse.gnome.org\ | DiscourseClient | \pps/gnome/\ |
| \godot\ | \https://forum.godotengine.org\ | DiscourseClient | \pps/godot/\ |
| \grafana\ | \https://community.grafana.com\ | DiscourseClient | \pps/grafana/\ |
| \hackernews\ | \https://news.ycombinator.com\ | BaseForumClient | \pps/hackernews/\ |
| \huggingface\ | \https://discuss.huggingface.co\ | DiscourseClient | \pps/huggingface/\ |
| \hungryonion\ | \https://www.hungryonion.org\ | DiscourseClient | \pps/hungryonion/\ |
| \intervals\ | \https://forum.intervals.icu\ | DiscourseClient | \pps/intervals/\ |
| \julia_lang\ | \https://discourse.julialang.org\ | DiscourseClient | \pps/julia_lang/\ |
| \jupyter\ | \https://discourse.jupyter.org\ | DiscourseClient | \pps/jupyter/\ |
| \kubernetes\ | \https://discuss.kubernetes.io\ | DiscourseClient | \pps/kubernetes/\ |
| \langchain\ | \https://forum.langchain.com\ | DiscourseClient | \pps/langchain/\ |
| \letsencrypt\ | \https://community.letsencrypt.org\ | DiscourseClient | \pps/letsencrypt/\ |
| \logseq\ | \https://discuss.logseq.com\ | DiscourseClient | \pps/logseq/\ |
| \manjaro\ | \https://forum.manjaro.org\ | DiscourseClient | \pps/manjaro/\ |
| \monzo\ | \https://community.monzo.com\ | DiscourseClient | \pps/monzo/\ |
| \mozilla\ | \https://discourse.mozilla.org\ | DiscourseClient | \pps/mozilla/\ |
| \n8n\ | \https://community.n8n.io\ | DiscourseClient | \pps/n8n/\ |
| \nextcloud\ | \https://help.nextcloud.com\ | DiscourseClient | \pps/nextcloud/\ |
| \nixos\ | \https://discourse.nixos.org\ | DiscourseClient | \pps/nixos/\ |
| \obsidian\ | \https://forum.obsidian.md\ | DiscourseClient | \pps/obsidian/\ |
| \openai_community\ | \https://community.openai.com\ | DiscourseClient | \pps/openai_community/\ |
| \patientinfo\ | \https://community.patient.info\ | DiscourseClient | \pps/patientinfo/\ |
| \postman\ | \https://community.postman.com\ | DiscourseClient | \pps/postman/\ |
| \python_org\ | \https://discuss.python.org\ | DiscourseClient | \pps/python_org/\ |
| \rust_lang\ | \https://users.rust-lang.org\ | DiscourseClient | \pps/rust_lang/\ |
| \shopify\ | \https://community.shopify.com\ | DiscourseClient | \pps/shopify/\ |
| \smokingmeat\ | \https://www.smokingmeatforums.com\ | XenForoClient | \pps/smokingmeat/\ |
| \swapd\ | \https://swapd.co\ | DiscourseClient | \pps/swapd/\ |
| \swift_org\ | \https://forums.swift.org\ | DiscourseClient | \pps/swift_org/\ |
| \tinhte\ | \https://tinhte.vn\ | BaseForumClient | \pps/tinhte/\ |
| \ubuntu\ | \https://discourse.ubuntu.com\ | DiscourseClient | \pps/ubuntu/\ |
| \unity\ | \https://discussions.unity.com\ | DiscourseClient | \pps/unity/\ |
| \vibecode\ | \https://diendanvibecode.com\ | XenForoClient | \pps/vibecode/\ |
| \viblo\ | \https://viblo.asia\ | BaseForumClient | \pps/viblo/\ |
| \vnzoom\ | \https://vn-z.vn\ | XenForoClient | \pps/vnzoom/\ |
| \voz\ | \https://voz.vn\ | XenForoClient | \pps/voz/\ |
| \zig\ | \https://ziggit.dev\ | DiscourseClient | \pps/zig/\ |
| \zwift\ | \https://forums.zwift.com\ | DiscourseClient | \pps/zwift/\ |

## Unified CLI Usage

Run any app via `python -m apps.forum_cli <app> <action> [options]` or directly via `python -m apps.<app>.cli <action>`:

```powershell
# 1. Login and save session cookies to sessions/<app>_cookies.json
python -m apps.forum_cli <app> login --username "<user>" --password "<pass>"

# 2. List recent posts/threads
python -m apps.forum_cli <app> list --page 1 --limit 10

# 3. Read a post/thread and its comments
python -m apps.forum_cli <app> get "<id_or_slug_or_url>"

# 4. Post a comment/reply (requires valid session cookies)
python -m apps.forum_cli <app> comment "<id_or_slug_or_url>" "<message>"

# 5. Create a new post/thread (requires valid session cookies & posting permission)
python -m apps.forum_cli viblo post "<title>" "<message>" --tags "AI"
python -m apps.forum_cli tinhte post "<title>" "<message>" --target <forum_id>
python -m apps.forum_cli vnzoom post "<title>" "<message>" --target "/forums/<node>/"
python -m apps.forum_cli daynhauhoc post "<title>" "<message>" --target <category_id>

# 6. Tiered Backlink, Cross-Posting & Cross-Commenting
python -m apps.forum_cli suggest "<draft_text>" --topic "AI"
python -m apps.forum_cli vibecode post "<title>" "<message>" --target "/forums/ban-tin-cong-nghe.2/" --ref-ids "1,2" --website "https://redai.vn" --topic "AI" --preview
python -m apps.forum_cli vibecode comment "<thread_url>" "<message>" --ref-ids "1" --save-registry
python -m apps.forum_cli registry list
python -m apps.forum_cli links paths "redai.vn"
python -m apps.forum_cli monitor <link_id>
```

You can also set `FORUM_USERNAME` and `FORUM_PASSWORD` environment variables instead of passing `--username` and `--password`, or pass `--cookies path/to/cookies.json`.

## App-Specific Auth Notes

- **tinhte**, **vnzoom**, **viblo**: Direct `login` command works via HTTP and saves cookies to `sessions/<app>_cookies.json`.
- **voz**: Public `list` and `get` work directly. `POST /login/login` may return HTTP 403 from Cloudflare/WAF in non-browser HTTP clients; export browser cookies to `sessions/voz_cookies.json` and pass `--cookies` when commenting.
- **daynhauhoc**: Uses Discourse `/session` login and `/posts.json` for commenting. Ensure valid Discourse credentials or `sessions/daynhauhoc_cookies.json` before calling `comment`.
