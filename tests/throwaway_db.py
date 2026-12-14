"""Imported first by every test module, so no test can reach the real users.db."""

import os
import tempfile

os.environ["EASYHIRE_DB"] = os.path.join(tempfile.mkdtemp(prefix="easyhire-tests-"), "tests.db")
