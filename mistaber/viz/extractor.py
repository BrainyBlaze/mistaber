"""Extract ontology graph from ASP files using Clingo."""

import json
import os
from dataclasses import asdict
from pathlib import Path
from typing import Optional

import clingo

from mistaber.viz.types import (
    ASPOntologyGraph,
    ConstraintNode,
    EnumNode,
    GraphEdge,
    OntologyStatistics,
    PredicateNode,
    ProvenanceEntry,
    SortNode,
    WorldNode,
)


class OntologyExtractor:
    """Extract ontology structure from ASP meta-predicates."""

    def __init__(self, base_path: Optional[Path] = None):
        self.base_path = base_path or Path(__file__).parent.parent / "ontology"
        self._cache: Optional[ASPOntologyGraph] = None
        self._cache_mtime: dict[str, float] = {}
        self._asp_files = [
            self.base_path / "meta.lp",
            self.base_path / "schema" / "sorts.lp",
            self.base_path / "schema" / "constraints.lp",
            self.base_path / "schema" / "disjointness.lp",
        ]

    def _files_changed(self) -> bool:
        for path in self._asp_files:
            if path.exists():
                current_mtime = os.path.getmtime(path)
                if self._cache_mtime.get(str(path)) != current_mtime:
                    return True
        return False

    def _update_mtimes(self) -> None:
        for path in self._asp_files:
            if path.exists():
                self._cache_mtime[str(path)] = os.path.getmtime(path)

    def invalidate_cache(self) -> None:
        self._cache = None
        self._cache_mtime.clear()

    def extract(self) -> ASPOntologyGraph:
        if self._cache and not self._files_changed():
            return self._cache

        ctl = clingo.Control()

        for path in self._asp_files:
            if path.exists():
                ctl.load(str(path))

        ctl.ground([("base", [])])

        graph = ASPOntologyGraph()
        sorts_map: dict[str, SortNode] = {}
        predicates_map: dict[str, PredicateNode] = {}
        enums_map: dict[str, EnumNode] = {}
        worlds_map: dict[str, WorldNode] = {}
        constraints_map: dict[str, ConstraintNode] = {}

        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(atoms=True):
                    self._process_atom(
                        atom,
                        graph,
                        sorts_map,
                        predicates_map,
                        enums_map,
                        worlds_map,
                        constraints_map,
                    )

        graph.sorts = list(sorts_map.values())
        graph.predicates = list(predicates_map.values())
        graph.enums = list(enums_map.values())
        graph.worlds = list(worlds_map.values())
        graph.constraints = list(constraints_map.values())

        # Link enum nodes to their corresponding sort nodes
        self._link_enums_to_sorts(graph, enums_map, sorts_map)

        graph.statistics = OntologyStatistics(
            sort_count=len(graph.sorts),
            predicate_count=len(graph.predicates),
            enum_type_count=len(graph.enums),
            enum_value_count=sum(len(e.values) for e in graph.enums),
            constraint_count=len(graph.constraints),
            world_count=len(graph.worlds),
            edge_count=len(graph.edges),
        )

        self._cache = graph
        self._update_mtimes()
        return graph

    def extract_with_provenance(self, extra_facts: str = "") -> ASPOntologyGraph:
        """Extract ontology graph with full provenance from all files.

        Unlike extract() which only loads meta.lp + schema files,
        this loads all ontology files to produce holds_via/3 and
        holding_strength/3 atoms.

        Args:
            extra_facts: Optional additional ASP facts to include.
        """

        ctl = clingo.Control()

        # Load all .lp files from ontology
        for lp_file in sorted(self.base_path.rglob("*.lp")):
            ctl.load(str(lp_file))

        if extra_facts:
            ctl.add("base", [], extra_facts)

        ctl.ground([("base", [])])

        graph = ASPOntologyGraph()
        sorts_map: dict[str, SortNode] = {}
        predicates_map: dict[str, PredicateNode] = {}
        enums_map: dict[str, EnumNode] = {}
        worlds_map: dict[str, WorldNode] = {}
        constraints_map: dict[str, ConstraintNode] = {}

        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(atoms=True):
                    self._process_atom(
                        atom,
                        graph,
                        sorts_map,
                        predicates_map,
                        enums_map,
                        worlds_map,
                        constraints_map,
                    )

        graph.sorts = list(sorts_map.values())
        graph.predicates = list(predicates_map.values())
        graph.enums = list(enums_map.values())
        graph.worlds = list(worlds_map.values())
        graph.constraints = list(constraints_map.values())

        # Link enum nodes to their corresponding sort nodes
        self._link_enums_to_sorts(graph, enums_map, sorts_map)

        graph.statistics = OntologyStatistics(
            sort_count=len(graph.sorts),
            predicate_count=len(graph.predicates),
            enum_type_count=len(graph.enums),
            enum_value_count=sum(len(e.values) for e in graph.enums),
            constraint_count=len(graph.constraints),
            world_count=len(graph.worlds),
            edge_count=len(graph.edges),
        )

        return graph

    def _link_enums_to_sorts(
        self,
        graph: ASPOntologyGraph,
        enums_map: dict[str, EnumNode],
        sorts_map: dict[str, SortNode],
    ) -> None:
        """Create edges between enum nodes and their corresponding sort nodes.

        Each enum type name (e.g., 'food_category') matches a sort with the
        same name. This method sets parent_sort on EnumNode and creates
        enum_membership edges so enums are connected in the graph.
        """
        for enum_name, enum_node in enums_map.items():
            if enum_name in sorts_map:
                enum_node.parent_sort = enum_name
                graph.edges.append(
                    GraphEdge(
                        source=f"sort_{enum_name}",
                        target=f"enum_{enum_name}",
                        edge_type="enum_membership",
                        label="values",
                    )
                )

    def _process_atom(
        self,
        atom: clingo.Symbol,
        graph: ASPOntologyGraph,
        sorts_map: dict[str, SortNode],
        predicates_map: dict[str, PredicateNode],
        enums_map: dict[str, EnumNode],
        worlds_map: dict[str, WorldNode],
        constraints_map: dict[str, ConstraintNode],
    ) -> None:
        name = atom.name
        args = atom.arguments

        if name == "domain" and len(args) == 2:
            sort_name = str(args[0])
            domain_type = str(args[1])
            if sort_name not in sorts_map:
                sorts_map[sort_name] = SortNode(
                    id=f"sort_{sort_name}",
                    name=sort_name,
                    domain=domain_type,
                )
            else:
                sorts_map[sort_name].domain = domain_type

        elif name == "sort_info" and len(args) == 3:
            sort_name = str(args[0])
            iri = str(args[1]).strip('"')
            desc = str(args[2]).strip('"')
            if sort_name not in sorts_map:
                sorts_map[sort_name] = SortNode(
                    id=f"sort_{sort_name}",
                    name=sort_name,
                    domain="unknown",
                    iri=iri,
                    description=desc,
                )
            else:
                sorts_map[sort_name].iri = iri
                sorts_map[sort_name].description = desc

        elif name == "predicate_def" and len(args) == 4:
            pred_name = str(args[0])
            arity = args[1].number
            cwa = str(args[2]) == "true"
            desc = str(args[3]).strip('"')
            predicates_map[pred_name] = PredicateNode(
                id=f"pred_{pred_name}",
                name=pred_name,
                arity=arity,
                signature=[],
                description=desc,
                cwa=cwa,
            )

        elif name == "predicate_arg" and len(args) == 3:
            pred_name = str(args[0])
            arg_pos = args[1].number
            sort_name = str(args[2])
            if pred_name in predicates_map:
                pred = predicates_map[pred_name]
                while len(pred.signature) < arg_pos:
                    pred.signature.append("")
                pred.signature[arg_pos - 1] = sort_name
                if arg_pos == 1:
                    graph.edges.append(
                        GraphEdge(
                            source=f"sort_{sort_name}",
                            target=f"pred_{pred_name}",
                            edge_type="predicate",
                        )
                    )
                else:
                    graph.edges.append(
                        GraphEdge(
                            source=f"pred_{pred_name}",
                            target=f"sort_{sort_name}",
                            edge_type="predicate",
                            label=pred_name if arg_pos == 2 else None,
                        )
                    )

        elif name == "enum_type" and len(args) == 1:
            enum_name = str(args[0])
            if enum_name not in enums_map:
                enums_map[enum_name] = EnumNode(
                    id=f"enum_{enum_name}",
                    name=enum_name,
                )

        elif name == "enum_value" and len(args) == 2:
            enum_name = str(args[0])
            value = str(args[1])
            if enum_name not in enums_map:
                enums_map[enum_name] = EnumNode(
                    id=f"enum_{enum_name}",
                    name=enum_name,
                )
            enums_map[enum_name].values.append(value)

        elif name == "subsort" and len(args) == 2:
            child = str(args[0])
            parent = str(args[1])
            if child in sorts_map:
                sorts_map[child].parent = parent
            graph.edges.append(
                GraphEdge(
                    source=f"sort_{child}",
                    target=f"sort_{parent}",
                    edge_type="subsort",
                )
            )

        elif name == "world_meta" and len(args) == 3:
            pred_name = str(args[0])
            is_sensitive = str(args[1]) == "true"
            if pred_name in predicates_map:
                predicates_map[pred_name].world_sensitive = is_sensitive

        elif name == "ordering_def" and len(args) == 2:
            sort_name = str(args[0])
            ordering_label = str(args[1]).strip('"')
            graph.edges.append(
                GraphEdge(
                    source=f"sort_{sort_name}",
                    target=f"sort_{sort_name}",
                    edge_type="ordering",
                    label=ordering_label,
                )
            )

        elif name == "constraint_def" and len(args) == 3:
            constraint_name = str(args[0])
            constraint_type = str(args[1])
            desc = str(args[2]).strip('"')
            constraints_map[constraint_name] = ConstraintNode(
                id=f"constraint_{constraint_name}",
                name=constraint_name,
                constraint_type=constraint_type,
                description=desc,
            )
            graph.edges.append(
                GraphEdge(
                    source=f"constraint_{constraint_name}",
                    target="",
                    edge_type="constraint",
                    label=constraint_name,
                )
            )

        elif name == "viz_hint" and len(args) == 4:
            element_name = str(args[0])
            element_type = str(args[1])
            prop = str(args[2])
            value = str(args[3]).strip('"')
            key = f"{element_type}_{element_name}"
            if key not in graph.viz_hints:
                graph.viz_hints[key] = {}
            graph.viz_hints[key][prop] = value

        # ── Predicate provenance atoms ────────────────────────────────

        elif name == "predicate_hebrew" and len(args) == 2:
            pred_name = str(args[0])
            hebrew = str(args[1]).strip('"')
            if pred_name in predicates_map:
                predicates_map[pred_name].hebrew = hebrew

        elif name == "predicate_mandatory" and len(args) == 1:
            pred_name = str(args[0])
            if pred_name in predicates_map:
                predicates_map[pred_name].mandatory = True

        elif name == "predicate_derived" and len(args) == 1:
            pred_name = str(args[0])
            if pred_name in predicates_map:
                predicates_map[pred_name].derived = True

        elif name == "predicate_source" and len(args) == 2:
            pred_name = str(args[0])
            source = str(args[1]).strip('"')
            if pred_name in predicates_map:
                predicates_map[pred_name].source_file = source

        elif name == "predicate_encoding_note" and len(args) == 2:
            pred_name = str(args[0])
            note = str(args[1]).strip('"')
            if pred_name in predicates_map:
                predicates_map[pred_name].encoding_note = note

        # ── Sort provenance atoms ─────────────────────────────────────

        elif name == "sort_source" and len(args) == 2:
            sort_name = str(args[0])
            source = str(args[1]).strip('"')
            if sort_name in sorts_map:
                sorts_map[sort_name].source_file = source

        elif name == "sort_encoding_note" and len(args) == 2:
            sort_name = str(args[0])
            note = str(args[1]).strip('"')
            if sort_name in sorts_map:
                sorts_map[sort_name].encoding_note = note

        # ── World metadata atoms ──────────────────────────────────────

        elif name == "world_def" and len(args) == 1:
            wname = str(args[0])
            if wname not in worlds_map:
                worlds_map[wname] = WorldNode(id=f"world_{wname}", name=wname)

        elif name == "world_parent" and len(args) == 2:
            child = str(args[0])
            parent = str(args[1])
            if child not in worlds_map:
                worlds_map[child] = WorldNode(id=f"world_{child}", name=child)
            # Ensure parent node exists (e.g. "base" has no world_def atom)
            if parent not in worlds_map:
                worlds_map[parent] = WorldNode(id=f"world_{parent}", name=parent)
            # Parent relationship = Kripke accessibility (child sees parent)
            worlds_map[child].aware_of.append(parent)
            # Create an accessible edge for the graph
            graph.edges.append(
                GraphEdge(
                    source=f"world_{parent}",
                    target=f"world_{child}",
                    edge_type="accessible",
                    label="inherits",
                )
            )

        elif name == "world_era" and len(args) == 2:
            wname = str(args[0])
            era = str(args[1]).strip('"')
            if wname not in worlds_map:
                worlds_map[wname] = WorldNode(id=f"world_{wname}", name=wname)
            worlds_map[wname].era = era

        elif name == "world_endorsement_mode" and len(args) == 2:
            wname = str(args[0])
            mode = str(args[1])
            if wname not in worlds_map:
                worlds_map[wname] = WorldNode(id=f"world_{wname}", name=wname)
            worlds_map[wname].endorsement_mode = mode

        elif name == "world_aware_of" and len(args) == 2:
            wname = str(args[0])
            other = str(args[1])
            if wname not in worlds_map:
                worlds_map[wname] = WorldNode(id=f"world_{wname}", name=wname)
            worlds_map[wname].aware_of.append(other)

        elif name == "world_encoding_note" and len(args) == 2:
            wname = str(args[0])
            note = str(args[1]).strip('"')
            if wname not in worlds_map:
                worlds_map[wname] = WorldNode(id=f"world_{wname}", name=wname)
            worlds_map[wname].encoding_note = note

        # ── Provenance atoms (from enriched Kripke semantics) ──────

        elif name == "holds_via" and len(args) == 3:
            mode_arg = args[0]
            prop = str(args[1])
            world = str(args[2])
            # Mode can be: asserted, endorsed, or inherited(parent_world)
            mode_str = str(mode_arg)
            source_world = None
            if mode_arg.type == clingo.SymbolType.Function and mode_arg.name == "inherited":
                mode_str = "inherited"
                if mode_arg.arguments:
                    source_world = str(mode_arg.arguments[0])
            graph.provenance.append(
                ProvenanceEntry(
                    proposition=prop,
                    world=world,
                    mode=mode_str,
                    source_world=source_world,
                )
            )

        elif name == "holding_strength" and len(args) == 3:
            strength = str(args[0])
            prop = str(args[1])
            world = str(args[2])
            # Find matching provenance entry and update strength
            for entry in graph.provenance:
                if entry.proposition == prop and entry.world == world:
                    entry.strength = strength
                    break

    def get_sort(self, name: str) -> Optional[SortNode]:
        graph = self.extract()
        for sort in graph.sorts:
            if sort.name == name:
                return sort
        return None

    def get_predicate(self, name: str) -> Optional[PredicateNode]:
        graph = self.extract()
        for pred in graph.predicates:
            if pred.name == name:
                return pred
        return None

    def to_json(self) -> str:
        graph = self.extract()
        return json.dumps(asdict(graph), indent=2)


if __name__ == "__main__":
    extractor = OntologyExtractor()
    print(extractor.to_json())
