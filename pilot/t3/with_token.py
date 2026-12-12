"""Runs one command (git, or the factory's push) with the sandbox token reaching git only through the environment, exactly as
push_repo.py pushes: the PC's credential helper off, the token an extra header sent to the sandbox organisation's address alone.
The token is never on the command line, in a remote URL, in .git/config or in the output.

  python with_token.py <command> [args...]
"""
import subprocess
import sys

import push_repo

if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    sys.exit(subprocess.call(sys.argv[1:], env=push_repo.git_env()))
