"""Offline SSOT tests; optional integration uses only a read-only metadata checkout."""

import hashlib
import json
import os
import shutil
import subprocess
import sys
from importlib.metadata import PackageNotFoundError, version
from importlib.resources import files
from pathlib import Path

import pytest

# A normal legacy installation deliberately cannot run the qualified SSOT stack.
# The separate LinkML job runs this module in its own environment.
try:
    qualified = version("linkml") == version("linkml-runtime") == "1.12.1"
    version("pyshacl")
except PackageNotFoundError:
    qualified = False
if not qualified:
    pytest.skip("Run SSOT tests in the requirements-linkml.txt environment", allow_module_level=True)

import yaml
from jsonschema import Draft202012Validator
from linkml_runtime.utils.schemaview import SchemaView
from pyshacl.entrypoints import meta_validate
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import OWL, RDF, SH

from metadata_automation.linkml import bundled_schema_dir
from metadata_automation.linkml.compose_profile import PUBLISHED_PREFIXES
from metadata_automation.linkml.sync_artifacts import artifact_paths, manifest_drift

ROOT = Path(__file__).resolve().parents[1]
CLI = Path(sys.executable).parent / ("metadata-automation.exe" if os.name == "nt" else "metadata-automation")
REFERENCE_ENV = os.environ.get("HEALTH_RI_METADATA_ROOT")
BASELINE = "a0643906a3f6f234d0fad6f39b44069b6edce91c"
CONTRACT_DIGESTS = {
    "fdp-profile.schema.json": "3fdc199f9fb4154ff62a80a5bf9f918a677f898dc7d2818fde7114e0f60e4e38",
    "vocabularies.schema.json": "84502ab2d818ab6269861cbf0bb84be2095e226a3919da5c65f7153fbd47f4ac",
}


def run(cwd, *args, seed=None, expected=0):
    env = os.environ.copy()
    if seed is not None:
        env["PYTHONHASHSEED"] = str(seed)
    result = subprocess.run([str(CLI), *map(str, args)], cwd=cwd, env=env,
                            capture_output=True, text=True, check=False)
    print(f"{'PYTHONHASHSEED='+str(seed)+' ' if seed is not None else ''}"
          f"{[str(CLI), *map(str, args)]!r}: exit {result.returncode}")
    assert result.returncode == expected, result.stdout + result.stderr
    return result.stdout + result.stderr


def dump(path, document):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.safe_dump(document, sort_keys=False), encoding="utf-8")


