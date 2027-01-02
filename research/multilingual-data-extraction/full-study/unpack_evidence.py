"""Extract exactly the verified GitHub Actions archives for offline replay."""
import argparse,hashlib,json,zipfile
from pathlib import Path
def main():
    p=argparse.ArgumentParser();p.add_argument('destination',type=Path);a=p.parse_args()
    E=Path(__file__).with_name('evidence')
    manifest=json.loads((E/'artifacts-manifest.json').read_text())
    a.destination.mkdir(parents=True,exist_ok=True)
    assert len(manifest['artifacts'])==8
    for artifact in manifest['artifacts']:
        path=E/'artifacts'/artifact['name']; data=path.read_bytes()
        assert len(data)==artifact['size'] and hashlib.sha256(data).hexdigest()==artifact['sha256'],path
        with zipfile.ZipFile(path) as z:
            for info in z.infolist():
                dest=(a.destination/info.filename).resolve()
                assert dest.is_relative_to(a.destination.resolve()),info.filename
                if info.is_dir():continue
                payload=z.read(info); dest.parent.mkdir(parents=True,exist_ok=True)
                if dest.exists():assert dest.read_bytes()==payload,dest
                else:dest.write_bytes(payload)
    print('8 artifact digests verified and extracted')
if __name__=='__main__':main()
