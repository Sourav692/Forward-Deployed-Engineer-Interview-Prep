"""Build and verify the offline crash-course release archive.

    uv run --locked python courses/crash-course-kit/release.py build
    uv run --locked python courses/crash-course-kit/release.py verify .crash-course-artifacts/release/<name>.tar.gz

`build` packages the committed HEAD (never the working tree) with `git archive`,
adds a SHA256SUMS file and build information, and writes a deterministic
.tar.gz with a .sha256 sidecar. Both commands fail on a relative link that
leaves the archive.
"""

import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys
import tarfile
import tempfile
import tomllib
from urllib.parse import unquote

PATHS = (
    ".python-version",
    "pyproject.toml",
    "uv.lock",
    "courses/crash-course-kit",
    "courses/docker-for-ai-engineers",
    "courses/resilient-api-integrations",
    "courses/messy-data-ingestion",
    "courses/combined-project",
    # Original course sources that the references and lessons cite.
    "crash_courses/Docker_AI_Engineer_Days_1-4.md",
    "crash_courses/resilient_integrations_crash_course.html",
    "crash_courses/messy_data_ingestion_crash_course.html",
)
LINK = re.compile(r'(?:\]\(|href="|src=")([^)"#\s?]+)')
ROOT_README = """# Engineering crash courses (offline release)

Release {version}, built from commit {commit}.

Start with [the release guide](courses/crash-course-kit/RELEASE.md). It covers setup,
the course order, what runs offline, and how to check this archive.
"""


def git(*args, root: Path) -> bytes:
    return subprocess.run(["git", *args], cwd=root, check=True, capture_output=True).stdout


def broken_links(files: dict[str, bytes]) -> list[str]:
    """Relative links in Markdown, HTML and notebooks must resolve inside the archive."""
    names = set(files)
    folders = {str(p) for name in names for p in PurePosixPath(name).parents}
    problems = []
    for name, data in sorted(files.items()):
        if not name.endswith((".md", ".html", ".ipynb")):
            continue
        for target in LINK.findall(data.decode("utf-8", "replace")):
            if re.match(r"^[a-zA-Z][a-zA-Z+.-]*:", target) or target.startswith("//"):
                continue
            parts = []
            for part in (PurePosixPath(name).parent / unquote(target)).parts:
                if part == "..":
                    if not parts:
                        parts = None
                        break
                    parts.pop()
                elif part != ".":
                    parts.append(part)
            resolved = "/".join(parts) if parts is not None else None
            if resolved is None or (resolved not in names and resolved not in folders):
                problems.append(f"{name}: {target}")
    return problems


def build(out: Path) -> Path:
    root = Path(git("rev-parse", "--show-toplevel", root=Path.cwd()).decode().strip())
    commit = git("rev-parse", "HEAD", root=root).decode().strip()
    version = tomllib.loads(git("show", "HEAD:pyproject.toml", root=root).decode())["project"]["version"]
    name = f"fde-crash-courses-{version}-{commit[:7]}"

    with tarfile.open(fileobj=io.BytesIO(git("archive", "--format=tar", "HEAD", "--", *PATHS, root=root))) as tar:
        files = {m.name: tar.extractfile(m).read() for m in tar.getmembers() if m.isfile()}
    files["README.md"] = ROOT_README.format(version=version, commit=commit).encode()
    if problems := broken_links(files):
        sys.exit("Links that leave the archive:\n  " + "\n  ".join(problems))

    info = json.dumps({"name": name, "version": version, "commit": commit, "files": len(files) + 2}, indent=2) + "\n"
    sums = "".join(f"{hashlib.sha256(data).hexdigest()}  {path}\n" for path, data in sorted(files.items()))
    extra = {"README.md": files["README.md"].decode(), "BUILD-INFO.json": info, "SHA256SUMS": sums}
    virtual = [f"--add-virtual-file={name}/{path}:{text}" for path, text in extra.items()]
    archive = git("archive", "--format=tar", f"--prefix={name}/", *virtual, "HEAD", "--", *PATHS, root=root)

    out.mkdir(parents=True, exist_ok=True)
    target = out / f"{name}.tar.gz"
    with target.open("wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as packed:
        packed.write(archive)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    (out / f"{target.name}.sha256").write_text(f"{digest}  {target.name}\n")
    print(f"PASS: {target} ({len(files) + 2} files, sha256 {digest})")
    return target


def verify(archive: Path) -> None:
    expected = (archive.parent / f"{archive.name}.sha256").read_text().split()[0]
    actual = hashlib.sha256(archive.read_bytes()).hexdigest()
    assert actual == expected, f"Archive checksum mismatch: {actual} != {expected}"
    with tarfile.open(archive) as tar, tempfile.TemporaryDirectory(prefix="crash-release-") as temporary:
        tar.extractall(temporary, filter="data")
        (top,) = Path(temporary).iterdir()
        files = {p.relative_to(top).as_posix(): p.read_bytes() for p in top.rglob("*") if p.is_file()}
    listed = {}
    for line in files.pop("SHA256SUMS").decode().splitlines():
        digest, path = line.split("  ", 1)
        listed[path] = digest
    files.pop("BUILD-INFO.json")
    assert set(listed) == set(files), f"Unlisted or missing files: {sorted(set(listed) ^ set(files))}"
    bad = [p for p, data in files.items() if hashlib.sha256(data).hexdigest() != listed[p]]
    assert not bad, f"Checksum mismatch: {bad}"
    assert not (problems := broken_links(files)), f"Broken links: {problems}"
    assert not [p for p in files if p.startswith((".venv/", ".crash-course-artifacts/", ".website_spec/"))]
    print(f"PASS: {archive.name} checksum, {len(files)} file checksums and archive-internal links")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("build").add_argument("--out", type=Path, default=Path(".crash-course-artifacts/release"))
    commands.add_parser("verify").add_argument("archive", type=Path)
    args = parser.parse_args()
    build(args.out) if args.command == "build" else verify(args.archive)


if __name__ == "__main__":
    main()