@pytest.fixture
def poc(tmp_path):
    root = tmp_path / "poc root"
    # One explicit non-mandatory Reference title, made mandatory in the derived
    # FDP profile. The published contracts and prefixes are the only reused inputs.
    header = {
        "version": "2.1.0", "default_prefix": "hrishapes", "default_range": "string",
        "prefixes": {**PUBLISHED_PREFIXES, "linkml": "https://w3id.org/linkml/"},
    }
    dump(root / "schema/common.yaml", {
        **header, "id": "https://w3id.org/health-ri/linkml/common", "name": "common",
        "imports": ["linkml:types"],
        "types": {"rdf_literal": {"base": "str", "uri": "rdfs:Literal"}},
    })
    for module in ("supporting-entities", "tabular-model"):
        dump(root / f"schema/{module}.yaml", {
            **header, "id": f"https://w3id.org/health-ri/linkml/{module}",
            "name": module, "imports": ["common"],
        })
    dump(root / "schema/health-ri-core.yaml", {
        **header, "id": "https://w3id.org/health-ri/linkml/health-ri-core",
        "name": "health-ri-core", "imports": ["catalogue-model", "supporting-entities", "tabular-model"],
    })
    dump(root / "schema/catalogue-model.yaml", {
        **header, "id": "https://w3id.org/health-ri/linkml/catalogue-model", "name": "catalogue-model",
        "imports": ["supporting-entities", "tabular-model", "common"],
        "classes": {"Distribution": {
            "class_uri": "dcat:Distribution", "title": "Distribution",
            "annotations": {"sheet_name": "Distribution", "source_class_uri": "hrishapes:Distribution"},
            "attributes": {"dct_title": {
                "slot_uri": "http://purl.org/dc/terms/title",
                "title": "title", "description": "A name given to the resource.",
                "range": "rdf_literal", "required": False, "recommended": True, "multivalued": True,
                "annotations": {"property_curie": "dct:title", "conceptual_range_curie": "rdfs:Literal"},
            }},
        }},
    })
    dump(root / "profiles/fdp.yaml", {
        "schema_version": "1.0.0", "profile_name": "fdp",
        "target_namespace": PUBLISHED_PREFIXES["hrishapes"], "shape_suffix": "Shape",
        "base_reference_schema": "schema/health-ri-core.yaml", "scope": "poc",
        "classes": {"Distribution": {
            "sheet_name": "Distribution", "piece_filename": "hrishapes-distribution.ttl",
            "node_shape_name": "DistributionShape", "independent_fdp_class": True,
            "fdp_bundle_filename": "Distribution.ttl",
        }},
        "properties": {"Distribution": {"dct:title": {
            "dash:viewer": "dash:LiteralViewer", "dash:editor": "dash:TextFieldEditor",
            "sh:node": None, "sh:nodeKind": "sh:Literal", "sh:datatype": None,
            "cardinality_override": {"required": True, "recommended": False, "multivalued": True,
                                     "minimum_cardinality": 1, "maximum_cardinality": None},
            "sh:uniqueLang": True,
        }}},
    })
    dump(root / "vocabularies/vocabularies.yaml", {
        "schema_version": "1.0.0", "baseline_commit": BASELINE, "scope": "poc", "entries": {},
    })
    return root


def test_bundled_contracts(tmp_path):
    # Read the installed distribution from an external cwd (not the source tree).
    probe = '''import hashlib, json
from importlib.resources import files
from jsonschema import Draft202012Validator
from metadata_automation.linkml import bundled_schema_dir
result = {}
for name in ("fdp-profile.schema.json", "vocabularies.schema.json"):
    data = files("metadata_automation.linkml").joinpath("schemas", name).read_bytes()
    assert data == (bundled_schema_dir() / name).read_bytes()
    Draft202012Validator.check_schema(json.loads(data))
    result[name] = hashlib.sha256(data).hexdigest()
print(json.dumps(result))
'''
    result = subprocess.run([sys.executable, "-c", probe], cwd=tmp_path, capture_output=True, text=True, check=True)
    assert json.loads(result.stdout) == CONTRACT_DIGESTS
    for name, digest in CONTRACT_DIGESTS.items():
        data = files("metadata_automation.linkml").joinpath("schemas", name).read_bytes()
        assert hashlib.sha256(data).hexdigest() == digest
        Draft202012Validator.check_schema(json.loads(data))


@pytest.mark.parametrize("command", ["compose", "generate", "package", "sync"])
def test_linkml_cli_help(tmp_path, command):
    assert command in run(tmp_path, "linkml", "--help")
    assert "--schema-dir" in run(tmp_path, "linkml", command, "--help")


def test_legacy_cli_help_without_legacy_dependencies(tmp_path):
    help_text = run(tmp_path, "--help")
    for command in ("shaclplay", "shacl-from-shaclplay", "sempyro", "prepare-excel",
                    "derive-fdp-excel", "fdp-properties", "inspect-inheritance"):
        assert command in help_text
        assert "Usage:" in run(tmp_path, command, "--help")
    # Verify in a new process that the SSOT CLI can be imported without loading
    # legacy-only packages, even if they happen to be present in a developer env.
    code = "import sys; import metadata_automation.cli; assert not any(n in sys.modules for n in ('pandas','sempyro'))"
    subprocess.run([sys.executable, "-c", code], cwd=tmp_path, check=True)


