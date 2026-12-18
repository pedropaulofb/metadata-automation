# Regression tests

The default legacy environment runs the existing Excel preparation, SHACLPlay, FDP, SeMPyRO, CLI and utility tests. [test_linkml_pipeline.py](test_linkml_pipeline.py) runs separately in the qualified LinkML SSOT environment; it tests bundled contracts, CLI behavior, deterministic packaging, drift and fail-fast validation.

- [excel_prep/](excel_prep/): Excel preparation and FDP adaptation tests.
- [test_input/](test_input/): legacy regression input fixtures.
- [test_expected/](test_expected/): expected legacy outputs.
- [create_test_files.py](create_test_files.py): input fixture generator.

Run the legacy suite with `uv run pytest tests/ --ignore=tests/test_linkml_pipeline.py` (Java required for Turtle conversion). Run `pytest -v tests/test_linkml_pipeline.py` in the qualified SSOT environment; set `HEALTH_RI_METADATA_ROOT` to a read-only canonical metadata checkout to include cross-repository equivalence. See the [repository guide](../README.md) for installation.
