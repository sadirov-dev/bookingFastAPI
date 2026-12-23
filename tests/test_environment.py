import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class EnvironmentTests(unittest.TestCase):
    def run_code(self, code, **settings):
        env = os.environ.copy()
        env.pop("SECRET_KEY", None)
        env.pop("DATABASE_URL", None)
        env["PYTHON_DOTENV_DISABLED"] = "1"
        env["PYTHONPATH"] = str(ROOT)
        env.update(settings)
        with tempfile.TemporaryDirectory() as directory:
            return subprocess.run(
                [sys.executable, "-c", code],
                cwd=directory,
                env=env,
                capture_output=True,
                text=True,
            )

    def test_missing_signing_key_fails(self):
        result = self.run_code("import mysite.config")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Set SECRET_KEY", result.stderr)

    def test_short_signing_key_fails(self):
        result = self.run_code("import mysite.config", SECRET_KEY="too-short")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("at least 32 bytes", result.stderr)

    def test_runtime_key_is_used_for_signing(self):
        result = self.run_code(
            """
import os
from jose import jwt
from mysite.api.auth import create_access_token
token = create_access_token({"sub": "test-user"})
assert jwt.decode(token, os.environ["SECRET_KEY"], algorithms=["HS256"])["sub"] == "test-user"
""",
            SECRET_KEY=secrets.token_hex(32),
            DATABASE_URL="sqlite:///:memory:",
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_database_url_is_required(self):
        result = self.run_code(
            "import mysite.database.db", SECRET_KEY=secrets.token_hex(32)
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Set DATABASE_URL", result.stderr)


if __name__ == "__main__":
    unittest.main()
