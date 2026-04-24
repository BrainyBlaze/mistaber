"""Tests for new HLL declaration directives added in DSL-first architecture."""

import pytest

from mistaber.dsl.compiler.compiler import CompileError, compile_hll
from mistaber.dsl.compiler.parser import HLLParser


class TestParserNewDirectives:
    """Test parsing of new declaration directives."""

    def test_parse_declare_directive(self):
        source = (
            '@declare(ate_meat, [person, time_point], hebrew="אכל_בשר", english="Person ate meat")'
        )
        parser = HLLParser()
        result = parser.parse(source)
        assert len(result.declares) == 1
        decl = result.declares[0]
        assert decl.name == "ate_meat"
        assert decl.signature == ["person", "time_point"]
        assert decl.kwargs["hebrew"] == "אכל_בשר"
        assert decl.kwargs["english"] == "Person ate meat"

    def test_parse_declare_with_optional_kwargs(self):
        source = (
            '@declare(sakana, [food], hebrew="סכנה", english="Danger", cwa=false, derived=true)'
        )
        parser = HLLParser()
        result = parser.parse(source)
        decl = result.declares[0]
        assert decl.kwargs["cwa"] is False
        assert decl.kwargs["derived"] is True

    def test_parse_sort_directive(self):
        source = '@sort(person, physical, "Halachic agents")'
        parser = HLLParser()
        result = parser.parse(source)
        assert len(result.sorts) == 1
        sort = result.sorts[0]
        assert sort.name == "person"
        assert sort.domain == "physical"
        assert sort.description == "Halachic agents"

    def test_parse_subsort_directive(self):
        source = "@subsort(beheima, basar)"
        parser = HLLParser()
        result = parser.parse(source)
        assert len(result.subsorts) == 1
        assert result.subsorts[0].child == "beheima"
        assert result.subsorts[0].parent == "basar"

    def test_parse_enum_directive(self):
        source = "@enum(waiting_mode, [time_based, meal_based])"
        parser = HLLParser()
        result = parser.parse(source)
        assert len(result.enums) == 1
        assert result.enums[0].name == "waiting_mode"
        assert result.enums[0].values == ["time_based", "meal_based"]

    def test_parse_world_def_single_parent(self):
        source = "@world_def(mechaber, base)"
        parser = HLLParser()
        result = parser.parse(source)
        assert len(result.world_defs) == 1
        wd = result.world_defs[0]
        assert wd.name == "mechaber"
        assert wd.parents == ["base"]

    def test_parse_world_def_multiple_parents(self):
        source = "@world_def(ashk_ah, [rema, gra])"
        parser = HLLParser()
        result = parser.parse(source)
        wd = result.world_defs[0]
        assert wd.name == "ashk_ah"
        assert wd.parents == ["rema", "gra"]

    def test_parse_world_def_with_kwargs(self):
        source = '@world_def(sefardi_yo, mechaber, era="21st_century", endorsement=active)'
        parser = HLLParser()
        result = parser.parse(source)
        wd = result.world_defs[0]
        assert wd.kwargs["era"] == "21st_century"
        assert wd.kwargs["endorsement"] == "active"

    def test_world_def_rootless(self):
        """@world_def(base) without parent should parse as root world."""
        source = "@world_def(base)"
        parser = HLLParser()
        result = parser.parse(source)
        assert len(result.world_defs) == 1
        wd = result.world_defs[0]
        assert wd.name == "base"
        assert wd.parents == []
        assert wd.kwargs == {}

    def test_world_def_rootless_with_kwargs(self):
        """@world_def(base, era="pre-halacha") — no parent but kwargs present."""
        source = '@world_def(base, era="pre-halacha")'
        parser = HLLParser()
        result = parser.parse(source)
        assert len(result.world_defs) == 1
        wd = result.world_defs[0]
        assert wd.name == "base"
        assert wd.parents == []
        assert wd.kwargs.get("era") == "pre-halacha"

    def test_parse_endorses_directive(self):
        source = "@endorses(gra, issur(achiila))"
        parser = HLLParser()
        result = parser.parse(source)
        assert len(result.endorsements) == 1
        e = result.endorsements[0]
        assert e.world == "gra"
        assert e.proposition.predicate == "issur"
        assert e.proposition.args == ["achiila"]

    def test_parse_interprets_directive(self):
        source = "@interprets(shach, mechaber)"
        parser = HLLParser()
        result = parser.parse(source)
        assert len(result.interprets_list) == 1
        assert result.interprets_list[0].commentator == "shach"
        assert result.interprets_list[0].target == "mechaber"

    def test_parse_interpretation_directive(self):
        source = "@interpretation(shach, r_bb_dag_sakana, adds_condition, cooked_together)"
        parser = HLLParser()
        result = parser.parse(source)
        assert len(result.interpretations) == 1
        interp = result.interpretations[0]
        assert interp.commentator == "shach"
        assert interp.rule_id == "r_bb_dag_sakana"
        assert interp.action == "adds_condition"
        assert interp.condition == "cooked_together"

    def test_parse_show_directive(self):
        source = "@show(holds/2)"
        parser = HLLParser()
        result = parser.parse(source)
        assert len(result.shows) == 1
        assert result.shows[0].predicate == "holds"
        assert result.shows[0].arity == 2

    def test_parse_encoding_note(self):
        source = '@encoding_note("Mechaber frames fish-dairy as health concern")'
        parser = HLLParser()
        result = parser.parse(source)
        assert len(result.encoding_notes) == 1
        assert result.encoding_notes[0].text == "Mechaber frames fish-dairy as health concern"

    def test_parse_constraint_directive(self):
        source = '@constraint(no_double_status, integrity, "Cannot be both assur and mutar")'
        parser = HLLParser()
        result = parser.parse(source)
        assert len(result.constraint_defs) == 1
        c = result.constraint_defs[0]
        assert c.name == "no_double_status"
        assert c.category == "integrity"
        assert c.description == "Cannot be both assur and mutar"

    def test_parse_integrity_constraint(self):
        source = """
        :- status(F, assur), status(F, mutar).
        """
        parser = HLLParser()
        result = parser.parse(source)
        assert len(result.constraints) == 1
        assert len(result.constraints[0].body) == 2
        assert result.constraints[0].body[0].predicate == "status"
        assert result.constraints[0].body[1].predicate == "status"

    def test_parse_mixed_directives_and_rules(self):
        """Test that new directives coexist with original directives and rules."""
        source = """
        @world(mechaber)
        @rule(r_fish_dairy)
        @makor([sa("yd:87:3")])
        @encoding_note("Fish with dairy test case")
        @show(holds/2)
        is_food(fish).
        """
        parser = HLLParser()
        result = parser.parse(source)
        assert result.world == "mechaber"
        assert len(result.rule_blocks) == 1
        assert result.rule_blocks[0].rule_id == "r_fish_dairy"
        assert len(result.rule_blocks[0].sources) == 1
        assert len(result.encoding_notes) == 1
        assert len(result.shows) == 1
        assert len(result.facts) == 1


