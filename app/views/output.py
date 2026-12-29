from app.config.settings import ROOT
from app.utils.audit import trail

class Report:
    """Prints to screen and saves the same text in outputs/."""
    def __init__(self, filename):
        self.path, self.lines = ROOT / "outputs" / filename, []
    def __call__(self, *parts):
        text = " ".join(str(p) for p in parts)
        print(text)
        self.lines.append(text)
    def audit(self, run_id):
        for r in trail(run_id):
            self(f"Step {r['step']}: {r['action']}({r['action_input']}) -> {r['observation']}")
    def save(self):
        self.path.write_text("\n".join(self.lines) + "\n")
