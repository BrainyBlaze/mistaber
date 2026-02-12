"""Tests for BuildManifest collector and YAMLMerger."""

import tempfile
from pathlib import Path

import pytest
import yaml

from mistaber.dsl.build_manifest import BuildManifest, BuildManifestError
from mistaber.dsl.compiler.parser import HLLParser
from mistaber.dsl.yaml_merger import MergeError, YAMLMerger

# Path to the real base.yaml for integration tests
BASE_YAML = Path(__file__).parent.parent.parent / "mistaber" / "dsl" / "vocabulary" / "base.yaml"


class TestBuildManifest:
    """Test BuildManifest directive collection."""

    def _parse(self, source: str):
        return HLLParser().parse(source)

    def test_collect_declare(self):
        ast = self._parse(
            '@declare(ate_meat, [food, time_point], hebrew="אכל", english="Ate meat")'
        )
        manifest = BuildManifest()
        manifest.add_from_parse_result(ast, "test.hll")
        assert "ate_meat" in manifest.predicates
        pred = manifest.predicates["ate_meat"]
        assert pred.arity == 2
        assert pred.signature == ["food", "time_point"]
        assert pred.hebrew == "אכל"
        assert pred.source_file == "test.hll"

    def test_collect_sort(self):
        ast = self._parse('@sort(person, physical, "People")')
        manifest = BuildManifest()
        manifest.add_from_parse_result(ast, "test.hll")
        assert "person" in manifest.sorts
        assert manifest.sorts["person"].domain == "physical"
        assert manifest.sorts["person"].source_file == "test.hll"

    def test_collect_enum(self):
        ast = self._parse("@enum(waiting_mode, [time_based, meal_based])")
        manifest = BuildManifest()
        manifest.add_from_parse_result(ast, "test.hll")
        assert "waiting_mode" in manifest.enums
        assert manifest.enums["waiting_mode"].values == ["time_based", "meal_based"]

    def test_collect_world_def(self):
        ast = self._parse("@world_def(mechaber, base)")
        manifest = BuildManifest()
        manifest.add_from_parse_result(ast, "test.hll")
        assert "mechaber" in manifest.worlds
        assert manifest.worlds["mechaber"].parents == ["base"]

    def test_collect_world_def_with_kwargs(self):
        ast = self._parse(
            '@world_def(sefardi_yo, mechaber, era="21st_century", endorsement=active)'
        )
        manifest = BuildManifest()
        manifest.add_from_parse_result(ast, "test.hll")
        wd = manifest.worlds["sefardi_yo"]
        assert wd.era == "21st_century"
        assert wd.endorsement == "active"

    def test_collect_subsort(self):
        ast = self._parse("@subsort(beheima, basar)")
        manifest = BuildManifest()
        manifest.add_from_parse_result(ast, "test.hll")
        assert len(manifest.subsorts) == 1
        assert manifest.subsorts[0].child == "beheima"
        assert manifest.subsorts[0].parent == "basar"

    def test_collect_interprets(self):
        ast = self._parse("@interprets(shach, mechaber)")
        manifest = BuildManifest()
        manifest.add_from_parse_result(ast, "test.hll")
        assert len(manifest.interprets) == 1
        assert manifest.interprets[0].commentator == "shach"
        assert manifest.interprets[0].target == "mechaber"

    def test_collect_interpretation(self):
        ast = self._parse(
            "@interpretation(shach, r_bb_dag_sakana, adds_condition, cooked_together)"
        )
        manifest = BuildManifest()
        manifest.add_from_parse_result(ast, "test.hll")
        assert len(manifest.interpretations) == 1
        interp = manifest.interpretations[0]
        assert interp.action == "adds_condition"
        assert interp.condition == "cooked_together"

    def test_collect_from_multiple_files(self):
        ast1 = self._parse('@sort(person, physical, "People")')
        ast2 = self._parse(
            '@declare(ate_meat, [person, food], hebrew="t", english="t")'
        )
        manifest = BuildManifest()
        manifest.add_from_parse_result(ast1, "file1.hll")
        manifest.add_from_parse_result(ast2, "file2.hll")
        assert "person" in manifest.sorts
        assert "ate_meat" in manifest.predicates
        assert manifest.sorts["person"].source_file == "file1.hll"
        assert manifest.predicates["ate_meat"].source_file == "file2.hll"

    def test_predicate_arity_conflict_raises(self):
        ast1 = self._parse(
            '@declare(my_pred, [food], hebrew="t", english="t")'
        )
        ast2 = self._parse(
            '@declare(my_pred, [food, food], hebrew="t", english="t")'
        )
        manifest = BuildManifest()
        manifest.add_from_parse_result(ast1, "file1.hll")
        with pytest.raises(BuildManifestError, match="arity"):
            manifest.add_from_parse_result(ast2, "file2.hll")

    def test_predicate_idempotent_same_arity(self):
        ast1 = self._parse(
            '@declare(my_pred, [food], hebrew="t", english="t")'
        )
        ast2 = self._parse(
            '@declare(my_pred, [food], hebrew="t2", english="t2")'
        )
        manifest = BuildManifest()
        manifest.add_from_parse_result(ast1, "file1.hll")
        manifest.add_from_parse_result(ast2, "file2.hll")
        # First one wins
        assert manifest.predicates["my_pred"].hebrew == "t"

    def test_sort_domain_conflict_raises(self):
        ast1 = self._parse('@sort(my_sort, physical, "Sort A")')
        ast2 = self._parse('@sort(my_sort, normative, "Sort B")')
        manifest = BuildManifest()
        manifest.add_from_parse_result(ast1, "file1.hll")
        with pytest.raises(BuildManifestError, match="domain"):
            manifest.add_from_parse_result(ast2, "file2.hll")

    def test_sort_idempotent_same_domain(self):
        ast1 = self._parse('@sort(my_sort, physical, "Sort A")')
        ast2 = self._parse('@sort(my_sort, physical, "Sort B")')
        manifest = BuildManifest()
        manifest.add_from_parse_result(ast1, "file1.hll")
        manifest.add_from_parse_result(ast2, "file2.hll")
        assert manifest.sorts["my_sort"].description == "Sort A"

    def test_world_parent_conflict_raises(self):
        ast1 = self._parse("@world_def(my_world, base)")
        ast2 = self._parse("@world_def(my_world, [base, mechaber])")
        manifest = BuildManifest()
        manifest.add_from_parse_result(ast1, "file1.hll")
        with pytest.raises(BuildManifestError, match="parents"):
            manifest.add_from_parse_result(ast2, "file2.hll")

    def test_world_idempotent_same_parents(self):
        ast1 = self._parse("@world_def(my_world, base)")
        ast2 = self._parse("@world_def(my_world, base)")
        manifest = BuildManifest()
        manifest.add_from_parse_result(ast1, "file1.hll")
        manifest.add_from_parse_result(ast2, "file2.hll")
        assert len(manifest.worlds) == 1

    def test_enum_merge_values(self):
        ast1 = self._parse("@enum(my_enum, [val_a, val_b])")
        ast2 = self._parse("@enum(my_enum, [val_b, val_c])")
        manifest = BuildManifest()
        manifest.add_from_parse_result(ast1, "file1.hll")
        manifest.add_from_parse_result(ast2, "file2.hll")
        assert manifest.enums["my_enum"].values == ["val_a", "val_b", "val_c"]


