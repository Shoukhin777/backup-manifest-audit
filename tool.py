# Created and owned by Shoukhin.
"""Build and compare local directory inventories without modifying files."""
import argparse
import hashlib
import json
import os
import stat
import sys
from pathlib import Path, PurePosixPath

VERSION=1

def signature(st):
    return (st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns)

def is_reparse(st):
    return bool(getattr(st, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0))

def fingerprint(path):
    before=path.lstat()
    if not stat.S_ISREG(before.st_mode) or is_reparse(before):
        raise ValueError("not a regular file")
    h=hashlib.sha256()
    count=0
    with path.open("rb") as f:
        opened=os.fstat(f.fileno())
        if not stat.S_ISREG(opened.st_mode) or (opened.st_size,opened.st_mtime_ns)!=(before.st_size,before.st_mtime_ns):
            raise ValueError("file changed before reading")
        for block in iter(lambda:f.read(1024*1024),b""):
            h.update(block)
            count+=len(block)
        after=os.fstat(f.fileno())
    if signature(after)!=signature(opened) or signature(path.lstat())!=signature(before) or count!=before.st_size:
        raise ValueError("file changed during reading")
    return {"size":count,"sha256":h.hexdigest()}

def valid_path(name):
    if not isinstance(name,str) or not name or "\\" in name or ":" in name or "\x00" in name:
        return False
    p=PurePosixPath(name)
    return not p.is_absolute() and p.as_posix()==name and all(part not in (".","..") for part in p.parts) and name!="."

def inventory(root):
    root=Path(root)
    root_stat=root.lstat()
    if not stat.S_ISDIR(root_stat.st_mode) or is_reparse(root_stat):
        raise ValueError("root must be a real directory")
    result={}
    def visit(folder):
        for child in sorted(folder.iterdir(),key=lambda p:p.name):
            relative=child.relative_to(root).as_posix()
            if not valid_path(relative):
                raise ValueError("unsupported relative filename")
            child_stat=child.lstat()
            mode=child_stat.st_mode
            if stat.S_ISLNK(mode) or is_reparse(child_stat):
                raise ValueError("symbolic links are not supported")
            if stat.S_ISDIR(mode):
                result[relative]={"kind":"directory"}
                visit(child)
            elif stat.S_ISREG(mode):
                result[relative]={"kind":"file",**fingerprint(child)}
            else:
                raise ValueError("special files are not supported")
    visit(root)
    return {"version":VERSION,"entries":result}

def validate(data):
    if not isinstance(data,dict) or set(data)!={"version","entries"} or type(data["version"]) is not int or data["version"]!=VERSION or not isinstance(data["entries"],dict):
        raise ValueError("invalid manifest version or structure")
    for path,entry in data["entries"].items():
        if not valid_path(path) or not isinstance(entry,dict):
            raise ValueError("invalid entry")
        kind=entry.get("kind")
        if kind=="directory" and set(entry)=={"kind"}:
            pass
        elif kind=="file" and set(entry)=={"kind","size","sha256"}:
            size,digest=entry["size"],entry["sha256"]
            if type(size) is not int or size<0 or not isinstance(digest,str) or len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest):
                raise ValueError("invalid file metadata")
        else:
            raise ValueError("invalid entry metadata")
        parent=PurePosixPath(path).parent
        if str(parent)!="." and data["entries"].get(str(parent))!={"kind":"directory"}:
            raise ValueError("missing parent directory")
    return data["entries"]

def compare(expected,actual,show_paths=False):
    a,b=validate(expected),validate(actual)
    groups={"missing":sorted(a.keys()-b.keys()),"extra":sorted(b.keys()-a.keys()),
            "changed":sorted(k for k in a.keys()&b.keys() if a[k]!=b[k])}
    result={"match":not any(groups.values()),"counts":{k:len(v) for k,v in groups.items()}}
    if show_paths: result["paths"]=groups
    return result

def unique(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise ValueError("duplicate JSON key")
        out[k]=v
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    create=sub.add_parser("create")
    create.add_argument("root")
    verify=sub.add_parser("verify")
    verify.add_argument("root")
    verify.add_argument("manifest")
    verify.add_argument("--paths",action="store_true")
    a=p.parse_args()
    try:
        if a.action=="create":
            result=inventory(a.root)
            status=0
        else:
            with open(a.manifest,encoding="utf-8") as f:
                expected=json.load(f,object_pairs_hook=unique)
            result=compare(expected,inventory(a.root),a.paths)
            status=0 if result["match"] else 1
        print(json.dumps(result,indent=2,sort_keys=True))
        return status
    except (OSError,ValueError,RecursionError):
        print("Manifest operation failed; check input, file types and stable directory contents.",file=sys.stderr)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
