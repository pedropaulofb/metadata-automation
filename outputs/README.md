# Legacy generated examples

The committed examples illustrate the Excel-based pipeline and are retained for backward compatibility and comparison. They are not authoritative model inputs, nor are they the generated distribution of the canonical LinkML SSOT.

- [shaclplay/](shaclplay/): SHACLPlay Excel files.
- [shacl_shapes/](shacl_shapes/): example SHACL Turtle files.
- [linkml/](linkml/): example LinkML schemas generated for SeMPyRO.
- [sempyro_classes/](sempyro_classes/): example Python/Pydantic classes.

The [example script](../generate_example_outputs.sh) exercises legacy SHACL generation. For the current model, use `metadata-automation linkml package` into an absent or empty output directory, or `linkml sync` against the metadata repository. Do not treat files in this directory as the canonical distribution.
