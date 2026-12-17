# Phase 5B — metadata-automation alignment

**Verdict: PASS — Track 1 completed on the two forks.**

## 1. Git and fork safety

- Write target: `pedropaulofb/metadata-automation`, exclusively `linkml/phase-5b-automation`, branched from `main` at `cb5ee7ee9d05b123215564d0728cf345905968a7`.
- Authorized read-only reference: `pedropaulofb/health-ri-metadata`, `linkml/phase-5-cutover` at `723b3184900f4b468367c2f42037a103af63b5e9` (superseding the original Step 5A reference).
- The reference's exact tree is `87e2211de6ff66edc8c4eede00780a72b9d98969`. The external scratch checkout used the matching locally materialized Git tree (local commit `96fe55c6f8bf2138477211f827c13e0291129c40`, not a claim that the local commit SHA is the remote one); its remote was removed, checkout files made read-only and tree verified. It remained clean after testing. The drift test mutated a separate scratch copy.
- Remote main, dedicated branch base and read-only reference checked against their approved SHAs before work and again before publication. No writes to any upstream Health-RI repository, the metadata fork, or any other branch. No PR opened.
- Frozen metadata source and 31 published artifacts are unchanged. Existing automation modules, templates, fixtures, tests, lockfile, project version and legacy dependency declarations were not changed.

### Exact change inventory

| Status | Path |
|---|---|
| Added | `metadata_automation/linkml/__init__.py` |
| Added | `metadata_automation/linkml/compose_profile.py` |
| Added | `metadata_automation/linkml/generate_shacl.py` |
| Added | `metadata_automation/linkml/package_artifacts.py` |
| Added | `metadata_automation/linkml/sync_artifacts.py` |
| Added | `metadata_automation/linkml/schemas/fdp-profile.schema.json` |
| Added | `metadata_automation/linkml/schemas/vocabularies.schema.json` |
| Added | `requirements-linkml.txt` |
| Added | `MANIFEST.in` |
| Added | `tests/test_linkml_pipeline.py` |
| Added | `docs/linkml-migration/phase-5b-automation-alignment-report.md` |
| Modified | `metadata_automation/cli.py` |
| Modified | `pyproject.toml` |
| Modified | `action.yml` |
| Modified | `.github/workflows/pull-request.yml` |
| Modified | `README.md` |

No generated SHACL artifacts, virtual environments, build outputs or caches are intended for commit.

## 2. Architecture and interface

The four reusable modules were ported from the authorized Step 5A tree; package-qualified imports and bundled-schema defaults replace script-directory dependencies. The legacy `metadata_automation/linkml/creator.py` remains intact. No one-time Excel conversion or completeness-audit scripts were copied. The fixed, full-scope v2.1.0 invariants, RDF term realization, fresh graph validation, deterministic serialization, release-manifest and type-sensitive drift behavior are preserved. Package-data declaration in `pyproject.toml` includes the JSON contracts; `MANIFEST.in` includes the separate requirements file in the source distribution. Both wheel and sdist were built and checked.

| Bundled schema | SHA-256 (source and both distribution formats identical) |
|---|---|
| fdp-profile.schema.json | `3fdc199f9fb4154ff62a80a5bf9f918a677f898dc7d2818fde7114e0f60e4e38` |
| vocabularies.schema.json | `84502ab2d818ab6269861cbf0bb84be2095e226a3919da5c65f7153fbd47f4ac` |

The installed console script is `metadata-automation` (`metadata_automation.cli:main`), available from an external cwd. Four new commands:

- `metadata-automation linkml compose --root ROOT --output-dir DIR [--schema-dir DIR]`
- `metadata-automation linkml generate --root ROOT --derived PATH --output-dir DIR [--schema-dir DIR]`
- `metadata-automation linkml package --root ROOT --output-dir DIR [--schema-dir DIR]`
- `metadata-automation linkml sync --root ROOT (--write | --check) [--strict-manifest-bytes] [--schema-dir DIR]`

Bundled contracts are the default, with explicit relative overrides resolved against the metadata root. Sync's check mode is read-only; write is explicit. Non-strict checking tolerates valid toolchain-version metadata differences but compares all artifact and source provenance fields exactly; strict checking includes manifest bytes.

