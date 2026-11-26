"""Isolate tests before collection imports application-level stores."""

import os
from tempfile import TemporaryDirectory

_directory = TemporaryDirectory(prefix="eristem-api-tests-")
_test_environment = {
    "DATABASE_URL": f"sqlite:///{_directory.name}/test.db",
    "APP_ENV": "development",
    "AYT_HISTORY_EXAM_PACK": "",
    "LOCAL_TUTOR_LLM_URL": "",
    "DEEPSEEK_COACH_ENABLED": "false",
    "DEEPSEEK_SOURCE_PROCESSING_AUTHORIZED": "false",
}
_previous_environment = {key: os.environ.get(key) for key in _test_environment}
os.environ.update(_test_environment)


def pytest_unconfigure(config):
    for key, previous in _previous_environment.items():
        if previous is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = previous
    _directory.cleanup()
