"""Local stdio MCP Server for redai-social-seo (works without Vercel)."""

from __future__ import annotations

import json
import sys

from api.index import handle_rpc


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        resp = handle_rpc(json.loads(line))
        if resp is None:
            continue
        sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