def test_poc_compose_generate(poc, tmp_path):
    out = tmp_path / "exports"
    # The fixture has no repository-local contract files: bundled defaults work.
    run(tmp_path, "linkml", "compose", "--root", poc, "--output-dir", out)
    reference = SchemaView(str(out / "consolidated-reference.yaml")).induced_slot("dct_title", "Distribution")
    derived = SchemaView(str(out / "derived-fdp.yaml")).induced_slot("dct_title", "Distribution")
    assert not reference.required and reference.recommended and reference.multivalued
    assert derived.required and not derived.recommended and derived.minimum_cardinality == 1
    assert reference.range == derived.range == "rdf_literal"
    pieces = tmp_path / "pieces"
    # Also prove explicit relative --schema-dir override.
    shutil.copytree(bundled_schema_dir(), poc / "contracts")
    run(tmp_path, "linkml", "generate", "--root", poc, "--derived", out / "derived-fdp.yaml",
        "--output-dir", pieces, "--schema-dir", "contracts")
    graph = Graph().parse(pieces / "hrishapes-distribution.ttl", format="turtle")
    ns = PUBLISHED_PREFIXES["hrishapes"]
    node = URIRef(ns + "DistributionShape")
    prop = URIRef(ns + "DistributionShape#dct:title")
    assert set(graph.subjects(RDF.type, SH.NodeShape)) == {node}
    assert (node, SH.property, prop) in graph
    assert (prop, SH.path, URIRef(PUBLISHED_PREFIXES["dct"] + "title")) in graph
    assert (prop, SH.minCount, Literal(1)) in graph
    assert (prop, SH.nodeKind, SH.Literal) in graph
    assert graph.value(prop, SH.datatype) is None
    assert not list(graph.subjects(RDF.type, OWL.Ontology))
    fresh = Graph()
    fresh += graph
    conforms, _, report = meta_validate(fresh, inference="none", allow_warnings=False)
    assert conforms, report


@pytest.mark.parametrize("target", ["profiles/fdp.yaml", "vocabularies/vocabularies.yaml"])
def test_malformed_config_rejected_without_outputs(poc, tmp_path, target):
    dump(poc / target, {"invalid": True})
    out = tmp_path / "reject"
    result = run(tmp_path, "linkml", "compose", "--root", poc, "--output-dir", out, expected=1)
    assert Path(target).name.replace(".yaml", ".schema.json") in result or "schema.json" in result
    assert not out.exists() or not list(out.iterdir())


def test_package_rejects_nonempty_output(poc, tmp_path):
    out = tmp_path / "nonempty"
    out.mkdir()
    sentinel = out / "keep.txt"
    sentinel.write_bytes(b"untouched")
    result = run(tmp_path, "linkml", "package", "--root", poc, "--output-dir", out, expected=1)
    assert "absent or empty" in result
    assert list(out.iterdir()) == [sentinel] and sentinel.read_bytes() == b"untouched"


def test_package_rejects_poc(poc, tmp_path):
    out = tmp_path / "reject"
    result = run(tmp_path, "linkml", "package", "--root", poc, "--output-dir", out, expected=1)
    assert "requires scope: full" in result
    assert not out.exists() or not list(out.iterdir())


@pytest.mark.parametrize("flags", [[], ["--write", "--check"], ["--write", "--strict-manifest-bytes"]])
def test_sync_requires_valid_mode(tmp_path, flags):
    result = run(tmp_path, "linkml", "sync", "--root", tmp_path, *flags, expected=2)
    assert "exactly one" in result or "requires --check" in result


def test_action_contract():
    doc = yaml.safe_load((ROOT / "action.yml").read_text(encoding="utf-8"))
    inputs = doc["inputs"]
    assert inputs["mode"]["default"] == "excel"
    assert inputs["excel-path"]["required"] is True and inputs["output-path"]["required"] is True
    for key in ("fdp-output-path", "validation-output-path", "validation-file-name", "namespace"):
        assert inputs[key]["default"] == "" and inputs[key]["required"] is False
    assert {k: inputs[k]["default"] for k in (
        "linkml-command", "metadata-root", "output-dir", "strict-manifest-bytes")} == {
        "linkml-command": "check", "metadata-root": ".", "output-dir": "", "strict-manifest-bytes": "false"}
    steps = doc["runs"]["steps"]
    assert doc["runs"]["using"] == "composite"
    for name in ("Set up Java", "Set up uv", "Generate SHACLs"):
        assert next(s for s in steps if s["name"] == name)["if"] == "inputs.mode == 'excel'"
    assert next(s for s in steps if s["name"] == "Run LinkML SSOT")["if"] == "inputs.mode == 'linkml'"
    if shutil.which("bash"):
        for step in steps:
            if "run" in step:
                subprocess.run(["bash", "-n"], input=step["run"], text=True, check=True)


