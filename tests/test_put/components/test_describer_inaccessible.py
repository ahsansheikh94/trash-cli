import os

import pytest

from tests.support.dirs.temp_dir import temp_dir_fixture
from tests.support.fs.unreadable import unreadable_fixture
from tests.support.fs_fixture import real_fs_fixture
from trashcli.put.describer import Describer

fs = real_fs_fixture
temp_dir = temp_dir_fixture
unreadable = unreadable_fixture


@pytest.mark.slow
@pytest.mark.skipif(hasattr(os, 'geteuid') and os.geteuid() == 0,
                    reason="root can search directories regardless of mode")
class TestDescriberInaccessible:
    def test_name_for_a_file_in_an_unsearchable_directory(
            self, fs, temp_dir, unreadable):
        locked = temp_dir / 'locked'
        fs.mkdir(locked)
        fs.write_file(locked / 'file', 'contents')
        unreadable.chmod(locked, 0o000)

        describer = Describer(fs)

        assert "not accessible" == describer.describe(locked / 'file')
