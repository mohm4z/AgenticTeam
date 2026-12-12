"""Git helpers: the working tree's hash (untracked, non-ignored files included) and the files a change touches."""
import os
import subprocess
import tempfile


def git(args, cwd, env=None, check=True):
    r = subprocess.run(["git"] + list(args), cwd=cwd, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        raise RuntimeError("git %s failed: %s" % (" ".join(args[:2]), r.stderr.strip()[:200]))
    return r.stdout.strip()


def tree_hash(worktree):
    """git write-tree of a temporary index built from the working files (git add -A), so the hash names exactly the files on
    disk, whichever tool changed them; the real index is not touched."""
    fd, idx = tempfile.mkstemp(prefix="factory-index-")
    os.close(fd)
    os.remove(idx)
    env = dict(os.environ, GIT_INDEX_FILE=idx)
    try:
        if git(["rev-parse", "--verify", "-q", "HEAD"], worktree, check=False):
            git(["read-tree", "HEAD"], worktree, env=env)
        git(["add", "-A"], worktree, env=env)
        return git(["write-tree"], worktree, env=env)
    finally:
        if os.path.exists(idx):
            os.remove(idx)


def head(worktree):
    return git(["rev-parse", "HEAD"], worktree)


def changed_files(worktree, base):
    """Files that differ between base and the working tree, untracked non-ignored files included."""
    out = set()
    for line in git(["diff", "--name-only", "--no-renames", base], worktree).splitlines():   # a rename: both sides
        if line.strip():
            out.add(line.strip())
    for line in git(["ls-files", "--others", "--exclude-standard"], worktree).splitlines():
        if line.strip():
            out.add(line.strip())
    return sorted(out)
