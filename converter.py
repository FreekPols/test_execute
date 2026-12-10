from pathlib import Path
import subprocess
import re
import yaml

files = subprocess.check_output(
    ["git", "ls-files", "-z", "--", "*.md"]
).decode().split("\0")

for filename in filter(None, files):
    path = Path(filename)
    content = path.read_text(encoding="utf-8")

    # Check notebook frontmatter
    frontmatter = re.match(
        r"\A---\n(.*?)\n---",
        content,
        re.DOTALL
    )

    if not frontmatter:
        continue

    metadata = yaml.safe_load(frontmatter.group(1)) or {}

    if not isinstance(metadata, dict):
        continue

    if not ("kernelspec" in metadata or "jupytext" in metadata):
        continue

    def convert(match):
        options = match.group(1).strip()
        body = match.group(2)
        header = ["```{code-cell} python"]

        # Convert inline metadata to MyST options
        for key, value in re.findall(
            r'(\w+)\s*=\s*(\[[^\]]*\]|"[^"]*"|\'[^\']*\'|\S+)',
            options
        ):
            header.append(f":{key}: {value}")

        # Preserve existing directive options
        if body.startswith(":"):
            return "\n".join(header) + "\n" + body + "```"

        return "\n".join(header) + "\n\n" + body + "```"

    converted, count = re.subn(
        r"^```python\b([^\n]*)\n(.*?)^```[ \t]*$",
        convert,
        content,
        flags=re.MULTILINE | re.DOTALL
    )

    if count:
        path.write_text(converted, encoding="utf-8")
        print(f"Converted: {path} ({count} cells)")
    else:
        print(f"No conversion needed: {path}")
