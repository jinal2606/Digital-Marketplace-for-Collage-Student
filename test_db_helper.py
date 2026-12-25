import os
import shutil
import tempfile
import database


class IsolatedTestDB:
    """Manage an isolated temporary SQLite database for automated test suites."""

    def __init__(self):
        self._tmpdir = None
        self._orig_env_db = None
        self._orig_db_path = database.DB_PATH

    def setup(self):
        self._orig_env_db = os.environ.get('MARKETPLACE_DB_PATH')
        self._orig_db_path = database.DB_PATH
        self._tmpdir = tempfile.mkdtemp(prefix='cm_test_db_')
        test_db_path = os.path.join(self._tmpdir, 'test_marketplace.db')
        os.environ['MARKETPLACE_DB_PATH'] = test_db_path
        database.DB_PATH = test_db_path
        database.seed_db()
        return test_db_path

    def teardown(self):
        database.DB_PATH = self._orig_db_path
        if self._orig_env_db is None:
            os.environ.pop('MARKETPLACE_DB_PATH', None)
        else:
            os.environ['MARKETPLACE_DB_PATH'] = self._orig_env_db
        if self._tmpdir and os.path.isdir(self._tmpdir):
            shutil.rmtree(self._tmpdir, ignore_errors=True)
        self._tmpdir = None
