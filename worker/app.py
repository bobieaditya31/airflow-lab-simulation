import hashlib
import logging
import pandas as pd
import sys
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

logger = logging.getLogger(__name__)

INPUT_FILE = "/data/employee.csv"
OUTPUT_DIR = "/output"
OUTPUT_FILE = f"{OUTPUT_DIR}/result.csv"

SECRET_FILE = "/secrets/TOKEN_KEY"


def load_token_key():

    if not Path(SECRET_FILE).exists():
        logger.error(
            f"Secret file not found: {SECRET_FILE}"
        )
        sys.exit(1)

    token = Path(
        SECRET_FILE
    ).read_text().strip()

    if not token:
        logger.error(
            "TOKEN_KEY is empty"
        )
        sys.exit(1)

    return token


TOKEN_KEY = load_token_key()


def tokenize(value):

    raw = f"{value}{TOKEN_KEY}"

    return hashlib.sha256(
        raw.encode()
    ).hexdigest()


def process_csv():

    logger.info(
        "Starting data extraction simulation"
    )

    if not Path(INPUT_FILE).exists():
        logger.error(
            f"Input file not found: {INPUT_FILE}"
        )
        sys.exit(1)

    df = pd.read_csv(INPUT_FILE)

    logger.info(
        f"Rows loaded: {len(df)}"
    )

    if "email" in df.columns:

        logger.info(
            "Tokenizing email column"
        )

        df["email"] = (
            df["email"]
            .fillna("")
            .astype(str)
            .apply(tokenize)
        )

    else:
        logger.warning(
            "email column not found"
        )

    Path(
        OUTPUT_DIR
    ).mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    logger.info(
        f"Output written: {OUTPUT_FILE}"
    )

    logger.info(
        f"Total rows processed: {len(df)}"
    )

    logger.info(
        "Job completed successfully"
    )


if __name__ == "__main__":

    try:
        process_csv()

    except Exception as err:

        logger.exception(
            f"Job failed: {err}"
        )

        sys.exit(1)
