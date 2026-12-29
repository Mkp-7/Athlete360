from pathlib import Path
from remotezip import RemoteZip

Path("data").mkdir(exist_ok=True)
base = "https://zenodo.org/records/10033832/files/"
with RemoteZip(base + "objective-TeamA-2020.zip") as z:
    for i in [i for i in z.filelist if i.file_size > 10000000][:6]:
        p = Path("data") / Path(i.filename).name
        if not p.exists():
            p.write_bytes(z.read(i))
        print(p, flush=True)
