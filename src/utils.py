
import os
import logging


def setup_logger(name="project"):
    """Create a reusable project logger."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

    return logging.getLogger(name)


def ensure_directory(directory):
    """Create a directory if it does not exist."""

    os.makedirs(directory, exist_ok=True)


def print_section(title):
    """Print a formatted section heading."""

    print("\n" + "=" * 50)
    print(title.upper())
    print("=" * 50)