### Explicit dual-environment decision

A single dependency resolution is impossible: installed legacy SeMPyRO 2.2.0 declares `pydantic~=2.10.6`; LinkML 1.12.1 and LinkML Runtime 1.12.1 each require `pydantic>=2.13.5,<3.0.0`. The legacy project additionally pins LinkML 1.10.0 and bounds curies for compatibility with the older Pydantic. The project lead authorized preserving **all existing default dependencies and uv.lock** rather than relaxing or upgrading them. The repository uses uv/setuptools, not Hatch.

| Component | Legacy environment (observed) | Separate SSOT environment (observed) |
|---|---|---|
| Python | 3.12.16 | 3.12.16 |
| LinkML / LinkML Runtime | 1.10.0 / 1.10.0 | 1.12.1 / 1.12.1 |
| SeMPyRO | 2.2.0 | not installed |
| Pydantic | 2.10.6 | 2.14.4 |
| RDFLib | legacy lock unchanged | 7.6.0 |
| pySHACL | legacy lock unchanged | 0.40.2 |
| PyYAML | legacy lock unchanged | 6.0.5 |
| jsonschema | legacy lock unchanged | 4.26.0 |
| pytest | 9.0.2 | 9.2.0 |
| SSOT CLI / test support | legacy lock unchanged | Click 8.5.1; pytest-cov 7.0.0 |

The dedicated environment is created outside the working tree, installed with:

```bash
python3.12 -m venv /path/to/ssot-env
source /path/to/ssot-env/bin/activate
pip install -r requirements-linkml.txt
pip install --no-deps .
```

All seven qualified pins are exact; Click and pytest-cov are additionally pinned for the CLI and existing pytest coverage configuration. The default package metadata intentionally continues to describe legacy dependencies, so a blanket `pip check` of the no-deps SSOT installation is not an assertion that legacy metadata is satisfied. The qualified pipeline runs without pandas or SeMPyRO. CLI imports are lazy by command; existing patchable legacy names remain available. This separate installation recipe is explicit in the README and is the intended temporary boundary until SeMPyRO updates its Pydantic requirement.

### Action and CI

- The composite action retains the original Excel input definitions, default values, Java/uv setup and generation shell commands in Excel mode. New `mode` defaults to `excel`; invalid mode/command/strict values fail before executing pipeline steps.
- LinkML mode selects Python 3.12, installs the pinned requirements and package with `--no-deps` into a temporary venv, and uses the installed console script. Check validates/lints the root and committed exports before sync check. Write synchronizes first then validates/lints fresh exports. Package builds first then validates/lints the packaged exports. Relative package output paths are resolved against metadata-root. Strict manifest checking applies only to check mode.
- Legacy PR matrix (Python 3.10–3.13, Java 17 and ordinary installation) remains, with the new SSOT test module excluded because it requires the qualified environment. A separate PR job installs the SSOT stack and runs its standalone tests.
- PyYAML parsing and `bash -n` on all action shell steps passed; original Excel input definitions and original generation body compared equal to the base. Existing action-test/release workflows unchanged. GitHub-hosted CI/action execution was not performed; CLI, dependency installation, validation/lint and tests were exercised locally.

## 3. Backward compatibility

The default legacy environment was installed from the untouched lock using uv. The original 273 tests passed before edits, and all 273 passed again after integration in that same environment. Existing test files and legacy modules/inputs (including FDP base Properties.yaml) are unchanged. All seven legacy CLI help commands were also exercised successfully in the SSOT environment without importing pandas or SeMPyRO, demonstrating independent command registration; legacy execution is supported in the legacy environment, not claimed in the SSOT-only one.

## 4. Verification

All CLI executions below ran through the installed entrypoint from outside the two repository working trees. The reference integration test invokes the individual subprocesses in an isolated pytest temporary directory. Abbreviations: `CLI` = qualified venv's metadata-automation executable; `REF` = read-only checkout of the authorized tree; `TMP` = external pytest temporary directory.

