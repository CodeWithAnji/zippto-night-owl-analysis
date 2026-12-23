from pathlib import Path
import json

# Project directories
root = Path(__file__).resolve().parent
scripts_dir = root / "scripts"
notebooks_dir = root / "notebooks"

notebooks_dir.mkdir(exist_ok=True)

cells = []

def add_markdown(content):
    cells.append({
        "cell_type": "markdown",
        "metadata": {},
        "source": content.splitlines(keepends=True)
    })

def add_code(content):
    cells.append({
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": content.splitlines(keepends=True)
    })

# Notebook introduction
add_markdown(
    "# Zippto Night Owl Analysis\n\n"
    "Data cleaning, business analysis and night demand forecasting."
)

# Set working directory
add_code(
    "from pathlib import Path\n"
    "import os\n\n"
    "if Path.cwd().name == 'notebooks':\n"
    "    os.chdir('..')\n\n"
    "print('Project directory:', Path.cwd())"
)

# Select numbered analysis scripts
scripts = sorted(
    p for p in scripts_dir.glob("*.py")
    if p.name[:2].isdigit()
)

# Add each script as a notebook section
for script in scripts:
    title = script.stem.replace("_", " ").title()

    add_markdown(f"## {title}")

    code = script.read_text(encoding="utf-8")
    add_code(code)

# Create notebook
notebook = {
    "cells": cells,
    "metadata": {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3"
        }
    },
    "nbformat": 4,
    "nbformat_minor": 4
}

output = notebooks_dir / "zippto_analysis.ipynb"

output.write_text(
    json.dumps(notebook, indent=2),
    encoding="utf-8"
)

print("Notebook created successfully!")
print("Location:", output)
print("Scripts included:", len(scripts))