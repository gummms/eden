"""Word rule and reader, shared by the CLI and the GUI (D001)."""

NOT_TEXT = "not UTF-8 or UTF-16 text"


def count_words(text):
    """Number of maximal runs of non-whitespace characters (str.isspace)."""
    return len(text.split())


def decode(data):
    """Decode bytes: UTF-8 BOM, then UTF-16 BOM (LE or BE), else strict UTF-8."""
    if data.startswith(b"\xef\xbb\xbf"):
        encoding = "utf-8-sig"
    elif data.startswith((b"\xff\xfe", b"\xfe\xff")):
        encoding = "utf-16"  # the codec reads the BOM and picks the byte order
    else:
        encoding = "utf-8"
    try:
        return data.decode(encoding)
    except UnicodeDecodeError:
        raise ValueError(NOT_TEXT) from None


def read_text(source):
    """Return text from a path, or from raw bytes. Raises OSError or ValueError; never prints or exits."""
    if isinstance(source, bytes):
        return decode(source)
    with open(source, "rb") as f:
        return decode(f.read())
