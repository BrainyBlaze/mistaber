#!/usr/bin/env python3
"""Fetch Sefaria source evidence through the configured MCP server."""

from __future__ import annotations

import argparse
import asyncio
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml
from mcp import ClientSession
from mcp.client.sse import sse_client


SEFARIA_SSE_URL = "https://mcp.sefaria.org/sse"


def slugify_ref(reference: str) -> str:
    text = reference.lower().replace("'", "").replace("’", "")
    return re.sub(r"[^a-z0-9]+", "_", text).strip("_")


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


def request_log_entry(
    *,
    request_id: str,
    tool: str,
    requested_ref: str,
    payload: Any,
    output_file: Path,
    retrieved_at: str,
    language: str | None,
    error: str | None = None,
) -> dict[str, Any]:
    version = first_version(payload)
    normalized_ref = (
        payload.get("ref")
        if isinstance(payload, dict) and payload.get("ref")
        else requested_ref
    )
    return {
        "request_id": request_id,
        "mcp_server": "sefaria-texts",
        "mcp_tool": tool,
        "requested_ref": requested_ref,
        "normalized_ref": normalized_ref,
        "language": language,
        "version_title": version.get("versionTitle"),
        "version_language": version.get("languageFamilyName"),
        "retrieved_at": retrieved_at,
        "output_file": str(output_file),
        "error": error,
    }


def load_references(path: Path | None, inline_refs: list[str]) -> list[str]:
    refs = list(inline_refs)
    if path is None:
        return refs
    payload = yaml.safe_load(path.read_text(encoding="utf-8"))
    if isinstance(payload, list):
        refs.extend(str(ref) for ref in payload)
    elif isinstance(payload, dict):
        refs.extend(str(ref) for ref in payload.get("references", []))
    else:
        raise ValueError(f"Unsupported references file shape: {path}")
    return list(dict.fromkeys(ref.strip() for ref in refs if ref and ref.strip()))


def append_fetch_log(evidence_dir: Path, entries: list[dict[str, Any]]) -> None:
    if not entries:
        return
    log_path = evidence_dir / "source-fetch-log.yaml"
    log = yaml.safe_load(log_path.read_text(encoding="utf-8")) if log_path.exists() else {}
    log = log or {}
    log.setdefault("required_source_connector", "Sefaria MCP")
    log.setdefault("direct_http_used", False)
    log.setdefault("manual_transcription_used", False)
    log.setdefault("requests", [])
    log["requests"].extend(entries)
    integrity = log.setdefault("integrity", {})
    integrity.setdefault("all_sources_from_sefaria_mcp", True)
    integrity.setdefault("unresolved_version_notes", [])
    integrity.setdefault("unresolved_translation_notes", [])
    dump_yaml(log_path, log)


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
                requests.append(
                    request_log_entry(
                        request_id=request_id,
                        tool=tool,
                        requested_ref=args.get("reference") or args.get("name"),
                        payload=payload,
                        output_file=out_path,
                        retrieved_at=retrieved_at,
                        language=language,
                    )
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


async def fetch_reference_texts(
    *,
    evidence_dir: Path,
    references: list[str],
    source_group: str,
    language: str = "he",
) -> None:
    source_dir = evidence_dir / "sources" / source_group
    entries: list[dict[str, Any]] = []
    async with sse_client(SEFARIA_SSE_URL, timeout=20, sse_read_timeout=60) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            for reference in references:
                retrieved_at = utc_now()
                request_id = slugify_ref(reference)
                out_path = source_dir / f"{request_id}.json"
                args = {"reference": reference}
                error = None
                try:
                    result = await session.call_tool("get_text", args)
                    payload = content_to_json(result)
                except Exception as exc:
                    error = f"{type(exc).__name__}: {exc}"
                    payload = {"error": error, "ref": reference}
                write_json(
                    out_path,
                    {
                        "mcp_server": "sefaria-texts",
                        "mcp_url": SEFARIA_SSE_URL,
                        "mcp_tool": "get_text",
                        "request": args,
                        "retrieved_at": retrieved_at,
                        "payload": payload,
                    },
                )
                entries.append(
                    request_log_entry(
                        request_id=request_id,
                        tool="get_text",
                        requested_ref=reference,
                        payload=payload,
                        output_file=out_path,
                        retrieved_at=retrieved_at,
                        language=language,
                        error=error,
                    )
                )
    append_fetch_log(evidence_dir, entries)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--slice-id", required=True)
    parser.add_argument("--siman", type=int)
    parser.add_argument("--seif", type=int)
    parser.add_argument("--evidence-dir", required=True, type=Path)
    parser.add_argument("--reference", action="append", default=[])
    parser.add_argument("--references-file", type=Path)
    parser.add_argument("--source-group", choices=["linked", "upstream"], default="linked")
    parser.add_argument("--skip-root", action="store_true")
    args = parser.parse_args()

    async def run() -> None:
        refs = load_references(args.references_file, args.reference)
        if not args.skip_root:
            if args.siman is None or args.seif is None:
                parser.error("--siman and --seif are required unless --skip-root is set")
            await fetch_slice(args.slice_id, args.siman, args.seif, args.evidence_dir)
        if refs:
            await fetch_reference_texts(
                evidence_dir=args.evidence_dir,
                references=refs,
                source_group=args.source_group,
            )
        if args.skip_root and not refs:
            parser.error("--skip-root requires --reference or --references-file")

    asyncio.run(run())


if __name__ == "__main__":
    main()
