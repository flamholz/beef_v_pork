"""Download step: checksum verification and zip extraction (no network)."""
import io
import zipfile

import pytest

from lifehist.download import ChecksumError, download, sha256


def _url(path):
    return path.as_uri()


def test_plain_file_verified_and_written(tmp_path):
    src = tmp_path / 'src.txt'
    src.write_bytes(b'a\tb\n1\t2\n')
    out = tmp_path / 'out' / 'data.txt'
    download(_url(src), str(out), sha256(b'a\tb\n1\t2\n'))
    assert out.read_bytes() == b'a\tb\n1\t2\n'


def test_zip_member_extracted_and_checksummed(tmp_path):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w') as zf:
        zf.writestr('anage_data.txt', 'species\n')
        zf.writestr('release.html', '<html/>')
    src = tmp_path / 'dataset.zip'
    src.write_bytes(buf.getvalue())
    out = tmp_path / 'anage_data.txt'
    download(_url(src), str(out), sha256(b'species\n'), member='anage_data.txt')
    assert out.read_bytes() == b'species\n'


def test_checksum_mismatch_raises_and_writes_nothing(tmp_path):
    src = tmp_path / 'src.txt'
    src.write_bytes(b'changed upstream')
    out = tmp_path / 'data.txt'
    with pytest.raises(ChecksumError, match='source has changed'):
        download(_url(src), str(out), sha256(b'original'))
    assert not out.exists()


def test_config_downloads_feed_raw_paths(cfg):
    # Every downloaded dataset is one the pipeline reads, under data/downloads/.
    for db, spec in cfg['downloads'].items():
        assert cfg['raw'][db].startswith('data/downloads/')
        assert len(spec['sha256']) == 64
