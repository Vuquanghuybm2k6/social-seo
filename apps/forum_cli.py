"""Unified CLI dispatcher for all forum apps."""

from __future__ import annotations

import sys

from apps.cli_base import run_app_cli
from apps.common import print_json
from apps.link_manager import ContentLinkManager, ContentRegistry, ContentSuggester, LinkMonitor
from apps.congdongai import CongDongAIClient
from apps.daynhauhoc.client import DayNhauHocClient
from apps.devto.client import DevToClient
from apps.hackernews.client import HackerNewsClient
from apps.huggingface import HuggingFaceClient
from apps.langchain import LangChainClient
from apps.n8n import N8nClient
from apps.openai_community import OpenAICommunityClient
from apps.techpowerup.client import TechPowerUpClient
from apps.tinhte.client import TinhteClient
from apps.vibecode import VibeCodeClient
from apps.viblo.client import VibloClient
from apps.vnzoom.client import VnZoomClient
from apps.voz.client import VozClient

APPS = {
    "voz": VozClient,
    "tinhte": TinhteClient,
    "vnzoom": VnZoomClient,
    "viblo": VibloClient,
    "daynhauhoc": DayNhauHocClient,
    "techpowerup": TechPowerUpClient,
    "devto": DevToClient,
    "hackernews": HackerNewsClient,
    "huggingface": HuggingFaceClient,
    "openai_community": OpenAICommunityClient,
    "n8n": N8nClient,
    "langchain": LangChainClient,
    "congdongai": CongDongAIClient,
    "vibecode": VibeCodeClient,
    "shopify": ShopifyClient,
    "cartalk": CarTalkClient,
    "patientinfo": PatientInfoClient,
    "hungryonion": HungryOnionClient,
    "haibanh": HaiBanhClient,
    "dembuon": DemBuonClient,
}


def _run_management(cmd: str, argv: list[str]) -> int:
    import argparse

    if cmd == "registry":
        p = argparse.ArgumentParser(prog="forum_cli registry")
        sub = p.add_subparsers(dest="sub", required=True)
        pl = sub.add_parser("list")
        pl.add_argument("--platform", default=None)
        pl.add_argument("--type", dest="ctype", default=None)
        pl.add_argument("--topic", default=None)
        pg = sub.add_parser("get")
        pg.add_argument("id", type=int)
        args = p.parse_args(argv)
        reg = ContentRegistry()
        if args.sub == "list":
            print_json(reg.list_contents(platform=args.platform, content_type=args.ctype, topic=args.topic))
        else:
            print_json(reg.get_content(args.id))
        return 0

    if cmd == "links":
        p = argparse.ArgumentParser(prog="forum_cli links")
        sub = p.add_subparsers(dest="sub", required=True)
        sub.add_parser("list")
        pp = sub.add_parser("paths")
        pp.add_argument("website")
        args = p.parse_args(argv)
        mgr = ContentLinkManager()
        print_json(mgr.query_links() if args.sub == "list" else mgr.get_tier_paths(args.website))
        return 0

    if cmd == "suggest":
        p = argparse.ArgumentParser(prog="forum_cli suggest")
        p.add_argument("text")
        p.add_argument("--topic", default="")
        p.add_argument("--platform", default=None)
        p.add_argument("--limit", type=int, default=5)
        args = p.parse_args(argv)
        print_json(ContentSuggester().suggest(args.text, topic=args.topic, platform=args.platform, limit=args.limit))
        return 0

    if cmd == "monitor":
        p = argparse.ArgumentParser(prog="forum_cli monitor")
        p.add_argument("link_id", type=int)
        args = p.parse_args(argv)
        print_json(LinkMonitor().verify_link(args.link_id))
        return 0
    return 2


def main() -> int:
    if len(sys.argv) >= 2 and sys.argv[1] in ("registry", "links", "suggest", "monitor"):
        return _run_management(sys.argv[1], sys.argv[2:])
    if len(sys.argv) < 2 or sys.argv[1] not in APPS:
        print(f"Usage: python -m apps.forum_cli <{'|'.join(APPS)}|registry|links|suggest|monitor> ...")
        return 2
    app_name = sys.argv[1]
    return run_app_cli(APPS[app_name], sys.argv[2:])


if __name__ == "__main__":
    sys.exit(main())
