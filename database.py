"""Where the account and guest tables are stored."""

import os
from pathlib import Path

# EASYHIRE_DB lets tests use a throwaway file.
AUTH_DB_PATH = Path(os.environ.get("EASYHIRE_DB") or Path(__file__).with_name("users.db"))
