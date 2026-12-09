import io_utils


def roundtrip(path, text):
    io_utils.write_text(path, text)
    return io_utils.read_text(path)
