"""Tests for tools/lean_audit/rule_head_extract.py.

Validates the %!trace_rule pairing primitive (milestone 5 §3.4):
each rule's head is recovered from a `%!trace_rule {"r_id: ..."}`
comment that IMMEDIATELY PRECEDES the rule's
`asserts(WORLD, HEAD) :- BODY.` clause in a generated .lp module.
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
        assert result == [
            RuleHead(
                rule_id="r_alpha",
                predicate="issur",
                args=["achiila", "M", "d_oraita"],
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
        assert result[0].args == ["a", "M"]
        assert result[1].args == ["b", "M"]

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
        assert result[0].args == ["c"]
