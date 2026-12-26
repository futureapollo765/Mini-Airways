"""Release the checked-in game. With no arguments, show the plan without writing."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


REPO = "futureapollo765/Mini-Airways"
PROJECT = "Mini Airways.sb3"
DOWNLOAD = "Mini-Airways.sb3"
CHECKSUM = "SHA256SUMS.txt"
SCRATCH = "https://scratch.mit.edu/projects/1454394027/"
BASE = f"https://github.com/{REPO}"


def run(*cmd):
    return subprocess.check_output(cmd, text=True).strip()


def latest_tag(tags):
    stable = [tag for tag in tags if re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag)]
    return max(stable, key=lambda t: tuple(map(int, t[1:].split("."))), default=None)


def plan(previous, same_file, older_run):
    if previous is None:
        return "v1.0.0"
    if same_file or older_run:
        return None
    version, patch = previous.rsplit(".", 1)
    return f"{version}.{int(patch) + 1}"


def notes(tag, previous):
    if previous:
        intro = (
            f"[See what changed since {previous}]({BASE}/compare/{previous}...{tag})."
        )
    else:
        intro = """Choose one of eight island regions and grow an airline from a single route.

- Open adjacent sectors to reach 24 airports in a single network.
- Pan, zoom and switch between the 2D chart and 3D terrain.
- Resume from three session checkpoints or export a save code to play later.
- Listen to six offline tracks and compete for the best passenger count."""
    return f"""[Play on Scratch]({SCRATCH}) · [Player guide]({BASE}/blob/{tag}/README.md) · [All versions]({BASE}/releases)

{intro}

### Download and play

Choose **{DOWNLOAD}** under **Assets**. Open it in Scratch or TurboWarp Desktop with **File → Load from your computer**, then click the green flag. The SB3 includes the game and music. The source code archives are for developers.

Keep your save code before changing versions. Use `{CHECKSUM}` to verify the download if needed.

By FutureApollo765 · [Credits and permissions]({BASE}/blob/{tag}/LICENSE) · [Music by HoliznaCC0]({BASE}/blob/{tag}/music/README.md)
"""


def publish(tag, previous, sha, project):
    with tempfile.TemporaryDirectory() as folder:
        game = Path(folder, DOWNLOAD)
        game.write_bytes(project)
        digest = hashlib.sha256(project).hexdigest()
        check = Path(folder, CHECKSUM)
        check.write_text(f"{digest}  {DOWNLOAD}\n", encoding="ascii")
        # gh uploads both assets to a draft before it publishes. Never clobber old assets.
        print(
            run(
                "gh",
                "release",
                "create",
                tag,
                str(game),
                str(check),
                "--repo",
                REPO,
                "--target",
                sha,
                "--latest",
                "--title",
                f"Mini Airways {tag}",
                "--notes",
                notes(tag, previous),
            )
        )
        files = json.loads(run("gh", "api", f"repos/{REPO}/releases/tags/{tag}"))[
            "assets"
        ]
        actual = {asset["name"]: asset["digest"] for asset in files}
        expected = {
            p.name: "sha256:" + hashlib.sha256(p.read_bytes()).hexdigest()
            for p in (game, check)
        }
        if actual != expected:
            raise RuntimeError(
                "Check the release files on GitHub. Asset digests differ."
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish", action="store_true")
    args = parser.parse_args()
    sha = run("git", "rev-parse", "HEAD")
    if os.environ.get("GITHUB_ACTIONS"):
        if (
            os.environ["GITHUB_REPOSITORY"].lower() != REPO.lower()
            or os.environ["GITHUB_REF"] != "refs/heads/main"
            or os.environ["GITHUB_SHA"] != sha
        ):
            raise SystemExit("Expected the tested main commit from the game repository")
    elif args.publish:
        if run("git", "branch", "--show-current") != "main":
            raise SystemExit("Publish from main only")
        if run("gh", "api", f"repos/{REPO}/commits/main", "--jq", ".sha") != sha:
            raise SystemExit("The checked-out commit differs from main on GitHub")
    if run("git", "rev-parse", "--is-shallow-repository") == "true":
        raise SystemExit("Fetch the full history and tags before choosing a version")

    # Read the Git object directly. Local editor exports cannot enter a release.
    project = subprocess.check_output(["git", "show", f"{sha}:{PROJECT}"])
    last = latest_tag(run("git", "tag", "--list", "v*").splitlines())
    same = older = False
    if last:
        same = run("git", "rev-parse", f"{last}:{PROJECT}") == run(
            "git", "rev-parse", f"{sha}:{PROJECT}"
        )
        common = run("git", "merge-base", sha, last)
        older = common == sha
        if not older and common != run("git", "rev-list", "-n", "1", last):
            raise SystemExit("The latest release is on a different branch")
    tag = plan(last, same, older)
    if not tag:
        print(f"No new game to release. Current version is {last}.")
        return
    print(tag, sha, hashlib.sha256(project).hexdigest(), flush=True)
    if args.publish:
        publish(tag, last, sha, project)
    else:
        print(notes(tag, last))


if __name__ == "__main__":
    main()
