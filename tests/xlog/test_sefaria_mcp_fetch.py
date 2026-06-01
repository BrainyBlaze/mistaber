import importlib.util
from pathlib import Path


MODULE_PATH = Path(__file__).resolve().parents[2] / "xlog" / "tools" / "sefaria_mcp_fetch.py"
SPEC = importlib.util.spec_from_file_location("sefaria_mcp_fetch", MODULE_PATH)
sefaria_mcp_fetch = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(sefaria_mcp_fetch)


def test_build_linked_source_selection_records_selected_and_skipped_links():
    links = [
        {
            "category": "Commentary",
            "ref": "Turei Zahav on Shulchan Arukh, Yoreh De'ah 87:1",
            "type": "commentary",
        },
        {
            "category": "Halakhah",
            "ref": "Mishneh Torah, Forbidden Foods 9:1",
            "type": "ein mishpat / ner mitsvah",
        },
        {
            "category": "Commentary",
            "ref": "Yad Avraham on Shulchan Arukh, Yoreh Deah 87:3",
            "type": "commentary",
        },
    ]

    selection = sefaria_mcp_fetch.build_linked_source_selection(
        slice_id="smicha86_u01_s87_seif_1",
        links=links,
        selected_refs={
            "Turei Zahav on Shulchan Arukh, Yoreh De'ah 87:1": (
                "qualifies the first-pass cooking/eating/benefit split"
            ),
            "Mishneh Torah, Forbidden Foods 9:1": (
                "upstream Rambam codification for Torah-level meat-milk prohibitions"
            ),
        },
        source_links_artifact=(
            "xlog/evidence/smicha86/u01/yd_87/seif_1/sources/seif-links.json"
        ),
        evidence_dir=Path("xlog/evidence/smicha86/u01/yd_87/seif_1"),
        generated_at="2026-05-31T00:00:00+00:00",
    )

    rows = {row["ref"]: row for row in selection["links"]}

    taz = rows["Turei Zahav on Shulchan Arukh, Yoreh De'ah 87:1"]
    assert taz["selected"] is True
    assert taz["family"] == "taz_turei_zahav"
    assert taz["selection_reason"].startswith("qualifies")
    assert taz["skip_reason"] == ""
    assert taz["fetched_text_artifact"].endswith(
        "sources/linked/turei_zahav_on_shulchan_arukh_yoreh_deah_87_1.json"
    )

    rambam = rows["Mishneh Torah, Forbidden Foods 9:1"]
    assert rambam["family"] == "mishneh_torah_rambam"
    assert rambam["selected"] is True

    skipped = rows["Yad Avraham on Shulchan Arukh, Yoreh Deah 87:3"]
    assert skipped["selected"] is False
    assert skipped["fetched_text_artifact"] is None
    assert skipped["skip_reason"]
    assert selection["gate"]["status"] == "source_chain_expansion_required"


def test_build_extra_source_plan_records_upstream_artifacts():
    plan = sefaria_mcp_fetch.build_extra_source_plan(
        evidence_dir=Path("xlog/evidence/smicha86/u04/yd_95/seif_5"),
        source_kind="upstream",
        refs={
            "Exodus 23:19": "Torah baseline for meat-milk prohibition",
            "Tur, Yoreh Deah 95": "Tur upstream source chain for YD 95",
        },
    )

    rows = {row["ref"]: row for row in plan}

    exodus = rows["Exodus 23:19"]
    assert exodus["request_id"] == "upstream-exodus_23_19"
    assert exodus["source_ref_id"] == "upstream_exodus_23_19"
    assert exodus["selection_reason"].startswith("Torah baseline")
    assert exodus["output_file"].endswith("sources/upstream/exodus_23_19.json")

    tur = rows["Tur, Yoreh Deah 95"]
    assert tur["request_id"] == "upstream-tur_yoreh_deah_95"
    assert tur["output_file"].endswith("sources/upstream/tur_yoreh_deah_95.json")