class TestEmitterNewDirectives:
    """Test ASP emission of new directives."""

    def test_emit_world_def(self):
        source = "@world_def(mechaber, base)"
        asp = compile_hll(source)
        assert "world(mechaber)." in asp
        assert "accessible(mechaber, base)." in asp

    def test_emit_world_def_multiple_parents(self):
        source = "@world_def(ashk_ah, [rema, gra])"
        asp = compile_hll(source)
        assert "world(ashk_ah)." in asp
        assert "accessible(ashk_ah, rema)." in asp
        assert "accessible(ashk_ah, gra)." in asp

    def test_emit_interprets(self):
        source = "@interprets(shach, mechaber)"
        asp = compile_hll(source)
        assert "interprets(shach, mechaber)." in asp

    def test_emit_interpretation(self):
        source = "@interpretation(shach, r_bb_dag_sakana, adds_condition, cooked_together)"
        asp = compile_hll(source)
        assert "adds_condition(shach, r_bb_dag_sakana, cooked_together)." in asp

    def test_emit_endorsement(self):
        source = '@endorses(gra, issur(achiila), makor=[sa("yd:87:1")], madrega=d_oraita)'
        asp = compile_hll(source)
        assert "endorses(gra, issur(achiila))." in asp

    def test_emit_show_directive(self):
        source = "@show(holds/2)"
        asp = compile_hll(source)
        assert "#show holds/2." in asp

    def test_emit_encoding_note_as_comment(self):
        source = '@encoding_note("Test note")'
        asp = compile_hll(source)
        assert "% Encoding note: Test note" in asp

    def test_emit_constraint_metadata(self):
        source = '@constraint(no_dup, integrity, "No duplicates")'
        asp = compile_hll(source)
        assert "% Constraint: no_dup (integrity)" in asp

    def test_emit_integrity_constraint(self):
        source = ":- status(F, assur), status(F, mutar)."
        asp = compile_hll(source)
        assert ":- status(F, assur), status(F, mutar)." in asp

    def test_emit_world_def_with_awareness(self):
        source = "@world_def(sefardi_yo, mechaber, awareness=[mechaber, rema, shach])"
        asp = compile_hll(source)
        assert "world(sefardi_yo)." in asp
        assert "world_aware_of(sefardi_yo, mechaber)." in asp
        assert "world_aware_of(sefardi_yo, rema)." in asp
        assert "world_aware_of(sefardi_yo, shach)." in asp

    def test_emit_world_def_with_era(self):
        source = '@world_def(mechaber, base, era="16th_century")'
        asp = compile_hll(source)
        assert 'world_era(mechaber, "16th_century").' in asp

    def test_emit_endorsement_with_when(self):
        source = (
            '@endorses(gra, issur(achiila), when=is_beheima_chalav, '
            'makor=[sa("yd:87:1")], madrega=d_oraita)'
        )
        asp = compile_hll(source)
        assert "endorses(gra, issur(achiila)) :- is_beheima_chalav." in asp

    def test_emit_endorsement_unconditional(self):
        source = '@endorses(gra, issur(achiila), makor=[sa("yd:87:1")], madrega=d_oraita)'
        asp = compile_hll(source)
        assert "endorses(gra, issur(achiila))." in asp
        assert ":-" not in asp.split("endorses")[1].split("\n")[0]

    def test_declare_sort_enum_not_emitted_as_asp(self):
        """@declare, @sort, @enum produce no ASP facts — consumed by build pipeline."""
        source = """
        @sort(person, physical, "People")
        @declare(ate_meat, [person, food], hebrew="t", english="t")
        @enum(waiting_mode, [time_based, meal_based])
        """
        asp = compile_hll(source)
        # These directives should NOT produce ASP facts
        assert "person" not in asp or "% " in asp.split("person")[0].split("\n")[-1]
        assert "ate_meat" not in asp
        assert "waiting_mode" not in asp
        assert "time_based" not in asp

    def test_no_auto_show_when_no_explicit_show(self):
        """Without @show, no #show directives are generated (avoids restricting clingo output)."""
        source = """
        @world(base)
        @rule(r_test)
        @makor([sa("yd:87:1")])
        is_food(chicken).
        """
        asp = compile_hll(source)
        assert "#show" not in asp

    def test_no_auto_show_when_explicit_show(self):
        """With @show, only emit explicit shows."""
        source = """
        @world(base)
        @rule(r_test)
        @makor([sa("yd:87:1")])
        @show(holds/2)
        is_food(chicken).
        """
        asp = compile_hll(source)
        assert "#show holds/2." in asp
        assert "Auto-generated" not in asp


