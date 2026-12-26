import os

from trashcli.put.fs.missing_path import is_missing_path_error


class Describer:
    def __init__(self, fs):
        self.fs = fs

    def describe(self, path):
        """
        Return a textual description of the file pointed by this path.
        Options:
         - "symbolic link"
         - "directory"
         - "'.' directory"
         - "'..' directory"
         - "regular file"
         - "regular empty file"
         - "non existent"
         - "not accessible"
         - "entry"
        """
        try:
            self.fs.lstat(path)
        except OSError as e:
            if is_missing_path_error(e):
                return 'non existent'
            return 'not accessible'

        if self.fs.is_symlink(path):
            return 'symbolic link'
        elif self.fs.path_isdir(path):
            if path == '.':
                return 'directory'
            elif path == '..':
                return 'directory'
            else:
                if os.path.basename(path) == '.':
                    return "'.' directory"
                elif os.path.basename(path) == '..':
                    return "'..' directory"
                else:
                    return 'directory'
        elif self.fs.path_isfile(path):
            if self.fs.file_size(path) == 0:
                return 'regular empty file'
            else:
                return 'regular file'
        elif not self.fs.path_exists(path):
            return 'non existent'
        else:
            return 'entry'