class TestYAMLMerger:
    """Test YAMLMerger base.yaml integration."""

    def _make_base_yaml(self, data: dict) -> Path:
        """Create a temporary base.yaml with given data."""
        f = tempfile.NamedTemporaryFile(
            mode="w", suffix=".yaml", delete=False, encoding="utf-8"
        )
        yaml.dump(data, f, default_flow_style=False, allow_unicode=True)
        f.close()
        return Path(f.name)

    def _minimal_base(self) -> dict:
        """Return minimal valid base.yaml data."""
        return {
            "sorts": [
                {"name": "food", "domain": "physical", "description": "Food items"},
                {"name": "time_point", "domain": "physical", "description": "Time"},
            ],
            "predicates": [
                {
                    "name": "is_food",
                    "arity": 1,
                    "signature": ["food"],
                    "hebrew": "מאכל",
                    "english": "Is food",
                    "cwa": True,
                },
            ],
            "enumerations": {
                "food_category": ["basar", "chalav", "parve"],
            },
            "metadata": {"version": "1.0.0"},
        }

    def test_merge_new_sort(self):
        path = self._make_base_yaml(self._minimal_base())
        try:
            manifest = BuildManifest()
            manifest.sorts["person"] = __import__(
                "mistaber.dsl.build_manifest", fromlist=["ManifestSort"]
            ).ManifestSort(
                name="person",
                domain="physical",
                description="People",
                source_file="test.hll",
            )
            merger = YAMLMerger(path)
            result = merger.merge(manifest)
            sort_names = [s["name"] for s in result["sorts"]]
            assert "person" in sort_names
        finally:
            path.unlink()

    def test_merge_new_predicate(self):
        path = self._make_base_yaml(self._minimal_base())
        try:
            from mistaber.dsl.build_manifest import ManifestPredicate

            manifest = BuildManifest()
            manifest.predicates["eats"] = ManifestPredicate(
                name="eats",
                arity=1,
                signature=["food"],
                hebrew="אוכל",
                english="Eats",
                source_file="test.hll",
            )
            merger = YAMLMerger(path)
            result = merger.merge(manifest)
            pred_names = [p["name"] for p in result["predicates"]]
            assert "eats" in pred_names
        finally:
            path.unlink()

    def test_merge_predicate_arity_conflict(self):
        path = self._make_base_yaml(self._minimal_base())
        try:
            from mistaber.dsl.build_manifest import ManifestPredicate

            manifest = BuildManifest()
            # is_food already exists with arity 1
            manifest.predicates["is_food"] = ManifestPredicate(
                name="is_food",
                arity=2,
                signature=["food", "food"],
                hebrew="t",
                english="t",
                source_file="test.hll",
            )
            merger = YAMLMerger(path)
            with pytest.raises(MergeError, match="arity"):
                merger.merge(manifest)
        finally:
            path.unlink()

    def test_merge_predicate_idempotent(self):
        path = self._make_base_yaml(self._minimal_base())
        try:
            from mistaber.dsl.build_manifest import ManifestPredicate

            manifest = BuildManifest()
            manifest.predicates["is_food"] = ManifestPredicate(
                name="is_food",
                arity=1,
                signature=["food"],
                hebrew="t",
                english="t",
                source_file="test.hll",
            )
            merger = YAMLMerger(path)
            result = merger.merge(manifest)
            # Should not duplicate
            food_count = sum(1 for p in result["predicates"] if p["name"] == "is_food")
            assert food_count == 1
        finally:
            path.unlink()

    def test_merge_predicate_undefined_sort(self):
        path = self._make_base_yaml(self._minimal_base())
        try:
            from mistaber.dsl.build_manifest import ManifestPredicate

            manifest = BuildManifest()
            manifest.predicates["my_pred"] = ManifestPredicate(
                name="my_pred",
                arity=1,
                signature=["nonexistent_sort"],
                hebrew="t",
                english="t",
                source_file="test.hll",
            )
            merger = YAMLMerger(path)
            with pytest.raises(MergeError, match="undefined sort"):
                merger.merge(manifest)
        finally:
            path.unlink()

    def test_merge_new_enum_values(self):
        path = self._make_base_yaml(self._minimal_base())
        try:
            from mistaber.dsl.build_manifest import ManifestEnum

            manifest = BuildManifest()
            manifest.enums["food_category"] = ManifestEnum(
                name="food_category",
                values=["parve", "dag"],  # parve exists, dag is new
                source_file="test.hll",
            )
            merger = YAMLMerger(path)
            result = merger.merge(manifest)
            assert "dag" in result["enumerations"]["food_category"]
            # parve should not be duplicated
            assert result["enumerations"]["food_category"].count("parve") == 1
        finally:
            path.unlink()

    def test_merge_new_enum_type(self):
        path = self._make_base_yaml(self._minimal_base())
        try:
            from mistaber.dsl.build_manifest import ManifestEnum

            manifest = BuildManifest()
            manifest.enums["waiting_mode"] = ManifestEnum(
                name="waiting_mode",
                values=["time_based", "meal_based"],
                source_file="test.hll",
            )
            merger = YAMLMerger(path)
            result = merger.merge(manifest)
            assert "waiting_mode" in result["enumerations"]
            assert result["enumerations"]["waiting_mode"] == ["time_based", "meal_based"]
        finally:
            path.unlink()

    def test_merge_world(self):
        path = self._make_base_yaml(self._minimal_base())
        try:
            from mistaber.dsl.build_manifest import ManifestWorld

            manifest = BuildManifest()
            manifest.worlds["test_world"] = ManifestWorld(
                name="test_world",
                parents=["base"],
                era="21st_century",
                source_file="test.hll",
            )
            merger = YAMLMerger(path)
            result = merger.merge(manifest)
            assert len(result["worlds"]) == 1
            assert result["worlds"][0]["name"] == "test_world"
            assert result["worlds"][0]["era"] == "21st_century"
        finally:
            path.unlink()

    def test_merge_interpretations(self):
        path = self._make_base_yaml(self._minimal_base())
        try:
            from mistaber.dsl.build_manifest import ManifestInterpretation, ManifestInterprets

            manifest = BuildManifest()
            manifest.interprets.append(
                ManifestInterprets(
                    commentator="shach",
                    target="mechaber",
                    source_file="test.hll",
                )
            )
            manifest.interpretations.append(
                ManifestInterpretation(
                    commentator="shach",
                    rule_id="r_test",
                    action="adds_condition",
                    condition="cooked_together",
                    source_file="test.hll",
                )
            )
            merger = YAMLMerger(path)
            result = merger.merge(manifest)
            assert len(result["interpretations"]) == 1
            entry = result["interpretations"][0]
            assert entry["commentator"] == "shach"
            assert entry["interprets"] == "mechaber"
            assert len(entry["rules"]) == 1
            assert entry["rules"][0]["rule"] == "r_test"
        finally:
            path.unlink()

    def test_merge_and_validate_with_real_base(self):
        """Integration test: merge into the real base.yaml (read-only)."""
        from mistaber.dsl.build_manifest import ManifestPredicate, ManifestSort

        manifest = BuildManifest()
        manifest.sorts["person"] = ManifestSort(
            name="person",
            domain="physical",
            description="People",
            source_file="test.hll",
        )
        manifest.predicates["ate_meat"] = ManifestPredicate(
            name="ate_meat",
            arity=2,
            signature=["person", "time_point"],
            hebrew="אכל_בשר",
            english="Person ate meat",
            source_file="test.hll",
        )
        merger = YAMLMerger(BASE_YAML)
        # merge_and_validate doesn't write to the real file
        result = merger.merge_and_validate(manifest)
        pred_names = [p["name"] for p in result["predicates"]]
        assert "ate_meat" in pred_names
        sort_names = [s["name"] for s in result["sorts"]]
        assert "person" in sort_names

    def test_does_not_mutate_original_data(self):
        """Ensure merging doesn't change the merger's internal _data."""
        path = self._make_base_yaml(self._minimal_base())
        try:
            from mistaber.dsl.build_manifest import ManifestSort

            manifest = BuildManifest()
            manifest.sorts["person"] = ManifestSort(
                name="person",
                domain="physical",
                description="People",
                source_file="test.hll",
            )
            merger = YAMLMerger(path)
            original_sort_count = len(merger._data.get("sorts", []))
            merger.merge(manifest)
            # Internal data should not have changed
            assert len(merger._data.get("sorts", [])) == original_sort_count
        finally:
            path.unlink()
