"""Download and extract the exact trajectory members used in this project."""
import hashlib
import shutil
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen
from zipfile import ZipFile

DATA = Path(__file__).resolve().parent / "data"
ROOT = DATA / "MD_similations"
ARCHIVE = DATA / "MD_similations.zip"
URL = "https://zenodo.org/records/7722845/files/MD_similations.zip"
MD5 = "09ed2d660dcb22e8da81389cb29122c7"
ARRANGEMENTS = {"label1": "ATT225_ALX310", "label2": "ALX225_ATT310"}
STATES = ("inactive", "active")
RUNS = (1, 2, 3)


def topology_path(arrangement, state):
    return ROOT / ARRANGEMENTS[arrangement] / f"{state}_no_memb.pdb"


def trajectory_path(arrangement, state, run):
    suffix = "_alt" if arrangement == "label2" else ""
    return ROOT / ARRANGEMENTS[arrangement] / f"{state}_{run}{suffix}.xtc"


def verify(path):
    with path.open("rb") as stream:
        actual = hashlib.file_digest(stream, "md5").hexdigest()
    if actual != MD5:
        raise ValueError(f"{path.name} does not match the Zenodo checksum: {actual}")


@contextmanager
def staged_file(destination):
    """Replace one file only after its complete contents have been checked."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".fetch-", dir=destination.parent) as directory:
        staged = Path(directory) / destination.name
        yield staged
        staged.replace(destination)


def extract_member(archive, member):
    with staged_file(member) as staged:
        with archive.open(member.relative_to(DATA).as_posix()) as source, staged.open("wb") as target:
            # Reading to EOF also checks the ZIP member's CRC.
            shutil.copyfileobj(source, target)


def main():
    DATA.mkdir(exist_ok=True)
    if not ARCHIVE.exists():
        with staged_file(ARCHIVE) as staged:
            with urlopen(URL, timeout=90) as response, staged.open("wb") as target:
                shutil.copyfileobj(response, target)
            verify(staged)
    else:
        verify(ARCHIVE)
    members = [ROOT / "README.txt"]
    for arrangement in ARRANGEMENTS:
        for state in STATES:
            members.append(topology_path(arrangement, state))
            members.extend(trajectory_path(arrangement, state, run) for run in RUNS)
    with ZipFile(ARCHIVE) as archive:
        for member in members:
            extract_member(archive, member)
    print(f"Verified {ARCHIVE.name} and extracted {len(members)} files.")


if __name__ == "__main__":
    main()
