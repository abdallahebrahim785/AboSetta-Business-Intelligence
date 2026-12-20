
import argparse
import ast
import json
import logging
from datetime import datetime
from pathlib import Path

import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent.parent
INPUT_DIR = PROJECT_DIR / "AboSetta_Clean_Datasets"
DEFAULT_OUTPUT_DIR = PROJECT_DIR / "data" / "processed"
LOG_DIR = PROJECT_DIR / "logs"

NULL_SENTINEL = "__ABOSETTA_NULL_VALUE__"

PHONE_COLUMNS = {
    "customers": ["phone"],
    "suppliers": ["phone"],
    "invoices": ["customerPhone"],
}

DATE_COLUMNS = {
    "invoices": ["date"],
    "supplierPurchases": ["date", "invoiceDate"],
}

DATETIME_COLUMNS = {
    "invoices": ["createdAt", "updatedAt", "cancelledAt"],
    "supplierPurchases": ["createdAt", "updatedAt", "cancelledAt"],
}

NESTED_COLUMNS = {
    "customers": ["addresses"],
    "invoices": ["items", "payments", "proofs", "versions"],
    "supplierPurchases": ["items", "payments"],
    "returns": ["replacementItems", "returnedItems"],
    "settings": ["versions"],
}


def setup_logging():
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    log_path = LOG_DIR / (
        f"etl_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
    )

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=[
            logging.FileHandler(log_path, encoding="utf-8"),
            logging.StreamHandler()
        ],
        force=True
    )

    return log_path


def parse_nested_value(value):
    if not isinstance(value, str):
        return value

    stripped = value.strip()

    if not stripped:
        return value

    parsed = None

    try:
        parsed = json.loads(stripped)
    except (json.JSONDecodeError, TypeError):
        try:
            parsed = ast.literal_eval(stripped)
        except (ValueError, SyntaxError):
            return value

    if isinstance(parsed, (list, dict)):
        return parsed

    return value


def serialize_nested_value(value):
    if isinstance(value, (list, dict)):
        return json.dumps(value, ensure_ascii=False)

    return value


def extract():
    if not INPUT_DIR.exists():
        raise FileNotFoundError(f"Input directory not found: {INPUT_DIR}")

    csv_files = sorted(INPUT_DIR.glob("*_clean.csv"))

    if not csv_files:
        raise FileNotFoundError("No cleaned CSV files were found.")

    tables = {}

    for file_path in csv_files:
        table_name = file_path.stem.replace("_clean", "")

        df = pd.read_csv(
            file_path,
            encoding="utf-8-sig",
            keep_default_na=False,
            na_values=[NULL_SENTINEL]
        )

        tables[table_name] = df
        logging.info(
            "Extracted %s: %s rows, %s columns",
            table_name, len(df), len(df.columns)
        )

    logging.info(
        "Extraction completed: %s tables, %s total rows",
        len(tables),
        sum(len(df) for df in tables.values())
    )

    return tables



def transform(tables):
    transformed = {}

    parse_nested_columns = {
        "invoices": ["items", "payments", "versions"],
        "supplierPurchases": ["payments"],
    }

    for table_name, source_df in tables.items():
        df = source_df.copy(deep=True)

        for column in PHONE_COLUMNS.get(table_name, []):
            if column in df.columns:
                df[column] = df[column].astype("string")

        for column in DATE_COLUMNS.get(table_name, []):
            if column in df.columns:
                df[column] = pd.to_datetime(
                    df[column],
                    format="mixed",
                    errors="coerce"
                ).dt.date

        for column in DATETIME_COLUMNS.get(table_name, []):
            if column in df.columns:
                df[column] = pd.to_datetime(
                    df[column],
                    format="mixed",
                    errors="coerce",
                    utc=True
                )

        for column in NESTED_COLUMNS.get(table_name, []):
            if column in df.columns:
                if column in parse_nested_columns.get(table_name, []):
                    df[column] = df[column].map(parse_nested_value)

                df[column] = df[column].map(serialize_nested_value)

        transformed[table_name] = df
        logging.info("Transformed %s", table_name)

    return transformed


def load(tables, output_dir):
    output_dir.mkdir(parents=True, exist_ok=True)

    for table_name, df in tables.items():
        output_path = output_dir / f"{table_name}_processed.parquet"

        df.to_parquet(
            output_path,
            index=False,
            engine="pyarrow"
        )

        logging.info("Saved %s", output_path.name)


def validate(tables, output_dir):
    results = []

    for table_name, original_df in tables.items():
        file_path = output_dir / f"{table_name}_processed.parquet"

        if not file_path.exists():
            raise FileNotFoundError(f"Missing output: {file_path.name}")

        loaded_df = pd.read_parquet(file_path, engine="pyarrow")

        structure_match = (
            len(original_df) == len(loaded_df)
            and len(original_df.columns) == len(loaded_df.columns)
            and list(original_df.columns) == list(loaded_df.columns)
        )

        results.append({
            "table": table_name,
            "rows": len(loaded_df),
            "columns": len(loaded_df.columns),
            "structure_match": structure_match
        })

        if not structure_match:
            raise ValueError(
                f"Validation failed for {table_name}"
            )

        logging.info("Validated %s", table_name)

    results_df = pd.DataFrame(results)

    logging.info(
        "Validation completed: %s/%s tables passed",
        results_df["structure_match"].sum(),
        len(results_df)
    )

    return results_df


def main():
    parser = argparse.ArgumentParser(description="AboSetta ETL Pipeline")

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Directory for processed Parquet files"
    )

    args = parser.parse_args()

    log_path = setup_logging()

    logging.info("Starting AboSetta ETL Pipeline")

    extracted = extract()
    transformed = transform(extracted)

    load(transformed, args.output_dir)
    validation = validate(transformed, args.output_dir)

    print("\nETL Validation Summary")
    print(validation.to_string(index=False))

    print(f"\nTables processed: {len(validation)}")
    print(f"Rows processed: {validation['rows'].sum()}")
    print(f"All validations passed: {validation['structure_match'].all()}")
    print(f"Output directory: {args.output_dir}")
    print(f"Log file: {log_path}")


if __name__ == "__main__":
    main()
