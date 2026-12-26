import os

import pytest

from tests.support.dirs.temp_dir import temp_dir_fixture
from tests.support.fs.unreadable import unreadable_fixture
from tests.support.fs_fixture import real_fs_fixture
from tests.test_put.cmd.e2e.run_trash_put import run_trash_put
from trashcli.lib.exit_codes import EX_IOERR
from trashcli.lib.exit_codes import EX_OK

fs = real_fs_fixture
temp_dir = temp_dir_fixture
unreadable = unreadable_fixture


@pytest.mark.slow
@pytest.mark.skipif(hasattr(os, 'geteuid') and os.geteuid() == 0,
                    reason="root can search directories regardless of mode")
class TestOnInaccessibleFile:
    def test_fails_when_the_parent_cannot_be_searched(self, temp_dir, fs,
                                                      unreadable):
        self._make_locked_file(temp_dir, fs, unreadable, 0o000)

        result = run_trash_put(temp_dir, ['locked/file'])

        unreadable.make_readable()
        assert (result.combined() ==
                ["trash-put: cannot trash not accessible 'locked/file'\n",
                 EX_IOERR])
        assert fs.path_exists(temp_dir / 'locked' / 'file')

    def test_force_does_not_hide_an_unsearchable_parent(self, temp_dir, fs,
                                                        unreadable):
        self._make_locked_file(temp_dir, fs, unreadable, 0o600)

        result = run_trash_put(temp_dir, ['-f', 'locked/file'])

        unreadable.make_readable()
        assert (result.combined() ==
                ["trash-put: cannot trash not accessible 'locked/file'\n",
                 EX_IOERR])
        assert fs.path_exists(temp_dir / 'locked' / 'file')

    def test_missing_path_is_still_non_existent(self, temp_dir):
        result = run_trash_put(temp_dir, ['non-existent'])
        assert (result.combined() ==
                ["trash-put: cannot trash non existent 'non-existent'\n",
                 EX_IOERR])

    def test_force_still_ignores_a_missing_path(self, temp_dir):
        result = run_trash_put(temp_dir, ['-f', 'non-existent'])
        assert result.combined() == ['', EX_OK]

    @staticmethod
    def _make_locked_file(temp_dir, fs, unreadable, mode):
        locked = temp_dir / 'locked'
        fs.mkdir(locked)
        fs.touch(locked / 'file')
        unreadable.chmod(locked, mode)
