import fileio


def roundtrip(path, text):
    fileio.write_text(path, text)
    return fileio.read_text(path)
