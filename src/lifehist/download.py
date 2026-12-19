"""Download a raw dataset and check it against a pinned SHA-256 checksum.

The checksum is of the file the pipeline reads (for a zip, the extracted
member), so a silent update at the source stops the pipeline rather than
quietly changing results.
"""
import hashlib
import io
import os
import tempfile
import urllib.request
import zipfile

USER_AGENT = 'lifehist-pipeline (python urllib)'


class ChecksumError(RuntimeError):
    pass


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def fetch(url, timeout=120):
    req = urllib.request.Request(url, headers={'User-Agent': USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def extract(data, member=None):
    """Return data unchanged, or one member of a zip archive."""
    if member is None:
        return data
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        return zf.read(member)


def download(url, out, expected_sha256, member=None):
    """Fetch url (extracting member from a zip), verify, and write out atomically."""
    data = extract(fetch(url), member)
    got = sha256(data)
    if got != expected_sha256:
        raise ChecksumError(
            f'{url}{"#" + member if member else ""}: sha256 {got}, expected '
            f'{expected_sha256}. The source has changed; check what changed '
            f'before updating the checksum in config.yaml.')
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(os.path.abspath(out)))
    with os.fdopen(fd, 'wb') as fh:
        fh.write(data)
    os.replace(tmp, out)
    return got
