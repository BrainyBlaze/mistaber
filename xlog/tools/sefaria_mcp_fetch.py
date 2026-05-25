#!/usr/bin/env python3
"""Fetch Sefaria source evidence through the configured MCP server."""

from __future__ import annotations

import argparse
import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml
from mcp import ClientSession
from mcp.client.sse import sse_client


SEFARIA_SSE_URL = "https://mcp.sefaria.org/sse"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def content_to_json(result: Any) -> Any:
    chunks: list[Any] = []
    for item in result.content:
        text = getattr(item, "text", None)
        if text is None:
            chunks.append({"repr": repr(item)})
            continue
        try:
            chunks.append(json.loads(text))
        except json.JSONDecodeError:
            chunks.append(text)
    if len(chunks) == 1:
        return chunks[0]
    return chunks


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


def dump_yaml(path: Path, payload: Any) -> None:
    path.write_text(
        yaml.safe_dump(payload, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )


def first_version(payload: Any) -> dict[str, Any]:
    versions = payload.get("versions") if isinstance(payload, dict) else None
    if isinstance(versions, list) and versions:
        version = versions[0]
        if isinstance(version, dict):
            return version
    return {}


async def fetch_slice(slice_id: str, siman: int, seif: int, evidence_dir: Path) -> None:
    generated_at = utc_now()
    requested_ref = f"Shulchan Arukh, Yoreh Deah {siman}:{seif}"
    siman_ref = f"Shulchan Arukh, Yoreh Deah {siman}"
    canonical_ref = f"Shulchan Arukh, Yoreh De'ah {siman}:{seif}"
    sources_dir = evidence_dir / "sources"
    requests: list[dict[str, Any]] = []

    calls: list[tuple[str, str, dict[str, Any], str, str]] = [
        (
            "ref-clarify",
            "clarify_name_argument",
            {"name": requested_ref, "limit": 5},
            "ref-clarify.json",
            "both",
        ),
        (
            "siman-text",
            "get_text",
            {"reference": siman_ref},
            "siman-text.json",
            "he",
        ),
        (
            "seif-text",
            "get_text",
            {"reference": requested_ref},
            "seif-text.json",
            "he",
        ),
        (
            "seif-translations",
            "get_english_translations",
            {"reference": requested_ref},
            "seif-translations.json",
            "en",
        ),
        (
            "seif-links",
            "get_links_between_texts",
            {"reference": requested_ref, "with_text": "0"},
            "seif-links.json",
            "both",
        ),
    ]

    async with sse_client(SEFARIA_SSE_URL, timeout=20, sse_read_timeout=60) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            for request_id, tool, args, filename, language in calls:
                retrieved_at = utc_now()
                result = await session.call_tool(tool, args)
                payload = content_to_json(result)
                out_path = sources_dir / filename
                write_json(
                    out_path,
                    {
                        "mcp_server": "sefaria-texts",
                        "mcp_url": SEFARIA_SSE_URL,
                        "mcp_tool": tool,
                        "request": args,
                        "retrieved_at": retrieved_at,
                        "payload": payload,
                    },
                )
                version = first_version(payload)
                normalized_ref = (
                    payload.get("ref")
                    if isinstance(payload, dict) and payload.get("ref")
                    else canonical_ref
                )
                requests.append(
                    {
                        "request_id": request_id,
                        "mcp_server": "sefaria-texts",
                        "mcp_tool": tool,
                        "requested_ref": args.get("reference") or args.get("name"),
                        "normalized_ref": normalized_ref,
                        "language": language,
                        "version_title": version.get("versionTitle"),
                        "version_language": version.get("languageFamilyName"),
                        "retrieved_at": retrieved_at,
                        "output_file": str(out_path),
                    }
                )

    source_log = {
        "slice_id": slice_id,
        "generated_at": generated_at,
        "required_source_connector": "Sefaria MCP",
        "direct_http_used": False,
        "manual_transcription_used": False,
        "requests": requests,
        "source_refs": [
            {
                "ref_id": f"ref_yd_{siman}_{seif}",
                "sefaria_ref": canonical_ref,
                "display_ref": f"Yoreh Deah {siman}:{seif}",
                "text_artifact": str(sources_dir / "seif-text.json"),
                "used_for_claims": [],
            }
        ],
        "integrity": {
            "all_sources_from_sefaria_mcp": True,
            "unresolved_version_notes": [],
            "unresolved_translation_notes": [],
        },
    }
    dump_yaml(evidence_dir / "source-fetch-log.yaml", source_log)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--slice-id", required=True)
    parser.add_argument("--siman", required=True, type=int)
    parser.add_argument("--seif", required=True, type=int)
    parser.add_argument("--evidence-dir", required=True, type=Path)
    args = parser.parse_args()
    asyncio.run(fetch_slice(args.slice_id, args.siman, args.seif, args.evidence_dir))


if __name__ == "__main__":
    main()
