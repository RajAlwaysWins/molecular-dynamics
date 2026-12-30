from zipfile import ZIP_STORED, BadZipFile, ZipFile

import pytest

import fetch


def test_failed_member_crc_preserves_previous_complete_file(tmp_path, monkeypatch):
    monkeypatch.setattr(fetch, "DATA", tmp_path)
    member = tmp_path / "nested" / "coordinates.pdb"
    member.parent.mkdir()
    member.write_bytes(b"previous complete contents")
    payload = b"replacement data\n" * 10_000 + b"distinctive marker"
    archive_path = tmp_path / "input.zip"
    with ZipFile(archive_path, "w", compression=ZIP_STORED) as archive:
        archive.writestr("nested/coordinates.pdb", payload)
    archive_bytes = archive_path.read_bytes()
    with ZipFile(archive_path) as archive:
        fetch.extract_member(archive, member)
    assert member.read_bytes() == payload

    damaged = payload.replace(b"marker", b"broken")
    archive_path.write_bytes(archive_bytes.replace(payload, damaged))
    with ZipFile(archive_path) as archive, pytest.raises(BadZipFile, match="Bad CRC"):
        fetch.extract_member(archive, member)
    assert member.read_bytes() == payload
    assert not list(member.parent.glob(".fetch-*"))


def test_overlapping_writers_use_distinct_staging_paths(tmp_path):
    destination = tmp_path / "download.zip"
    with fetch.staged_file(destination) as first:
        first.write_bytes(b"first verified archive")
        with fetch.staged_file(destination) as second:
            assert first != second
            second.write_bytes(b"second verified archive")
            assert not destination.exists()
        assert destination.read_bytes() == b"second verified archive"
    assert destination.read_bytes() == b"first verified archive"
    assert not list(tmp_path.glob(".fetch-*"))
