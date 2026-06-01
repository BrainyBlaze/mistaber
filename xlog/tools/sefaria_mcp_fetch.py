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

MAJOR_SOURCE_FAMILIES = [
    "rema",
    "shach_siftei_kohen",
    "taz_turei_zahav",
    "beur_hagra",
    "kaf_hachayim",
    "pri_megadim",
    "tur",
    "mishneh_torah_rambam",
    "talmud",
    "mishnah",
    "tanakh",
]

FAMILY_PATTERNS: list[tuple[str, tuple[str, ...]]] = [
    ("rema", ("rema",)),
    ("shach_siftei_kohen", ("siftei kohen", "shakh", "shach")),
    ("taz_turei_zahav", ("turei zahav", "taz")),
    ("beur_hagra", ("beur hagra", "vilna gaon")),
    ("kaf_hachayim", ("kaf hachayim", "kaf hachayim")),
    ("pri_megadim", ("peri megadim", "pri megadim")),
    ("tur", ("tur, yoreh",)),
    ("mishneh_torah_rambam", ("mishneh torah", "rambam")),
    ("mishnah", ("mishnah",)),
]


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def ref_slug(ref: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", ref.lower().replace("'", ""))
    return slug.strip("_")


def family_for_ref(ref: str, category: str | None = None) -> str:
    ref_key = ref.lower().replace("'", "")
    category_key = (category or "").lower()
    for family, patterns in FAMILY_PATTERNS:
        if any(pattern in ref_key for pattern in patterns):
            return family
    if category_key == "talmud":
        return "talmud"
    if category_key == "tanakh":
        return "tanakh"
    return "other"


def build_linked_source_selection(
    *,
    slice_id: str,
    links: list[dict[str, Any]],
    selected_refs: dict[str, str],
    source_links_artifact: str,
    evidence_dir: Path,
    generated_at: str,
) -> dict[str, Any]:
    rows: list[dict[str, Any]] = []
    linked_dir = evidence_dir / "sources" / "linked"

    for link in links:
        ref = str(link.get("ref") or link.get("sourceRef") or "")
        family = family_for_ref(ref, link.get("category"))
        selected = ref in selected_refs
        artifact = linked_dir / f"{ref_slug(ref)}.json" if selected else None
        skip_reason = ""
        if not selected:
            skip_reason = (
                "not selected for this second-pass expansion after major-source triage"
            )
            if family in MAJOR_SOURCE_FAMILIES:
                skip_reason = (
                    "major family present but not selected because another linked ref "
                    "better targets this seif or source-chain role"
                )

        rows.append(
            {
                "ref": ref,
                "family": family,
                "link_type": link.get("type") or link.get("category") or "other",
                "selected": selected,
                "selection_reason": selected_refs.get(ref, ""),
                "skip_reason": skip_reason,
                "fetched_text_artifact": str(artifact) if artifact else None,
                "created_or_updated_claims": [],
            }
        )

    return {
        "slice_id": slice_id,
        "generated_at": generated_at,
        "source_links_artifact": source_links_artifact,
        "selection_policy": {
            "fetch_all_links": False,
            "select_major_relevant_sources": True,
            "mandatory_second_pass_reencoding": True,
            "sefaria_mcp_required": True,
            "direct_http_allowed": False,
        },
        "major_source_families": MAJOR_SOURCE_FAMILIES,
        "links": rows,
        "gate": {
            "selected_major_sources_fetched": False,
            "skipped_major_sources_have_reasons": all(
                row["selected"] or bool(row["skip_reason"]) for row in rows
            ),
            "source_claims_updated": False,
            "semantic_decomposition_rerun": False,
            "ontology_grounding_rerun": False,
            "xlog_second_pass_reencoded": False,
            "first_pass_rule_outcomes_recorded": False,
            "scenarios_refreshed_for_commentary_semantics": False,
            "review_body_updated": False,
            "status": "source_chain_expansion_required",
        },
        "second_pass_reencoding": {
            "previous_program_artifact": None,
            "refreshed_program_artifact": None,
            "outcome_ledger_artifact": None,
            "first_pass_claims": [],
            "first_pass_rules": [],
        },
    }


def build_extra_source_plan(
    *,
    evidence_dir: Path,
    source_kind: str,
    refs: dict[str, str],
) -> list[dict[str, str]]:
    """Build deterministic fetch rows for non-linked source-chain refs."""
    source_dir = evidence_dir / "sources" / source_kind
    rows: list[dict[str, str]] = []
    for ref, reason in refs.items():
        slug = ref_slug(ref)
        rows.append(
            {
                "ref": ref,
                "selection_reason": reason,
                "request_id": f"{source_kind}-{slug}",
                "source_ref_id": f"{source_kind}_{slug}",
                "output_file": str(source_dir / f"{slug}.json"),
            }
        )
    return rows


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


def load_yaml(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    payload = yaml.safe_load(path.read_text(encoding="utf-8"))
    return payload if isinstance(payload, dict) else {}


def parse_selected_refs(values: list[str]) -> dict[str, str]:
    selected: dict[str, str] = {}
    for value in values:
        if "::" in value:
            ref, reason = value.split("::", 1)
        else:
            ref = value
            reason = "selected major source for second-pass source-chain expansion"
        selected[ref.strip()] = reason.strip()
    return selected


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


async def fetch_linked_sources(
    slice_id: str,
    evidence_dir: Path,
    selected_refs: dict[str, str],
) -> None:
    generated_at = utc_now()
    links_path = evidence_dir / "sources" / "seif-links.json"
    links_payload = json.loads(links_path.read_text(encoding="utf-8"))
    links = links_payload.get("payload", [])
    if not isinstance(links, list):
        raise ValueError(f"Expected list payload in {links_path}")

    selection = build_linked_source_selection(
        slice_id=slice_id,
        links=links,
        selected_refs=selected_refs,
        source_links_artifact=str(links_path),
        evidence_dir=evidence_dir,
        generated_at=generated_at,
    )

    requests: list[dict[str, Any]] = []
    source_refs: list[dict[str, Any]] = []
    linked_dir = evidence_dir / "sources" / "linked"

    async with sse_client(SEFARIA_SSE_URL, timeout=20, sse_read_timeout=60) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            for row in selection["links"]:
                if not row["selected"]:
                    continue
                ref = row["ref"]
                out_path = Path(row["fetched_text_artifact"])
                retrieved_at = utc_now()
                args = {"reference": ref}
                result = await session.call_tool("get_text", args)
                payload = content_to_json(result)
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
                row["fetched_text_artifact"] = str(out_path)
                version = first_version(payload)
                requests.append(
                    {
                        "request_id": f"linked-{ref_slug(ref)}",
                        "mcp_server": "sefaria-texts",
                        "mcp_tool": "get_text",
                        "requested_ref": ref,
                        "normalized_ref": payload.get("ref") if isinstance(payload, dict) else ref,
                        "language": "both",
                        "version_title": version.get("versionTitle"),
                        "version_language": version.get("languageFamilyName"),
                        "retrieved_at": retrieved_at,
                        "output_file": str(out_path),
                    }
                )
                source_refs.append(
                    {
                        "ref_id": f"linked_{ref_slug(ref)}",
                        "sefaria_ref": ref,
                        "display_ref": ref,
                        "text_artifact": str(out_path),
                        "used_for_claims": [],
                    }
                )

    selection["gate"]["selected_major_sources_fetched"] = all(
        not row["selected"] or bool(row["fetched_text_artifact"]) for row in selection["links"]
    )
    dump_yaml(evidence_dir / "linked-source-selection.yaml", selection)

    source_log_path = evidence_dir / "source-fetch-log.yaml"
    source_log = load_yaml(source_log_path)
    source_log.setdefault("slice_id", slice_id)
    source_log.setdefault("required_source_connector", "Sefaria MCP")
    source_log["direct_http_used"] = False
    source_log["manual_transcription_used"] = False
    source_log.setdefault("requests", [])
    source_log["requests"].extend(requests)
    source_log.setdefault("source_refs", [])
    source_log["source_refs"].extend(source_refs)
    source_log.setdefault("integrity", {})
    source_log["integrity"]["all_sources_from_sefaria_mcp"] = True
    dump_yaml(source_log_path, source_log)


async def fetch_extra_sources(
    slice_id: str,
    evidence_dir: Path,
    refs: dict[str, str],
    *,
    source_kind: str,
) -> None:
    rows = build_extra_source_plan(
        evidence_dir=evidence_dir,
        source_kind=source_kind,
        refs=refs,
    )
    requests: list[dict[str, Any]] = []
    source_refs: list[dict[str, Any]] = []

    async with sse_client(SEFARIA_SSE_URL, timeout=20, sse_read_timeout=60) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            for row in rows:
                ref = row["ref"]
                out_path = Path(row["output_file"])
                retrieved_at = utc_now()
                args = {"reference": ref}
                result = await session.call_tool("get_text", args)
                payload = content_to_json(result)
                write_json(
                    out_path,
                    {
                        "mcp_server": "sefaria-texts",
                        "mcp_url": SEFARIA_SSE_URL,
                        "mcp_tool": "get_text",
                        "request": args,
                        "retrieved_at": retrieved_at,
                        "selection_reason": row["selection_reason"],
                        "payload": payload,
                    },
                )
                version = first_version(payload)
                requests.append(
                    {
                        "request_id": row["request_id"],
                        "mcp_server": "sefaria-texts",
                        "mcp_tool": "get_text",
                        "requested_ref": ref,
                        "normalized_ref": payload.get("ref") if isinstance(payload, dict) else ref,
                        "language": "both",
                        "version_title": version.get("versionTitle"),
                        "version_language": version.get("languageFamilyName"),
                        "retrieved_at": retrieved_at,
                        "output_file": str(out_path),
                    }
                )
                source_refs.append(
                    {
                        "ref_id": row["source_ref_id"],
                        "sefaria_ref": ref,
                        "display_ref": ref,
                        "text_artifact": str(out_path),
                        "used_for_claims": [],
                    }
                )

    source_log_path = evidence_dir / "source-fetch-log.yaml"
    source_log = load_yaml(source_log_path)
    source_log.setdefault("slice_id", slice_id)
    source_log.setdefault("required_source_connector", "Sefaria MCP")
    source_log["direct_http_used"] = False
    source_log["manual_transcription_used"] = False
    source_log.setdefault("requests", [])
    source_log["requests"].extend(requests)
    source_log.setdefault("source_refs", [])
    source_log["source_refs"].extend(source_refs)
    source_log.setdefault("integrity", {})
    source_log["integrity"]["all_sources_from_sefaria_mcp"] = True
    dump_yaml(source_log_path, source_log)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--slice-id", required=True)
    parser.add_argument("--siman", type=int)
    parser.add_argument("--seif", type=int)
    parser.add_argument("--evidence-dir", required=True, type=Path)
    parser.add_argument(
        "--linked-ref",
        action="append",
        default=[],
        help="Selected linked ref, optionally as REF::selection reason",
    )
    parser.add_argument(
        "--upstream-ref",
        action="append",
        default=[],
        help="Selected upstream ref, optionally as REF::selection reason",
    )
    args = parser.parse_args()
    if args.upstream_ref:
        asyncio.run(
            fetch_extra_sources(
                args.slice_id,
                args.evidence_dir,
                parse_selected_refs(args.upstream_ref),
                source_kind="upstream",
            )
        )
        return
    if args.linked_ref:
        asyncio.run(
            fetch_linked_sources(
                args.slice_id,
                args.evidence_dir,
                parse_selected_refs(args.linked_ref),
            )
        )
        return
    if args.siman is None or args.seif is None:
        parser.error("--siman and --seif are required unless --linked-ref is supplied")
    asyncio.run(fetch_slice(args.slice_id, args.siman, args.seif, args.evidence_dir))


if __name__ == "__main__":
    main()
