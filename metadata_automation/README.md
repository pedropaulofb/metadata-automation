# Automation package

[cli.py](cli.py) exposes the installed `metadata-automation` console script and imports each pipeline's dependencies on demand.

- [linkml/](linkml/): qualified SSOT composition, generation, packaging and synchronization; also contains the existing Excel-to-LinkML creator for legacy SeMPyRO.
- [excel_prep/](excel_prep/): legacy Excel preparation and FDP adaptation.
- [shaclplay/](shaclplay/): legacy SHACLPlay workbook conversion.
- [fdp/](fdp/): legacy FDP properties and SHACL assembly.
- [sempyro/](sempyro/): legacy Python model generation and inheritance inspection.

Use separate installations for the two workflows as documented in the [repository guide](../README.md).
