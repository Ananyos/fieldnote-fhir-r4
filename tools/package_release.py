"""Build the portable project package with generated resources and verification evidence."""
from pathlib import Path
import zipfile
root=Path(__file__).resolve().parents[1]
patterns=["README.md","run.cmd","*.pdf","06_ai_log.md","02_design/*","03_src/*","04_test_data/*",
          "05_test_results/validated-release.json","05_test_results/invalid-observation.json","05_test_results/negative-validator.json","05_test_results/review-record.md","05_test_results/test_project.py","05_test_results/tests.txt","05_test_results/validator.json",
          "05_test_results/verification.md","05_test_results/validator-first-run.json","outputs/*.json","outputs/explorer.png",
          "tools/*.py","tools/preview.cjs","tools/wheels/*.whl"]
target=root/"outputs/fieldnote-project.zip"
with zipfile.ZipFile(target,"w",zipfile.ZIP_DEFLATED) as z:
    for pattern in patterns:
        for file in sorted(root.glob(pattern)):
            if file.is_file(): z.write(file,file.relative_to(root))
with zipfile.ZipFile(target) as z:
    assert z.testzip() is None
    print(f"{len(z.namelist())} files in {target.name}")

