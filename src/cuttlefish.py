import csv
import json
import logging
from argparse import ArgumentParser
from collections import defaultdict
from pathlib import Path

logger = logging.getLogger(__name__)


def parse_yes_no(value: str) -> bool | None:
    """Convert an yes/no value to True, False, or None."""
    normalized_val = value.strip().lower()
    if normalized_val in {"yes", "true"}:
        return True
    if normalized_val in {"no", "false"}:
        return False
    if normalized_val == "":
        return None


def transform_column(row: dict):
    """Transform one OMOP csv row into a TDR column."""
    return {
        "name": row["cdmFieldName"],
        "dataType": row["cdmDatatype"],
        "array_of": False,  # Assuming false for now
        "required": parse_yes_no(row["isRequired"]),
    }


def transform_relationship(row: dict):
    """Transform OMOP foreign key row into a TDR relationship."""
    return {
        "name": row["fkDomain"],
        "from": {"table": row["cdmTableName"], "column": row["cdmFieldName"]},
        "to": {"table": row["fkTableName"], "column": row["fkFieldName"]},
    }


def transform(source: Path, output: Path):
    """Ingests OMOP schema and saves to TDR schema.
    Accepts args:
        source: The filepath to the source OMOP csv files.
        output: Location of where to save the output TDR schema files.
    """
    columns_by_table = defaultdict(list)
    primary_keys = defaultdict(list)
    relationships = []

    with open(source, newline="", encoding="utf-8") as omop_file:
        reader = csv.DictReader(omop_file)
        for row in reader:
            table_name = row["cdmTableName"]
            columns_by_table[row["cdmTableName"]].append(transform_column(row))

            if row["isPrimaryKey"].strip().lower() in {"yes", "true"}:
                primary_keys[table_name].append(row["cdmFieldName"])
            if parse_yes_no(row["isForeignKey"]):
                relationships.append(transform_relationship(row))

    schema = {
        "id": "string",
        "name": "string",
        "description": "string",
        "createdDate": "timestamp",
        "consentCode": "string",
        "source": "string",
        "tables": [
            {
                "name": table_name,
                "columns": columns,
                "primaryKey": primary_keys[table_name],
                "partitionMode": "none",
                "datePartitionOptions": None,
                "intPartitionOptions": None,
                "rowCount": "integer",
            }
            for table_name, columns in columns_by_table.items()
        ],
        "relationships": relationships,
    }

    with open(output, "w", encoding="utf-8") as result:
        json.dump(schema, result, indent=2)


def exec():
    parser = ArgumentParser(
        prog="cuttlefish",
        description="""Transforming data from OMOP schema to TDR schema.""",
    )
    parser.add_argument(
        "-log",
        "--log-level",
        choices=["NOTSET", "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"],
        default="INFO",
        help="Logging level tolerated (default is INFO)",
    )
    parser.add_argument(
        "-s",
        "--source",
        required=True,
        type=Path,
        help="The path to the OMOP csv file.",
    )
    parser.add_argument(
        "-o",
        "--output",
        required=True,
        type=Path,
        help="The path of the transformed JSON file.",
    )

    args = parser.parse_args()
    transform(source=args.source, output=args.output)


if __name__ == "__main__":
    exec()
