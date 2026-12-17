"""Re-upload files the FTP server failed to truncate.

The server (ProFTPD) keeps the old bytes past the end of a file that is
replaced by a shorter one, so a page that shrinks keeps a tail of its
previous version after </html>. This walks the server with MLSD, and
every file whose size differs from the build is deleted there and
uploaded again, which writes it from scratch.

Usage: python3 ftp_repair.py <local dir>, with FTP_SERVER, FTP_USERNAME,
FTP_PASSWORD and FTP_REMOTE_DIR in the environment.
"""

import ftplib
import os
import posixpath
import sys


def remote_sizes(ftp, root):
    """Map each file under root, relative to it, to its size."""
    sizes = {}
    pending = [""]
    while pending:
        rel = pending.pop()
        for name, facts in ftp.mlsd(posixpath.join(root, rel), facts=["type", "size"]):
            path = posixpath.join(rel, name) if rel else name
            kind = facts.get("type")
            if kind == "dir":
                pending.append(path)
            elif kind == "file":
                sizes[path] = int(facts["size"])
    return sizes


def local_sizes(root):
    sizes = {}
    for directory, _, files in os.walk(root):
        for name in files:
            path = os.path.join(directory, name)
            rel = os.path.relpath(path, root).replace(os.sep, "/")
            sizes[rel] = os.path.getsize(path)
    return sizes


def main():
    local_root = sys.argv[1]
    remote_root = os.environ["FTP_REMOTE_DIR"].rstrip("/") or "/"

    ftp = ftplib.FTP(os.environ["FTP_SERVER"], timeout=60)
    ftp.login(os.environ["FTP_USERNAME"], os.environ["FTP_PASSWORD"])

    remote = remote_sizes(ftp, remote_root)
    local = local_sizes(local_root)

    # Only files of the build: the server also holds the action's state
    # file and anything else that was put there by hand
    broken = sorted(p for p, size in local.items() if p in remote and remote[p] != size)
    print(f"Checked {len(local)} files, {len(broken)} with a wrong size on the server")

    for rel in broken:
        target = posixpath.join(remote_root, rel)
        print(f"Re-uploading {rel}: {remote[rel]} bytes on the server, {local[rel]} in the build")
        ftp.delete(target)
        with open(os.path.join(local_root, rel), "rb") as f:
            ftp.storbinary(f"STOR {target}", f)

    ftp.voidcmd("TYPE I")
    still = [p for p in broken if ftp.size(posixpath.join(remote_root, p)) != local[p]]
    ftp.quit()

    if still:
        print("Still the wrong size: " + ", ".join(still))
        sys.exit(1)


if __name__ == "__main__":
    main()
