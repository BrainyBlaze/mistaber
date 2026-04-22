"""Tests for tools/lean_audit/rule_head_extract.py.

Validates the %!trace_rule pairing primitive (milestone 5 §3.4):
each rule's head is recovered from a `%!trace_rule {"r_id: ..."}`
comment that IMMEDIATELY PRECEDES the rule's
`asserts(WORLD, HEAD) :- BODY.` clause in a generated .lp module.

Milestone 5 Phase 5 reconciliation (2026-04-22): each extracted arg
is now a tagged dict `{"value": str, "is_variable": bool}` rather
than a raw string, so the Lean bridge can model the uppercase-
variable decision structurally (see
`lean/Mistaber/Bridge/Rules.lean:argMatch/argsMatch/headUnifies`).
These tests pin the tagged shape at the extractor boundary.
"""

from __future__ import annotations

import pytest

from tools.lean_audit.rule_head_extract import (
    RuleHead,
    parse_trace_rule_comment,
    extract_rule_heads,
)


class TestTraceRuleCommentParse:
    def test_basic_trace_rule_comment(self):
        line = '%!trace_rule {"r_bb_beheima_achiila: asserts derived"}'
        assert parse_trace_rule_comment(line) == "r_bb_beheima_achiila"

    def test_leading_whitespace_tolerated(self):
        line = '    %!trace_rule {"r_xyz: something"}'
        assert parse_trace_rule_comment(line) == "r_xyz"

    def test_non_trace_rule_comment_returns_none(self):
        assert parse_trace_rule_comment("% ordinary comment") is None

    def test_blank_line_returns_none(self):
        assert parse_trace_rule_comment("") is None

    def test_asserts_clause_returns_none(self):
        assert parse_trace_rule_comment(
            "asserts(mechaber, issur(achiila, M, d_oraita)) :- body."
        ) is None


