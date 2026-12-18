# Bundled SSOT configuration contracts

[fdp-profile.schema.json](fdp-profile.schema.json) validates the FDP profile and [vocabularies.schema.json](vocabularies.schema.json) validates vocabulary policy. The composer also checks cross-document semantic invariants.

These active JSON Schema contracts are packaged with the automation distribution and used by default; an explicit `--schema-dir` overrides them. Keep them aligned with the metadata repository's corresponding contracts and regression tests.
