import importlib.util
from pathlib import Path

import yaml


MODULE_PATH = Path(__file__).resolve().parents[2] / "xlog" / "tools" / "sefaria_mcp_fetch.py"
SPEC = importlib.util.spec_from_file_location("sefaria_mcp_fetch", MODULE_PATH)
sefaria_mcp_fetch = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(sefaria_mcp_fetch)


def test_slugify_ref_matches_source_artifact_convention() -> None:
    assert (
        sefaria_mcp_fetch.slugify_ref("Ba'er Hetev on Shulchan Arukh, Yoreh De'ah 100:3")
        == "baer_hetev_on_shulchan_arukh_yoreh_deah_100_3"
    )
    assert (
        sefaria_mcp_fetch.slugify_ref(
            "Peri Megadim on Yoreh De'ah, Mishbezot Zahav 100:4:1"
        )
        == "peri_megadim_on_yoreh_deah_mishbezot_zahav_100_4_1"
    )


def test_request_log_entry_uses_payload_ref_and_version() -> None:
    entry = sefaria_mcp_fetch.request_log_entry(
        request_id="chullin_99b_11",
        tool="get_text",
        requested_ref="Chullin 99b:11",
        payload={
            "ref": "Chullin 99b:11",
            "versions": [
                {
                    "languageFamilyName": "hebrew",
                    "versionTitle": "William Davidson Edition - Aramaic",
                }
            ],
        },
        output_file=Path("xlog/evidence/sources/upstream/chullin_99b_11.json"),
        retrieved_at="2026-06-03T00:00:00+00:00",
        language="he",
    )

    assert entry == {
        "request_id": "chullin_99b_11",
        "mcp_server": "sefaria-texts",
        "mcp_tool": "get_text",
        "requested_ref": "Chullin 99b:11",
        "normalized_ref": "Chullin 99b:11",
        "language": "he",
        "version_title": "William Davidson Edition - Aramaic",
        "version_language": "hebrew",
        "retrieved_at": "2026-06-03T00:00:00+00:00",
        "output_file": "xlog/evidence/sources/upstream/chullin_99b_11.json",
        "error": None,
    }


def test_append_fetch_log_preserves_existing_requests(tmp_path: Path) -> None:
    evidence_dir = tmp_path / "evidence"
    evidence_dir.mkdir()
    log_path = evidence_dir / "source-fetch-log.yaml"
    log_path.write_text(
        yaml.safe_dump(
            {
                "slice_id": "smicha86_u05_s100_seif_2",
                "requests": [{"request_id": "seif-text"}],
            }
        ),
        encoding="utf-8",
    )

    sefaria_mcp_fetch.append_fetch_log(
        evidence_dir,
        [{"request_id": "baer_hetev_on_shulchan_arukh_yoreh_deah_100_3"}],
    )

    updated = yaml.safe_load(log_path.read_text(encoding="utf-8"))
    assert [entry["request_id"] for entry in updated["requests"]] == [
        "seif-text",
        "baer_hetev_on_shulchan_arukh_yoreh_deah_100_3",
    ]
    assert updated["required_source_connector"] == "Sefaria MCP"
    assert updated["direct_http_used"] is False
    assert updated["integrity"]["all_sources_from_sefaria_mcp"] is True
