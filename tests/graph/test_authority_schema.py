# -*- coding: utf-8 -*-
"""S6-ADDENDUM-4/5 契约机检：label schema + station 权威字段 + 错误码。"""
from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from memoria.graph.multilevel.admission import AdmissionResult, make_frame_spec
from memoria.graph.multilevel.errors import (
    ERROR_SPECS,
    GRAPH_EDGE_SEMANTIC_MISMATCH,
    GRAPH_MEMBERSHIP_CONFLICT,
    GRAPH_MEMBERSHIP_UNKNOWN,
    GRAPH_SUBGRAPH_REF_STALE,
)
from memoria.graph.multilevel.schema import SCHEMAS_DIR, load_schema, validate
from memoria.graph.multilevel.view_model import ViewModelBuilder, validate_vm

REPO = Path(__file__).resolve().parents[2]


def _frame():
    return make_frame_spec(
        level="L1", view_family="fam-a", dimension_id="A", focus="a",
        hop=1, new_hop=False, mode="default", max_nodes=20, max_edges=20,
    )


def _admission(nodes):
    return AdmissionResult(frame_spec=_frame(), nodes=tuple(nodes), edges=())


def test_label_schema_is_identical_in_edge_and_datasource() -> None:
    edge = load_schema("edge")
    ds = load_schema("datasource")["$defs"]["edge"]
    assert edge["properties"]["label"] == {"type": "string", "enum": ["semantic", "structural"]}
    assert ds["properties"]["label"] == edge["properties"]["label"]
    assert ds.get("allOf") == edge.get("allOf")


def test_label_semantic_requires_evidence_and_accepts_full_payload() -> None:
    payload = {
        "type": "reference", "source_id": "a", "targets": ["b"],
        "label": "semantic",
        "assertion_source": {"file": "a.md", "line_start": 1, "line_end": 1,
                             "quote_sha256": "a" * 64},
        "curated_by": "human:tester", "curated_at": "2026-11-04T00:00:00+08:00",
    }
    assert validate(payload, "edge").ok
    missing = {k: v for k, v in payload.items() if k not in
               ("assertion_source", "curated_by", "curated_at")}
    result = validate(missing, "edge")
    assert not result.ok
    assert GRAPH_EDGE_SEMANTIC_MISMATCH in result.codes


def test_label_rejects_contain_and_type_semantic() -> None:
    contain = {"type": "contain", "source_id": "a", "targets": ["b"], "label": "structural"}
    assert not validate(contain, "edge").ok
    semantic_type = {"type": "semantic", "source_id": "a", "targets": ["b"]}
    assert not validate(semantic_type, "edge").ok


def test_authority_codes_are_canonical() -> None:
    for code in (GRAPH_MEMBERSHIP_UNKNOWN, GRAPH_SUBGRAPH_REF_STALE,
                 GRAPH_MEMBERSHIP_CONFLICT, GRAPH_EDGE_SEMANTIC_MISMATCH):
        assert code in ERROR_SPECS
        assert ERROR_SPECS[code].source.startswith("S6-")


def test_vm_projects_authority_fields_without_membership_ref() -> None:
    ref = {"subgraph_id": "s" * 64, "source_kind": "extend",
           "source_edge_id": "extend|a|b", "reason_code": "extend.one_hop"}
    nodes = [
        {"id": "a", "kind": "kp", "role": "member", "presence": "shown",
         "membership_status": "member", "membership_ref": [{}, {}],
         "subgraph_ref": None},
        {"id": "b", "kind": "kp", "role": "member", "presence": "shown",
         "membership_status": "non_member", "subgraph_ref": ref},
    ]
    vm = ViewModelBuilder().build(_admission(nodes), level_label="L1")
    by_id = {n["id"]: n for n in vm["nodes"]}
    assert by_id["a"]["membership_status"] == "member"
    assert "membership_ref" not in by_id["a"]
    assert by_id["a"]["subgraph_ref"] is None
    assert by_id["b"]["subgraph_ref"] == {"subgraph_id": "s" * 64, "source_kind": "extend"}
    assert validate_vm(vm) == []


def test_unknown_status_does_not_create_member_or_navigation_fields() -> None:
    vm = ViewModelBuilder().build(_admission([
        {"id": "a", "kind": "kp", "role": "member", "presence": "shown",
         "membership_status": "unknown", "subgraph_ref": None},
    ]), level_label="L1")
    node = vm["nodes"][0]
    assert node["membership_status"] == "unknown"
    assert "membership_ref" not in node
    assert node["subgraph_ref"] is None
    assert "destination" not in node and "display_role" not in node
