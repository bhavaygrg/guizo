#!/usr/bin/env python3
# Copyright 2026 Caio Figueirôa
# SPDX-License-Identifier: Apache-2.0
"""Takes the libraries of community.toml from clones of their projects, or checks that they are what was taken.

    take.py CLONES [--only FOLDER...]   writes the folders, files.txt and README.md; CLONES holds OWNER__NAME folders
    take.py --page                      writes README.md again, from results.jsonl and what is here
    take.py --check                     compares the folders with files.txt, and README.md with community.toml

A file has the bytes of the origin, unless a patch of fixes/ changes it. files.txt has the SHA-256 of each file, and
of the origin's too where a patch changed it. So a change by hand is found, with no clone and no network.
"""

import argparse
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tomllib

HERE = pathlib.Path(__file__).resolve().parent
LIST, README, FIXES = HERE / "files.txt", HERE / "README.md", HERE / "fixes"
# What guizo/ci/projects.py found, one line for each target.
RESULTS = HERE / "results.jsonl"
# Nothing here reads a picture of a page or a script of the origin, unless a source includes it.
NOT_KEPT = (".py", ".png", ".gif", ".jpg", ".ipynb", ".mp4", ".pdf", ".lock", ".gz", ".csv", ".patch")
NOTICES = re.compile(r"^(LICEN[CS]E|NOTICE|COPYING|COPYRIGHT|AUTHORS|PATENTS)", re.IGNORECASE)
# These speak to the tools and the people of the origin.
LEFT = re.compile(r"(^|/)(\.[^/]+(/.*)?|AGENTS\.md|CLAUDE\.md|CONTRIBUTING\.md|MODULE\.bazel|REPO\.bazel)$"
                  r"|^(benchmarks?|bench|docs|docker|editors|reports|scripts|site|skills|tree-sitter-[a-z]+)/")
LIMIT = 1_500_000
LABEL = re.compile(r'"//([^":]*)(?::([^"]*))?"')
MARK = "<!-- take.py writes what is below this line -->"


def git(clone, *words, **more):
    environment = os.environ | {"GIT_NO_LAZY_FETCH": "1"}
    return subprocess.run(["git", "-C", clone, *words], check=True, capture_output=True, env=environment, **more).stdout


def wanted(name, origin):
    folder, _, base = name.rpartition("/")
    if LEFT.search(name) or any(name == it or name.startswith(it + "/") for it in origin.get("leave", [])):
        return False
    below = "." in origin["take"] or any(name == it or name.startswith(it + "/") for it in origin["take"])
    if NOTICES.match(base):
        # A notice also counts for what is below its folder.
        return below or not folder or any(it.startswith(folder + "/") for it in origin["take"])
    return below and not name.endswith(NOT_KEPT)


def take(origin, clones):
    clone = clones / origin["repository"].removeprefix("https://github.com/").replace("/", "__")
    commit, target = origin["commit"], HERE / origin["folder"]
    if not re.fullmatch("[0-9a-f]{40}", commit):
        sys.exit(f"{origin['folder']}: the commit is not a whole one")
    shutil.rmtree(target, ignore_errors=True)
    taken = {}
    for line in git(clone, "ls-tree", "-r", "-l", "-z", commit).decode().split("\0"):
        if not line:
            continue
        facts, name = line.split("\t", 1)
        mode, kind, blob, size = facts.split()
        parts = name.split("/")
        if kind != "blob" or mode == "120000" or ".." in parts or not wanted(name, origin):
            continue
        if int(size) > LIMIT:
            print(f"left out for its size: {origin['folder']}/{name}, {size} bytes")
            continue
        data = git(clone, "cat-file", "blob", blob)
        path = target / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        taken[name] = hashlib.sha256(data).hexdigest()
    if not any(NOTICES.match(name) for name in taken):
        sys.exit(f"{origin['folder']}: no licence was found")
    fix = FIXES / f"{origin['folder']}.patch"
    if fix.exists():
        subprocess.run(["git", "apply", "--whitespace=nowarn", f"--directory={target.relative_to(root()).as_posix()}", fix],
                       check=True, cwd=root())
    return taken


def root():
    return HERE.parents[1]


def digests(folder):
    return {it.relative_to(HERE / folder).as_posix(): hashlib.sha256(it.read_bytes()).hexdigest()
            for it in (HERE / folder).rglob("*") if it.is_file()}


def absent(folder):
    """The packages that a BUILD file here names and that are not here."""
    found = set()
    for build in (HERE / folder).rglob("BUILD.bazel"):
        text = "\n".join(line.partition("#")[0] for line in build.read_text(encoding="utf-8", errors="replace").splitlines())
        for package, target in LABEL.findall(text):
            if package.split("/")[0] not in ("visibility", "conditions") and not target.startswith("__"):
                if not (HERE / folder / package / "BUILD.bazel").exists():
                    found.add(package)
    return found


def lacks(origin):
    """What is wrong with `lacks`: it names each folder that was left out although something here needs it, and why."""
    named = origin.get("lacks", {})
    under = {it: [name for name in named if it == name or it.startswith(name + "/")] for it in absent(origin["folder"])}
    used = {name for names in under.values() for name in names}
    return ([f"{origin['folder']} needs //{it}, which is not here: take it, or say why in `lacks`"
             for it in sorted(under) if not under[it]]
            + [f"{origin['folder']} lacks {name} no more: take it out of `lacks`" for name in sorted(set(named) - used)])