class TestTypeCheckerNewDirectives:
    """Test type checking of new directives."""

    def test_declare_missing_hebrew(self):
        source = '@declare(my_pred, [food], english="Test")'
        with pytest.raises(CompileError) as exc:
            compile_hll(source)
        assert "hebrew" in str(exc.value).lower()

    def test_declare_missing_english(self):
        source = '@declare(my_pred, [food], hebrew="test")'
        with pytest.raises(CompileError) as exc:
            compile_hll(source)
        assert "english" in str(exc.value).lower()

    def test_declare_with_undefined_sort(self):
        source = '@declare(my_pred, [nonexistent_sort], hebrew="t", english="t")'
        with pytest.raises(CompileError) as exc:
            compile_hll(source)
        assert "undefined sort" in str(exc.value).lower()

    def test_declare_allows_using_declared_predicate(self):
        """Predicate declared with @declare should not trigger 'undeclared' error."""
        source = """
        @sort(person, physical, "People")
        @declare(ate_meat, [person, food], hebrew="אכל_בשר", english="Ate meat")
        ate_meat(reuven, chicken).
        """
        asp = compile_hll(source)
        assert "ate_meat(reuven, chicken)." in asp

    def test_sort_invalid_domain(self):
        source = '@sort(my_sort, invalid_domain, "Test")'
        with pytest.raises(CompileError) as exc:
            compile_hll(source)
        assert "invalid domain" in str(exc.value).lower()

    def test_interpretation_invalid_action(self):
        source = "@interpretation(shach, r_test, invalid_action, cond)"
        with pytest.raises(CompileError) as exc:
            compile_hll(source)
        assert "invalid action" in str(exc.value).lower()

    def test_subsort_with_unknown_parent(self):
        source = "@subsort(child_sort, unknown_parent)"
        with pytest.raises(CompileError) as exc:
            compile_hll(source)
        assert "not found" in str(exc.value).lower()

    def test_world_def_self_referential_parent(self):
        source = "@world_def(base, base)"
        with pytest.raises(CompileError) as exc:
            compile_hll(source)
        assert "own parent" in str(exc.value).lower()

    def test_declare_arity_conflict_with_existing(self):
        """@declare with same name but different arity should error."""
        source = '@declare(is_food, [food, food], hebrew="t", english="t")'
        with pytest.raises(CompileError) as exc:
            compile_hll(source)
        assert "arity" in str(exc.value).lower() and "conflicts" in str(exc.value).lower()

    def test_declare_idempotent_same_arity(self):
        """@declare with same name and same arity as existing should not error."""
        source = '@declare(is_food, [food], hebrew="מאכל", english="Is food")'
        asp = compile_hll(source)
        assert asp is not None
