from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from src.config.settings import REQUIRED_COLUMNS
from src.utils.io_utils import read_csv
from src.utils.validation import assert_required_columns


@dataclass
class RawTables:
    movies_metadata: pd.DataFrame
    genres: pd.DataFrame
    production_companies: pd.DataFrame
    production_countries: pd.DataFrame
    spoken_languages: pd.DataFrame


def load_raw_tables(data_raw_dir: Path) -> RawTables:
    files = {
        "movies_metadata": data_raw_dir / "movies_metadata.csv",
        "genres": data_raw_dir / "genres.csv",
        "production_companies": data_raw_dir / "production_companies.csv",
        "production_countries": data_raw_dir / "production_countries.csv",
        "spoken_languages": data_raw_dir / "spoken_languages.csv",
    }

    tables: dict[str, pd.DataFrame] = {}
    for name, path in files.items():
        df = read_csv(path)
        assert_required_columns(name, df, REQUIRED_COLUMNS[name])
        tables[name] = df

    return RawTables(
        movies_metadata=tables["movies_metadata"],
        genres=tables["genres"],
        production_companies=tables["production_companies"],
        production_countries=tables["production_countries"],
        spoken_languages=tables["spoken_languages"],
    )