class TestExtractRuleHeads:
    def test_basic_rule_head_pair(self, tmp_path):
        lp = tmp_path / "test_world.lp"
        lp.write_text(
            '%!trace_rule {"r_alpha: asserts derived"}\n'
            'asserts(mechaber, issur(achiila, M, d_oraita)) :- body(M).\n'
        )
        result = extract_rule_heads([lp])
        # Milestone 5 Phase 5: args are tagged dicts. `achiila` and
        # `d_oraita` are lowercase-first (not variables); `M` is
        # uppercase-first (a variable).
        assert result == [
            RuleHead(
                rule_id="r_alpha",
                predicate="issur",
                args=[
                    {"value": "achiila", "is_variable": False},
                    {"value": "M", "is_variable": True},
                    {"value": "d_oraita", "is_variable": False},
                ],
                source_file=str(lp),
                source_line=2,
            )
        ]

    def test_bare_head_no_args(self, tmp_path):
        lp = tmp_path / "test.lp"
        lp.write_text(
            '%!trace_rule {"r_bare: asserts"}\n'
            'asserts(mechaber, mutar) :- body.\n'
        )
        result = extract_rule_heads([lp])
        assert len(result) == 1
        assert result[0].predicate == "mutar"
        assert result[0].args == []

    def test_trace_rule_without_following_asserts_skipped(self, tmp_path):
        lp = tmp_path / "test.lp"
        lp.write_text(
            '%!trace_rule {"r_orphan: asserts derived"}\n'
            '% some unrelated comment\n'
            'asserts(mechaber, issur(a, b)) :- body.\n'
        )
        # Orphan trace_rule without immediate asserts is skipped —
        # the strict pairing requires the very next non-blank,
        # non-comment line to be an asserts clause.
        result = extract_rule_heads([lp])
        assert result == []

    def test_multiple_rules_same_file(self, tmp_path):
        lp = tmp_path / "test.lp"
        lp.write_text(
            '%!trace_rule {"r_one: asserts derived"}\n'
            'asserts(mechaber, issur(a, M)) :- p1.\n'
            '%!trace_rule {"r_two: asserts derived"}\n'
            'asserts(mechaber, issur(b, M)) :- p2.\n'
        )
        result = extract_rule_heads([lp])
        assert [r.rule_id for r in result] == ["r_one", "r_two"]
        assert result[0].args == [
            {"value": "a", "is_variable": False},
            {"value": "M", "is_variable": True},
        ]
        assert result[1].args == [
            {"value": "b", "is_variable": False},
            {"value": "M", "is_variable": True},
        ]

    def test_trace_rule_then_blank_then_asserts_tolerated(self, tmp_path):
        lp = tmp_path / "test.lp"
        lp.write_text(
            '%!trace_rule {"r_blank_sep: asserts derived"}\n'
            '\n'
            'asserts(mechaber, issur(c)) :- p.\n'
        )
        # Blank lines between trace_rule and asserts are tolerated
        # (a blank is not a comment and not a non-matching clause).
        result = extract_rule_heads([lp])
        assert len(result) == 1
        assert result[0].rule_id == "r_blank_sep"
        assert result[0].args == [{"value": "c", "is_variable": False}]

    # --- Milestone 5 Phase 5: rule-fact pairing (Mode 2) ---------------

    def test_rule_fact_pairs_with_derives_clause(self, tmp_path):
        """Milestone 5 Phase 5 P5-A: a raw ASP `rule(r_id).` fact
        pairs with the NEXT `derives(W, HEAD)` clause in the same
        file, even across intervening provenance facts and unrelated
        ASP rules. Mirrors the actual safek.lp layout."""
        lp = tmp_path / "engine_like.lp"
        lp.write_text(
            "rule(r_safek_doraita_chumra_derives).\n"
            "scope(r_safek_doraita_chumra_derives, mechaber).\n"
            "makor(r_safek_doraita_chumra_derives, gemara(\"beitza:3b\")).\n"
            "madrega(r_safek_doraita_chumra_derives, d_oraita).\n"
            "unknown(food_type, F) :- food(F), not known_food_type(F).\n"
            "safek(forbidden, W, Act, F, Ctx) :- world(W).\n"
            "derives(W, forbidden(Act, F, Ctx)) :- "
            "safek(forbidden, W, Act, F, Ctx).\n"
        )
        result = extract_rule_heads([lp])
        assert len(result) == 1
        assert result[0].rule_id == "r_safek_doraita_chumra_derives"
        assert result[0].predicate == "forbidden"
        # All three args are uppercase-first ASP variables and must
        # carry `is_variable=True`. The Lean theorem
        # `derives_witness_rule_head_matches_snapshot`'s hypothesis is
        # discharged on the live snapshot by exactly this shape.
        assert result[0].args == [
            {"value": "Act", "is_variable": True},
            {"value": "F", "is_variable": True},
            {"value": "Ctx", "is_variable": True},
        ]

    def test_rule_fact_preempted_by_trace_rule_comment(self, tmp_path):
        """Milestone 5 Phase 5: when both a rule-fact pending and a
        trace_rule comment are in flight, the trace_rule (Mode 1) wins
        because it is by construction the more proximate intent."""
        lp = tmp_path / "mixed.lp"
        lp.write_text(
            "rule(r_early).\n"
            "scope(r_early, mechaber).\n"
            "%!trace_rule {\"r_late: asserts derived\"}\n"
            "asserts(mechaber, issur(a, b)) :- p.\n"
        )
        result = extract_rule_heads([lp])
        # The asserts clause pairs with r_late (trace_rule wins), NOT
        # with r_early (which was the pending Mode 2 rule).
        assert len(result) == 1
        assert result[0].rule_id == "r_late"

    def test_rule_fact_uppercase_world_arg_accepted(self, tmp_path):
        """Milestone 5 Phase 5: the ASSERTS regex is generalized to
        accept BOTH lowercase world constants (e.g. `mechaber`) and
        uppercase variables (e.g. `W`) in the world argument
        position. The actual `derives/2` producer uses the variable
        `W`."""
        lp = tmp_path / "variable_world.lp"
        lp.write_text(
            "rule(r_x).\n"
            "derives(W, head_name(Act, F)) :- body(W, Act, F).\n"
        )
        result = extract_rule_heads([lp])
        assert len(result) == 1
        assert result[0].rule_id == "r_x"
        assert result[0].predicate == "head_name"
        assert result[0].args == [
            {"value": "Act", "is_variable": True},
            {"value": "F", "is_variable": True},
        ]