| Command / check | Exit | Verified result |
|---|---:|---|
| Original legacy `python -m pytest -v tests` (before change) | 0 | 273 passed, 0 failed, 0 skipped; 31.12 s |
| Legacy `python -m pytest -v tests --ignore=tests/test_linkml_pipeline.py` | 0 | 273 passed, 0 failed, 0 skipped; 28.02 s |
| SSOT `python -m pip install -r requirements-linkml.txt` then `python -m pip install --no-deps .` | 0 | Installed metadata-automation 1.1.0; no SeMPyRO/pandas |
| `python -m build --outdir <scratch>/dist` | 0 | Wheel + source distribution; exact schema bytes in each; requirements file in sdist |
| `CLI linkml --help` and each subcommand's help | 0 | All four registered; legacy help intact |
| Standalone `python -m pytest -v tests/test_linkml_pipeline.py` with reference env unset | 0 | 16 passed, 0 failed, 1 intentional skip; 10.33 s |
| `HEALTH_RI_METADATA_ROOT=REF python -m pytest -v -s tests/test_linkml_pipeline.py` | 0 | 17 passed, 0 failed, 0 skipped; 66.77 s |
| `PYTHONHASHSEED=0 CLI linkml package --root REF --output-dir TMP/seed0` | 0 | Complete 31-file build |
| `PYTHONHASHSEED=321 CLI linkml package --root REF --output-dir TMP/seed321` | 0 | 31/31 files byte-identical across seeds |
| Compare output to REF | 0 | 30/30 derived artifacts byte-identical; manifest structurally AND byte identical (7/7 manifest toolchain versions match) |
| `CLI linkml sync --root REF --check` | 0 | All committed files in sync |
| `CLI linkml sync --root REF --check --strict-manifest-bytes` | 0 | 31/31 exact byte check |
| One-byte alteration of the scratch dataset piece; `CLI linkml sync --root TMP/scratch-drift --check` | 1 (expected) | Exact path reported; original unchanged |
| `linkml validate SCHEMA` (root, consolidated-reference, derived-fdp) | 0 × 3 | No issues found |
| `linkml lint --config REF/.linkmllint.yaml --format json SCHEMA` (same three) | 0 × 3 | `[]` |

The 30 comparable artifacts comprise 19 per-class pieces, 7 FDP bundles, 1 combined validation graph, Properties.yaml and 2 LinkML YAML exports. The manifest is the 31st file. All 27 Turtle graphs retain the previously verified 4,631 total shape triples (including lists), and the package pipeline re-validates meta-SHACL and resolution invariants.

### Standalone test coverage

| Test coverage | Count |
|---|---:|
| Installed JSON Schema contents/validation, including external cwd | 1 |
| LinkML subcommand help | 4 |
| Legacy help and lazy imports | 1 |
| Self-contained PoC composition/generation, reference-vs-FDP isolation, named shapes, explicit bundled schema override, meta-SHACL | 1 |
| Invalid profile and vocabulary rejected before outputs | 2 |
| Non-empty output refused; PoC scope refused | 2 |
| Invalid sync mode/strict flag combinations | 3 |
| Action YAML structure and shell syntax | 1 |
| Type-sensitive manifest drift guard | 1 |
| Optional full reference integration | 1 |
| **Total** | **17** |

The PoC fixture follows the same modular prefix-resolution ordering as the canonical model so LinkML's bundled `linkml:types` schema does not supersede the published `https://schema.org/` namespace. The production resolver was not relaxed.

Verbatim final pytest summaries:

```
============================= 273 passed in 31.12s =============================
============================= 273 passed in 28.02s =============================
======================== 16 passed, 1 skipped in 10.33s ========================
======================== 17 passed in 66.77s (0:01:06) =========================
```

Verbatim integration assertions/output excerpts:

```
31/31 cross-seed identical; 30/30 reference artifacts identical; manifest structurally equal; toolchain identical: True
Drift rejected: byte drift: Formalisation(shacl)/Core/PiecesShape/hrishapes-dataset.ttl
```

### Scope and follow-up

Step 5B is complete on the forks, with the approved two-environment compatibility boundary. No upstream change, documentation-repository change, live deployment, or release publication was made. Once both migration PRs have been reviewed and merged, the metadata repository's CI can optionally use the reviewed/pinned automation action in LinkML check mode instead of invoking the local scripts; this is a separate coordination decision. Track 2 (metadata documentation) remains deferred.
