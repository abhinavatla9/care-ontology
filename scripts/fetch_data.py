import io
import urllib.request
import zipfile
from pathlib import Path

DATA_URL = "https://mitre.box.com/shared/static/aw9po06ypfb9hrau4jamtvtz0e5ziucz.zip"
RAW_DIR = Path("data")


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    print(f"Downloading {DATA_URL} ...")
    with urllib.request.urlopen(DATA_URL) as response:
        archive = response.read()
    print(f"Downloaded {len(archive) / 1_000_000:.1f} MB")

    with zipfile.ZipFile(io.BytesIO(archive)) as zf:
        csv_members = [
            name for name in zf.namelist()
            if name.endswith(".csv")
            and not name.startswith("__MACOSX")  
            and not Path(name).name.startswith("._") 
        ]
        for name in csv_members:
            target = RAW_DIR / Path(name).name
            target.write_bytes(zf.read(name))

    print(f"Extracted {len(csv_members)} CSV files to {RAW_DIR}/")


if __name__ == "__main__":
    main()