import errno


def is_missing_path_error(error):
    # type: (OSError) -> bool
    return error.errno in (errno.ENOENT, errno.ENOTDIR)
