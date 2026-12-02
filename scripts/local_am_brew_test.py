#!/usr/bin/env python3
"""Install, test, and remove am through an isolated temporary Homebrew tap."""

import argparse
import functools
import http.server
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import threading


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def copyfile(self, source, output):
        try:
            super().copyfile(source, output)
        except (BrokenPipeError, ConnectionResetError):
            pass


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact_dir", type=Path)
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    artifacts = args.artifact_dir.resolve()
    root = Path(__file__).resolve().parents[1]
    environment = dict(os.environ)
    environment.update(HOMEBREW_NO_AUTO_UPDATE="1", HOMEBREW_NO_INSTALL_CLEANUP="1", HOMEBREW_NO_ANALYTICS="1")

    def brew(*arguments, **kwargs):
        return subprocess.run(["brew", *arguments], env=environment, **kwargs)

    installed = brew("list", "--formula", "--versions", capture_output=True, text=True, check=True)
    if any(line.split()[0] == "am" for line in installed.stdout.splitlines()):
        parser.error("am is already installed through Homebrew; refusing to replace it")
    brew_prefix = Path(brew("--prefix", capture_output=True, text=True, check=True).stdout.strip())
    executable = brew_prefix / "bin" / "am"
    if executable.exists() or executable.is_symlink():
        parser.error("an existing executable occupies the Homebrew am path")
    repository = Path(brew("--repository", capture_output=True, text=True, check=True).stdout.strip())
    tap_user = "am-local-{}".format(os.getpid())
    tap_name = tap_user + "/tap"
    formula_name = tap_name + "/am"
    tap_path = repository / "Library" / "Taps" / tap_user / "homebrew-tap"
    if tap_path.exists():
        parser.error("the temporary tap path already exists")

    handler = functools.partial(QuietHandler, directory=str(artifacts))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    installed_by_test = False
    created_tap = False
    try:
        with tempfile.TemporaryDirectory(prefix="am-brew-test-") as temporary:
            formula = Path(temporary) / "am.rb"
            subprocess.run([
                "python3", str(root / "scripts" / "update_am_formula.py"),
                "--version", args.version,
                "--artifact-dir", str(artifacts),
                "--base-url", "http://127.0.0.1:{}".format(server.server_port),
                "--output", str(formula),
            ], check=True)
            (tap_path / "Formula").mkdir(parents=True)
            created_tap = True
            subprocess.run(["git", "init", "--quiet", str(tap_path)], check=True)
            shutil.copyfile(formula, tap_path / "Formula" / "am.rb")
            brew("install", "--formula", formula_name, check=True)
            installed_by_test = True
            brew("test", formula_name, check=True)
            prefix = Path(brew("--prefix", formula_name, capture_output=True, text=True, check=True).stdout.strip())
            subprocess.run([str(prefix / "bin" / "am"), "--version"], check=True)
            print("Local Homebrew install and formula test passed.")
    finally:
        if installed_by_test:
            brew("uninstall", "--formula", formula_name, check=True)
        if created_tap:
            shutil.rmtree(tap_path)
            tap_path.parent.rmdir()
        server.shutdown()
        server.server_close()
        worker.join()


if __name__ == "__main__":
    main()
