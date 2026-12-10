from pathlib import Path
import subprocess
import jupytext
import yaml

files = subprocess.check_output(
    ["git", "ls-files", "-z", "--", "*.md"]
).decode().split("\0")

for filename in filter(None, files):
    path = Path(filename)
    content = path.read_text(encoding="utf-8")
    lines = content.splitlines()

    # Check for YAML frontmatter
    if not lines or lines[0] != "---":
        continue

    try:
        end = lines.index("---", 1)
    except ValueError:
        continue

    metadata = yaml.safe_load("\n".join(lines[1:end])) or {}

    if "jupytext" not in metadata:
        continue

    # Skip notebooks already in MyST format
    fmt = metadata["jupytext"].get("text_representation", {})

    if fmt.get("format_name") == "myst":
        continue

    # Convert notebook
    notebook = jupytext.read(path, fmt="md")

    # Ensure a Python kernel is defined
    notebook.metadata.setdefault("kernelspec", {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3"
    })

    jupytext.write(notebook, path, fmt="md:myst")

    print(f"Converted: {path}")