import errno
import os

from six import StringIO

from tests.support.put.dummy_clock import FixedClock
from tests.support.put.dummy_clock import jan_1st_2024
from tests.support.put.fake_fs.failing_fake_fs import FailingFakeFs
from tests.support.put.fake_random import FakeRandomInt
from tests.test_put.support.recording_backend import RecordingBackend
from tests.test_put.support.result import Result
from trashcli.lib.exit_codes import EX_IOERR
from trashcli.lib.exit_codes import EX_OK
from trashcli.lib.my_input import HardCodedInput
from trashcli.put.main import make_cmd
from trashcli.put.parser import ensure_int


class FsWithFailingLstat(FailingFakeFs):
    def __init__(self):
        super(FsWithFailingLstat, self).__init__()
        self._lstat_errno_by_path = {}

    def fail_lstat(self, path, errno_value):
        self._lstat_errno_by_path[path] = errno_value

    def lstat(self, path):
        errno_value = self._lstat_errno_by_path.get(path)
        if errno_value is None:
            errno_value = self._lstat_errno_by_path.get(self._join_cwd(path))
        if errno_value is not None:
            raise OSError(errno_value, os.strerror(errno_value), path)
        return super(FsWithFailingLstat, self).lstat(path)


class TestPutInaccessiblePath:
    def setup_method(self):
        self.fs = FsWithFailingLstat()
        self.user_input = HardCodedInput('y')
        self.randint = FakeRandomInt([])

    def test_reports_not_accessible_when_lstat_fails_with_eacces(self):
        self.fs.make_file_and_dirs('/locked/file')
        self.fs.fail_lstat('/locked/file', errno.EACCES)

        result = self.run_cmd(['trash-put', '/locked/file'])

        assert result.exit_code_and_stderr() == [
            EX_IOERR,
            ["trash-put: cannot trash not accessible '/locked/file'"]]
        assert self.fs.path_exists('/locked/file')

    def test_force_does_not_ignore_eacces(self):
        self.fs.make_file_and_dirs('/locked/file')
        self.fs.fail_lstat('/locked/file', errno.EACCES)

        result = self.run_cmd(['trash-put', '-f', '/locked/file'])

        assert result.exit_code_and_stderr() == [
            EX_IOERR,
            ["trash-put: cannot trash not accessible '/locked/file'"]]
        assert self.fs.path_exists('/locked/file')

    def test_unsearchable_parent_is_reported_as_not_accessible(self):
        self.fs.makedirs('/locked', 0o755)
        self.fs.touch('/locked/file')
        self.fs.chmod('/locked', 0o000)

        result = self.run_cmd(['trash-put', '/locked/file'])

        assert result.exit_code_and_stderr() == [
            EX_IOERR,
            ["trash-put: cannot trash not accessible '/locked/file'"]]

    def test_force_does_not_ignore_an_unsearchable_parent(self):
        self.fs.makedirs('/locked', 0o755)
        self.fs.touch('/locked/file')
        self.fs.chmod('/locked', 0o600)

        result = self.run_cmd(['trash-put', '-f', '/locked/file'])

        assert result.exit_code_and_stderr() == [
            EX_IOERR,
            ["trash-put: cannot trash not accessible '/locked/file'"]]

    def test_missing_path_is_still_reported_as_non_existent(self):
        result = self.run_cmd(['trash-put', 'non-existent'])

        assert result.exit_code_and_stderr() == [
            EX_IOERR,
            ["trash-put: cannot trash non existent 'non-existent'"]]

    def test_force_still_ignores_a_missing_path(self):
        result = self.run_cmd(['trash-put', '-f', 'non-existent'])

        assert result.exit_code_and_stderr() == [EX_OK, []]

    def test_path_under_a_regular_file_is_still_non_existent(self):
        self.fs.touch('/a-file')

        result = self.run_cmd(['trash-put', '/a-file/child'])

        assert result.exit_code_and_stderr() == [
            EX_IOERR,
            ["trash-put: cannot trash non existent '/a-file/child'"]]

    def test_force_still_ignores_a_path_under_a_regular_file(self):
        self.fs.touch('/a-file')

        result = self.run_cmd(['trash-put', '-f', '/a-file/child'])

        assert result.exit_code_and_stderr() == [EX_OK, []]

    def run_cmd(self, args):
        stderr = StringIO()
        backend = RecordingBackend(stderr)
        cmd = make_cmd(clock=FixedClock(jan_1st_2024()),
                       fs=self.fs,
                       user_input=self.user_input,
                       randint=self.randint,
                       backend=backend)
        exit_code = cmd.run_put(args, {"HOME": "/home/user"}, 123)
        return Result(stderr.getvalue().splitlines(), "",
                      ensure_int(exit_code), backend.collected())
