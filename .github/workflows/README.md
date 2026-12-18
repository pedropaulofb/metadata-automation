# GitHub Actions workflows

- [pull-request.yml](pull-request.yml): legacy test matrix on Python 3.10–3.13 (with Java) and a separate Python 3.12 LinkML SSOT test job.
- [action-test.yml](action-test.yml): exercises the backward-compatible Excel-mode composite action on the committed example workbook.
- [release.yml](release.yml): verifies that a release tag matches the package version and creates the GitHub release.

See the [repository guide](../../README.md) for running the two suites locally.
