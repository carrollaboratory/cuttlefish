# cuttlefish
Transform OMOP schema from a CSV to TDR schema in JSON.

## Running the script
`uv run cuttle -s [source/file/path] -o [output/file/path]`

Example:

`uv run cuttle -s source/OMOP_file.csv -o output/OMOP_file.json`


#### Potential process for generating TDR schema for validation 
The OMOP schema is extracted into the [OHDSI Data Quality Dashboard](https://github.com/OHDSI/DataQualityDashboard) for validation. The validation details of what is important and what should fail need to be defined in a config file. If the schema passes, we can move forward to saving the OMOP files into the TDR schema. If the data does not validate, changes need to be made until it passes validation before saving to the TDR schema.

The [pre-pipeline-validator](https://github.com/carrollaboratory/pre-pipeline-validator) could be a simpler option if the goal is only to validate the column names.