def test_manifest_type_drift():
    # The Step 5A correction must be retained: JSON true and 1 are distinct.
    current = {
        "manifest_schema_version": "1.0.0", "model_version": "2.1.0",
        "baseline_anchor_commit": BASELINE, "authoritative_sources": [],
        "generated_artifacts": {"pieces": [{"meta_shacl_conforms": True}]},
        "toolchain": {"python": "3.12.16"},
    }
    raw = json.dumps(current).encode()
    current["toolchain"]["python"] = "3.12.17"
    assert not manifest_drift(raw, json.dumps(current).encode())
    assert manifest_drift(raw, json.dumps(current).encode(), strict=True)
    current["generated_artifacts"]["pieces"][0]["meta_shacl_conforms"] = 1
    assert manifest_drift(raw, json.dumps(current).encode()) == ["manifest field differs: generated_artifacts"]


@pytest.mark.skipif(not REFERENCE_ENV, reason="HEALTH_RI_METADATA_ROOT not set")
def test_readonly_reference_integration(tmp_path):
    root = Path(REFERENCE_ENV).resolve()
    assert root.is_dir()
    seed0, seed321 = tmp_path / "seed0", tmp_path / "seed321"
    for seed, output in ((0, seed0), (321, seed321)):
        run(tmp_path, "linkml", "package", "--root", root, "--output-dir", output, seed=seed)
    paths = artifact_paths(seed0)
    assert len(paths) == 31 and paths == artifact_paths(seed321)
    for source, target in paths.items():
        assert (seed0 / source).read_bytes() == (seed321 / source).read_bytes(), source
        if source != Path("release-manifest.json"):
            assert (seed0 / source).read_bytes() == (root / target).read_bytes(), target
    built = (seed0 / "release-manifest.json").read_bytes()
    committed = (root / "dist/linkml/release-manifest.json").read_bytes()
    assert not manifest_drift(built, committed)
    same_versions = json.loads(built)["toolchain"] == json.loads(committed)["toolchain"]
    print(f"31/31 cross-seed identical; 30/30 reference artifacts identical; manifest structurally equal; "
          f"toolchain identical: {same_versions}")
    if same_versions:
        assert built == committed
    else:
        print("Manifest toolchain differences:", json.loads(built)["toolchain"], json.loads(committed)["toolchain"])
    run(tmp_path, "linkml", "sync", "--root", root, "--check")
    if same_versions:
        run(tmp_path, "linkml", "sync", "--root", root, "--check", "--strict-manifest-bytes")
    else:
        result = run(tmp_path, "linkml", "sync", "--root", root, "--check", "--strict-manifest-bytes", expected=1)
        assert "manifest bytes differ" in result
    drift = tmp_path / "scratch-drift"
    shutil.copytree(root, drift, ignore=shutil.ignore_patterns(".git", "__pycache__"), copy_function=shutil.copyfile)
    # Copy directory permissions may be read-only; only the scratch copy is changed.
    for directory in [drift, *(p for p in drift.rglob("*") if p.is_dir())]:
        directory.chmod(directory.stat().st_mode | 0o700)
    target = Path("Formalisation(shacl)/Core/PiecesShape/hrishapes-dataset.ttl")
    original = (root / target).read_bytes()
    (drift / target).write_bytes(original[:-1] + bytes([original[-1] ^ 1]))
    result = run(tmp_path, "linkml", "sync", "--root", drift, "--check", expected=1)
    assert f"byte drift: {target}" in result
    print(f"Drift rejected: byte drift: {target}")
    assert (root / target).read_bytes() == original
