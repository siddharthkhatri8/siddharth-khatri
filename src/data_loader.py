
import pandas as pd
from pathlib import Path


def load_csv(file_path):
    """
    Load a CSV dataset.

    Args:
        file_path: Path to CSV file.

    Returns:
        pandas DataFrame
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    try:
        data = pd.read_csv(file_path)
        print(f"Successfully loaded: {file_path}")

        return data

    except Exception as error:
        raise ValueError(
            f"Error loading dataset: {error}"
        )


def explore_data(data):
    """Display basic dataset information."""

    print("\nDataset Preview:")
    print(data.head())

    print("\nDataset Information:")
    print(data.info())

    print("\nMissing Values:")
    print(data.isnull().sum())

    print("\nDataset Shape:")
    print(data.shape)