def read_list():
    found = {}
    for line in LIST.read_text(encoding="utf-8").splitlines() if LIST.exists() else []:
        if not line.startswith("#"):
            now, before, name = line.split(" ", 2)
            folder, _, name = name.partition("/")
            found.setdefault(folder, {})[name] = (now, before)
    return found


def write_list(found):
    lines = ["# take.py writes this: the SHA-256 of a file, that of the origin's file or `same`, or `-` for one that",
             "# a patch brought, and the file."]
    for folder in sorted(found):
        lines += [f"{now} {before} {folder}/{name}" for name, (now, before) in sorted(found[folder].items())]
    LIST.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def measured():
    """How many tests and libraries of each folder are well, from the results."""
    found = {}
    for line in RESULTS.read_text(encoding="utf-8").splitlines() if RESULTS.exists() else []:
        folder, _, target, state, message = json.loads(line)
        passed, built, skipped, wrong = found.get(folder, (0, 0, 0, []))
        if state == "passes":
            passed += int((re.findall(r"(\d+) passed", message) or ["0"])[-1])
        elif state == "compiles":
            built += 1
        elif state == "skipped":
            skipped += 1
        else:
            wrong = [*wrong, target]
        found[folder] = passed, built, skipped, wrong
    return found


def tests(folder, results):
    if folder not in results:
        return "Not measured."
    passed, built, skipped, wrong = results[folder]
    crates = "1 library or program compiles" if built == 1 else f"{built} libraries and programs compile"
    text = f"{passed} pass, and {crates}." if passed else f"It has none that run here. {crates}."
    if skipped:
        text += f" {skipped} of its targets need something that is not here, and were not tried."
    return text + (f" Not well: {', '.join(f'`{it}`' for it in wrong)}." if wrong else "")


def page(origins, found):
    """The part of README.md that says what is here."""
    head = README.read_text(encoding="utf-8").partition(MARK)[0]
    parts, results = [], measured()
    for origin in sorted(origins, key=lambda it: it["folder"]):
        name, files = origin["folder"], found.get(origin["folder"], {})
        changed = sorted(it for it, (_, before) in files.items() if before != "same")
        parts += [f"## [`{name}`]({name})", "", origin["what"], ""]
        parts.append(f"- **From:** [{origin['repository'].removeprefix('https://github.com/')}]({origin['repository']}), "
                     f"commit `{origin['commit'][:12]}`, by {origin['by']}")
        parts.append(f"- **Licence:** {origin['licence']}")
        parts.append(f"- **Tests with Guizo:** {tests(name, results)}")
        parts.append(f"- **What its authors prove:** {origin.get('proved') or 'Nothing.'}"
                     + (" Guizo did not check it again." if origin.get("proved") and not origin.get("checked") else ""))
        if changed:
            parts.append(f"- **Changed here:** {origin['changes']} Files: " + ", ".join(f"`{it}`" for it in changed))
        for left, why in sorted(origin.get("lacks", {}).items()):
            parts.append(f"- **Not here:** `{left}`. {why}")
        if origin.get("cryptographic"):
            parts.append("- **Experimental:** it has cryptography that nobody audited. Do not protect a secret with it.")
        parts.append("")
    return head + MARK + "\n\n" + "\n".join(parts).rstrip() + "\n"


def check(origins, found):
    problems = []
    named = {it["folder"] for it in origins}
    if len(named) != len(origins):
        problems.append("community.toml names a folder twice")
    problems += [f"files.txt and community.toml differ on {it}" for it in sorted(named ^ set(found))]
    for folder in sorted(named & set(found)):
        here, kept = digests(folder), {name: now for name, (now, _) in found[folder].items()}
        for name in sorted(set(here) | set(kept)):
            if here.get(name) != kept.get(name):
                problems.append(f"{folder}/{name} is not the file that was taken")
    for origin in origins:
        problems += lacks(origin)
    if not problems and page(origins, found) != README.read_text(encoding="utf-8"):
        problems.append("README.md is old: run take.py")
    return problems


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("clones", type=pathlib.Path, nargs="?")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--page", action="store_true")
    parser.add_argument("--only", nargs="+", default=[])
    options = parser.parse_args()
    origins = tomllib.loads((HERE / "community.toml").read_text(encoding="utf-8"))["origin"]
    found = read_list()
    if options.page:
        README.write_text(page(origins, found), encoding="utf-8", newline="\n")
        return 0
    if options.check:
        problems = check(origins, found)
        print("\n".join(problems) or f"{sum(map(len, found.values()))} files of {len(found)} projects are as they were taken")
        return 1 if problems else 0
    if not options.clones:
        parser.error("where are the clones?")
    for origin in origins:
        folder = origin["folder"]
        if options.only and folder not in options.only:
            continue
        before = take(origin, options.clones.resolve())
        found[folder] = {name: (now, "same" if before.get(name) == now else before.get(name, "-"))
                         for name, now in digests(folder).items()}
        print(f"{folder}: {len(found[folder])} files")
    found = {it["folder"]: found[it["folder"]] for it in origins if it["folder"] in found}
    write_list(found)
    for origin in origins:
        for problem in lacks(origin) if origin["folder"] in found else []:
            print(f"error: {problem}")
    README.write_text(page(origins, found), encoding="utf-8", newline="\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
