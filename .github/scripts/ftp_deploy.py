"""Upload the built site over FTP, replacing each file from scratch.

The server (ProFTPD) does not truncate a file that a plain STOR replaces
with a shorter one: the old bytes past the new end stay there, so a page
that shrinks keeps a tail of its previous version after </html>. Every
file is therefore deleted on the server before it is uploaded again.

Only what changed is sent: the server keeps .ftp-deploy-sync-state.json,
the SHA-256 of every file of the last deploy (the same file and format
FTP-Deploy-Action used, so the first run picks up from its state). Files
gone from the build are deleted from the server.

Usage: python3 ftp_deploy.py <local dir>, with FTP_SERVER, FTP_USERNAME,
FTP_PASSWORD and FTP_REMOTE_DIR in the environment.
"""

import datetime
import ftplib
import hashlib
import io
import json
import os
import posixpath
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

STATE = ".ftp-deploy-sync-state.json"
# Parallel FTP connections: each upload is a few round trips (MKD, DELE,
# STOR, SIZE), so most of the time is waiting, not sending
WORKERS = 4


class Server:
    def __init__(self, root):
        self.root = root
        self.ftp = None
        self.dirs = set()
        self.connect()

    def connect(self):
        self.ftp = ftplib.FTP(os.environ["FTP_SERVER"], timeout=60)
        self.ftp.login(os.environ["FTP_USERNAME"], os.environ["FTP_PASSWORD"])
        self.ftp.voidcmd("TYPE I")

    def path(self, rel):
        return posixpath.join(self.root, rel)

    def retry(self, action):
        """Run action, once more on a fresh connection if it drops."""
        try:
            return action()
        except (ftplib.error_temp, OSError, EOFError):
            self.connect()
            return action()

    def read(self, rel):
        buf = io.BytesIO()
        try:
            self.retry(lambda: self.ftp.retrbinary(f"RETR {self.path(rel)}", buf.write))
        except ftplib.error_perm:
            return None
        return buf.getvalue()

    def make_dirs(self, rel_dir):
        parts = [p for p in rel_dir.split("/") if p]
        for i in range(1, len(parts) + 1):
            d = "/".join(parts[:i])
            if d in self.dirs:
                continue
            try:
                self.retry(lambda: self.ftp.mkd(self.path(d)))
            except ftplib.error_perm:
                pass  # already there
            self.dirs.add(d)

    def delete(self, rel):
        try:
            self.retry(lambda: self.ftp.delete(self.path(rel)))
        except ftplib.error_perm:
            pass  # not there

    def put(self, rel, data):
        """Delete, then store: a fresh file has no stale tail."""
        self.make_dirs(posixpath.dirname(rel))
        self.delete(rel)

        def store():
            self.ftp.storbinary(f"STOR {self.path(rel)}", io.BytesIO(data))
            size = self.ftp.size(self.path(rel))
            if size != len(data):
                raise RuntimeError(f"{rel}: {size} bytes on the server, {len(data)} in the build")

        self.retry(store)

    def remove_dir(self, rel_dir):
        try:
            self.retry(lambda: self.ftp.rmd(self.path(rel_dir)))
        except ftplib.error_perm:
            pass  # not empty, or not there

    def quit(self):
        try:
            self.ftp.quit()
        except Exception:
            pass


def local_files(root):
    files = {}
    for directory, _, names in os.walk(root):
        for name in names:
            path = os.path.join(directory, name)
            rel = os.path.relpath(path, root).replace(os.sep, "/")
            with open(path, "rb") as f:
                data = f.read()
            files[rel] = (len(data), hashlib.sha256(data).hexdigest())
    return files


def previous_state(server):
    raw = server.read(STATE)
    if raw is None:
        return {}
    try:
        entries = json.loads(raw)["data"]
    except (ValueError, KeyError):
        return {}
    return {e["name"]: e.get("hash") for e in entries if e.get("type") == "file"}


def state_json(local):
    data = [
        {"type": "file", "name": rel, "size": size, "hash": digest}
        for rel, (size, digest) in sorted(local.items())
    ]
    return json.dumps(
        {
            "description": "Written by .github/scripts/ftp_deploy.py: the files of the last deploy",
            "version": "1.0.0",
            "generatedTime": int(datetime.datetime.now().timestamp() * 1000),
            "data": data,
        },
        indent=2,
    ).encode()


def main():
    local_root = sys.argv[1]
    remote_root = os.environ["FTP_REMOTE_DIR"].rstrip("/") or "/"

    server = Server(remote_root)
    local = local_files(local_root)
    local.pop(STATE, None)
    previous = previous_state(server)

    changed = sorted(rel for rel, (_, digest) in local.items() if previous.get(rel) != digest)
    removed = sorted(rel for rel in previous if rel not in local)
    print(f"{len(local)} files in the build: {len(changed)} to upload, {len(removed)} to delete")

    # One connection per worker thread
    local_servers = threading.local()
    workers = []

    def worker_server():
        if not hasattr(local_servers, "server"):
            local_servers.server = Server(remote_root)
            workers.append(local_servers.server)
        return local_servers.server

    def upload(rel):
        with open(os.path.join(local_root, rel), "rb") as f:
            worker_server().put(rel, f.read())
        print(f"Uploaded {rel}", flush=True)

    def delete(rel):
        worker_server().delete(rel)
        print(f"Deleted {rel}", flush=True)

    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        # list() re-raises the first failure
        list(pool.map(upload, changed))
        list(pool.map(delete, removed))
    for w in workers:
        w.quit()

    # Directories left empty by the deletions, deepest first
    def ancestors(rel):
        d = posixpath.dirname(rel)
        while d:
            yield d
            d = posixpath.dirname(d)

    local_dirs = {d for rel in local for d in ancestors(rel)}
    gone_dirs = {d for rel in removed for d in ancestors(rel)} - local_dirs
    for d in sorted(gone_dirs, key=lambda d: d.count("/"), reverse=True):
        server.remove_dir(d)

    # Last, so the changes of a failed deploy are sent again next time
    server.put(STATE, state_json(local))
    server.quit()


if __name__ == "__main__":
    main()
