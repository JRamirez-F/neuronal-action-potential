"""Run archived 0.3.6 browser tests on the public HTML in a disposable workspace."""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile

here = Path(__file__).resolve().parent
root = here.parent
out = here / "output"
out.mkdir(exist_ok=True)
scripts = ["test_educational_revision3.py", "test_bilingual.py", "test_final_ui.py", "test_paired_pulse.py"]
with tempfile.TemporaryDirectory(prefix="neuronal-ap-") as td:
    work = Path(td)
    shutil.copy2(root / "index.html", work / "index.html")
    for name in scripts:
        text = (here / "browser" / name).read_text(encoding="utf-8")
        path = os.environ.get("CHROMIUM_PATH")
        replacement = f"executable_path={path!r}," if path else ""
        text = text.replace("executable_path='/usr/bin/chromium',", replacement)
        (work / name).write_text(text, encoding="utf-8")
        result = subprocess.run([sys.executable, str(work / name)], cwd=work, capture_output=True, text=True, encoding="utf-8", errors="replace")
        (out / (name + ".log")).write_text(result.stdout + result.stderr, encoding="utf-8")
        print(result.stdout, end="")
        if result.stderr:
            print(result.stderr, file=sys.stderr)
        for artifact in work.iterdir():
            if artifact.suffix in (".png", ".json"):
                shutil.copy2(artifact, out / artifact.name)
        if result.returncode:
            sys.exit(result.returncode)
print("All four browser suites passed.")
