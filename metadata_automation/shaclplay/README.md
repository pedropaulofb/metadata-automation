# Legacy SHACLPlay conversion

[converter.py](converter.py) converts metadata workbook information into SHACLPlay-compatible worksheets using the legacy [template](../../inputs/shacls/shaclplay-template.xlsx). [utils.py](utils.py) supplies conversion helpers; [vocab_mappings.py](vocab_mappings.py) handles legacy controlled-vocabulary mappings.

The separate canonical LinkML pipeline uses the model's vocabulary policy and SHACL adapter instead.
