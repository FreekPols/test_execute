from pathlib import Path
import subprocess
import re
import jupytext
import yaml

files = subprocess.check_output(
    ["git", "ls-files", "-z", "--", "*.md"]
).decode().split("\0")

for filename in filter(None, files):
    path = Path(filename)

    # Skip hidden directories and checkpoints
    if any(part.startswith(".") for part in path.parts):
        continue

    # Read regular Jupytext Markdown
    notebook = jupytext.read(path, fmt="md")

    # Skip files without code cells
    if not any(cell.cell_type == "code" for cell in notebook.cells):
        continue

    # Ensure kernelspec exists
    kernelspec = notebook.metadata.setdefault("kernelspec", {
        "name": "python3",
        "display_name": "Python 3",
        "language": "python"
    })

    # Only export relevant cell metadata
    notebook.metadata.setdefault("jupytext", {})
    notebook.metadata["jupytext"]["cell_metadata_filter"] = "tags"

    # Remove internal Jupytext cell metadata
    for cell in notebook.cells:
        cell.metadata.pop("lines_to_next_cell", None)

        if "incorrectly_encoded_metadata" in cell.metadata:
            raise ValueError(
                f"Invalid cell metadata in {path}:\n"
                f"{cell.metadata['incorrectly_encoded_metadata']}"
            )

    # Convert to MyST Markdown
    content = jupytext.writes(notebook, fmt="md:myst")

    # Extract generated YAML frontmatter
    match = re.match(
        r"\A---\n(.*?)\n---[ \t]*(?:\n|$)",
        content,
        flags=re.DOTALL
    )

    if match:
        metadata = yaml.safe_load(match.group(1)) or {}
        body = content[match.end():]
    else:
        metadata = {}
        body = content

    # Ensure kernelspec is at the top level
    metadata["kernelspec"] = kernelspec

    # Write corrected frontmatter
    frontmatter = yaml.safe_dump(
        metadata,
        sort_keys=False,
        allow_unicode=True
    )

    content = f"---\n{frontmatter}---\n\n{body.lstrip()}"

    path.write_text(content, encoding="utf-8")

    print(f"Converted: {path}")