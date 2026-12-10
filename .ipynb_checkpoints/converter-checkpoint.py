from pathlib import Path
import subprocess
import jupytext

files = subprocess.check_output(
    ["git", "ls-files", "-z", "--", "*.md"]
).decode().split("\0")

for filename in filter(None, files):
    path = Path(filename)

    # Read as regular Jupytext Markdown
    notebook = jupytext.read(path, fmt="md")

    # Skip files without code cells
    if not any(cell.cell_type == "code" for cell in notebook.cells):
        continue

    # Add kernelspec if missing
    if "kernelspec" not in notebook.metadata:
        notebook.metadata["kernelspec"] = {
            "name": "python3",
            "display_name": "Python 3",
            "language": "python"
        }

        print(f"Added kernelspec: {path}")

    # Preserve all cell metadata
    notebook.metadata.setdefault("jupytext", {})
    notebook.metadata["jupytext"]["cell_metadata_filter"] = "all"

    # Convert to MyST Markdown
    jupytext.write(notebook, path, fmt="md:myst")

    print(f"Converted: {path}")