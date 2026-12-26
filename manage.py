import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from django.core.management import execute_from_command_line


if __name__ == '__main__':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'register.settings')
    if sys.argv[1:2] == ['test'] and not os.environ.get('LAB_TEST_DATABASE_PATH'):
        with TemporaryDirectory(prefix='equipment-test-') as directory:
            os.environ['LAB_TEST_DATABASE_PATH'] = str(Path(directory) / 'tests.sqlite3')
            execute_from_command_line(sys.argv)
    else:
        execute_from_command_line(sys.argv)
