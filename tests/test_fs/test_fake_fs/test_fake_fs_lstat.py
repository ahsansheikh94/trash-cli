import errno

import pytest

from tests.support.put.fake_fs.fake_fs import FakeFs


class TestFakeFsLstat:
    def setup_method(self):
        self.fs = FakeFs()

    def test_succeeds_for_an_existing_file(self):
        self.fs.write_file('/file', 'contents')

        self.fs.lstat('/file')

    def test_raises_enoent_for_a_missing_path(self):
        with pytest.raises(OSError) as excinfo:
            self.fs.lstat('/missing')

        assert excinfo.value.errno == errno.ENOENT

    def test_raises_enotdir_when_a_parent_is_a_file(self):
        self.fs.write_file('/a-file', 'contents')

        with pytest.raises(OSError) as excinfo:
            self.fs.lstat('/a-file/child')

        assert excinfo.value.errno == errno.ENOTDIR

    def test_raises_eacces_when_the_parent_cannot_be_searched(self):
        self.fs.mkdir('/locked')
        self.fs.write_file('/locked/file', 'contents')
        self.fs.chmod('/locked', 0o000)

        with pytest.raises(OSError) as excinfo:
            self.fs.lstat('/locked/file')

        assert excinfo.value.errno == errno.EACCES

    def test_does_not_need_search_permission_on_the_last_component(self):
        self.fs.mkdir('/locked')
        self.fs.chmod('/locked', 0o000)

        self.fs.lstat('/locked')
