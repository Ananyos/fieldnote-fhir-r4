import hashlib
import json
from collections import Counter

def bundle_evidence(root):
    directory = root / "05_test_results"
    try:
        manifest = json.loads((directory / "validated-release.json").read_text())
        outcome = (directory / "validator.json").read_bytes()
        if hashlib.sha256(outcome).hexdigest() != manifest["outcome_sha256"]:
            return {"state":"unavailable"}
        current = hashlib.sha256((root / "outputs/collection.json").read_bytes()).hexdigest()
        issues = json.loads(outcome)["issue"]
        counts = Counter(i["severity"] for i in issues)
        warnings = Counter(i["details"]["text"] for i in issues if i["severity"]=="warning")
        return {**manifest, "state":"matched" if current==manifest["bundle_sha256"] else "changed",
                "current_sha256":current, "counts":counts,"warnings":warnings}
    except (OSError,ValueError,KeyError,TypeError):
        return {"state":"unavailable"}

