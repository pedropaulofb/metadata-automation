# LinkML pipeline

The qualified SSOT pipeline reads a metadata-repository checkout; its canonical model and generated artifacts are not maintained in this package.

| Module | Purpose |
|---|---|
| [compose_profile.py](compose_profile.py) | Validates profile/vocabulary contracts and composes isolated Reference and FDP exports |
| [generate_shacl.py](generate_shacl.py) | Generates named Health-RI SHACL shapes with the verified adapter |
| [package_artifacts.py](package_artifacts.py) | Packages the complete Core distribution and deterministic manifest |
| [sync_artifacts.py](sync_artifacts.py) | Writes or checks the committed derived artifacts |
| [schemas/](schemas/) | Bundled JSON Schema configuration contracts |
| [creator.py](creator.py) | **Legacy** Excel-to-LinkML conversion for the SeMPyRO command |

Use the qualified Python 3.12 environment from [requirements-linkml.txt](../../requirements-linkml.txt) for `linkml compose`, `generate`, `package` and `sync`. The legacy creator remains in the default Excel/SeMPyRO environment. See the [installation and CLI guide](../../README.md).
