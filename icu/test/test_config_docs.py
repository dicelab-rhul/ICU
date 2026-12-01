import os
import subprocess
import sys


def test_extract_documentation_warning_light_defaults():
    repo_root = os.path.abspath(
        os.path.join(os.path.dirname(__file__), os.pardir, os.pardir)
    )
    script_path = os.path.join(repo_root, "icu", "test", "extract_documentation.py")
    env = os.environ.copy()
    env["PYTHONPATH"] = repo_root

    proc = subprocess.run(
        [sys.executable, script_path],
        cwd=repo_root,
        env=env,
        capture_output=True,
        text=True,
        check=True,
    )
    lines = proc.stdout.splitlines()
    start = lines.index("Warninglight Options")
    section = []
    for line in lines[start + 1 :]:
        if not line.strip():
            break
        section.append(line)

    by_option = {}
    for line in section:
        # Lines follow: "* `name (type)` : doc."
        name = line.split("`")[1].split()[0]
        by_option[name] = line

    assert "Default: <K>." in by_option["key"]
    assert "Default: 0/1." in by_option["state"]
    assert "undesired state" in by_option["grace"]
    assert "0 = off, 1 = on" in by_option["state"]
