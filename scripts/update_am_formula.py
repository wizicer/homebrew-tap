#!/usr/bin/env python3
"""Update the am formula from verified release checksums."""

import argparse
import hashlib
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]
ARCHITECTURES = ("arm64", "amd64")


def archive_name(architecture):
    return "am_darwin_{}.tar.gz".format(architecture)


def read_checksums(directory):
    checksums = {}
    for line in (directory / "checksums.txt").read_text().splitlines():
        fields = line.split()
        if len(fields) != 2:
            raise ValueError("malformed checksum record")
        digest, filename = fields
        filename = filename.lstrip("*")
        if filename in checksums:
            raise ValueError("duplicate checksum: " + filename)
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError("invalid sha256: " + filename)
        checksums[filename] = digest
    result = {}
    for architecture in ARCHITECTURES:
        filename = archive_name(architecture)
        if filename not in checksums:
            raise ValueError("missing checksum: " + filename)
        artifact = directory / filename
        if artifact.exists():
            actual = hashlib.sha256(artifact.read_bytes()).hexdigest()
            if actual != checksums[filename]:
                raise ValueError("artifact checksum mismatch: " + filename)
        result[architecture] = checksums[filename]
    return result


def replace_once(text, pattern, replacement):
    updated, count = re.subn(pattern, lambda _: replacement, text, flags=re.MULTILINE)
    if count != 1:
        raise ValueError("expected exactly one formula field: " + pattern)
    return updated


def update_formula(text, version, repository, checksums, base_url=None):
    version = version.removeprefix("v")
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[A-Za-z0-9.-]+)?", version):
        raise ValueError("invalid version")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repository):
        raise ValueError("repository must be OWNER/REPO")
    custom_url = base_url is not None
    if base_url is None:
        base_url = "https://github.com/{}/releases/download/v{}".format(repository, version)
    if not re.fullmatch(r"https?://[A-Za-z0-9._:/~-]+", base_url):
        raise ValueError("invalid release asset URL")
    updated = replace_once(text, r'^  homepage ".*"$', '  homepage "https://github.com/{}"'.format(repository))
    updated = re.sub(r'^  version "[^"\n]+"\n', "", updated, flags=re.MULTILINE)
    if custom_url:
        updated = replace_once(
            updated, r'^  homepage ".*"$',
            '  homepage "https://github.com/{}"\n  version "{}"'.format(repository, version),
        )
    for architecture, block in (("arm64", "if Hardware::CPU.arm?"), ("amd64", "else")):
        digest = checksums[architecture]
        if not re.fullmatch(r"[0-9a-f]{64}", digest):
            raise ValueError("invalid sha256 for " + architecture)
        pattern = r'  {}\n    url "[^"]+"\n    sha256 "[^"]+"'.format(re.escape(block))
        replacement = '  {}\n    url "{}/{}"\n    sha256 "{}"'.format(
            block, base_url.rstrip("/"), archive_name(architecture), digest,
        )
        updated = replace_once(updated, pattern, replacement)
    return updated


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", required=True)
    parser.add_argument("--repository", default="wizicer/agents-management")
    parser.add_argument("--artifact-dir", type=Path, required=True)
    parser.add_argument("--base-url", help="override the asset directory for a mirror or local test")
    parser.add_argument("--formula", type=Path, default=ROOT / "Formula" / "am.rb")
    parser.add_argument("--output", type=Path, help="write a test copy instead of updating the formula")
    args = parser.parse_args()
    try:
        checksums = read_checksums(args.artifact_dir)
        updated = update_formula(
            args.formula.read_text(), args.version, args.repository, checksums, args.base_url,
        )
        destination = args.output or args.formula
        destination.write_text(updated)
    except (OSError, ValueError) as error:
        parser.exit(2, "update_am_formula: {}\n".format(error))
    print("Updated am {} for macOS ARM64 and AMD64.".format(args.version))


if __name__ == "__main__":
    main()
