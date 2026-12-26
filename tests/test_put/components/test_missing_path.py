import errno

from trashcli.put.fs.missing_path import is_missing_path_error


class TestMissingPath:
    def test_enoent_is_missing(self):
        error = OSError(errno.ENOENT, 'No such file or directory')

        assert is_missing_path_error(error) is True

    def test_enotdir_is_missing(self):
        error = OSError(errno.ENOTDIR, 'Not a directory')

        assert is_missing_path_error(error) is True

    def test_eacces_is_not_missing(self):
        error = OSError(errno.EACCES, 'Permission denied')

        assert is_missing_path_error(error) is False
