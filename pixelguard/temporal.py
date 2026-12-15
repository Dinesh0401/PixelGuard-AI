"""Frame-level persistence for a single tracked regression identity."""
from collections import deque


class Persistence:
    def __init__(self, window=5, required=3):
        if not isinstance(window,int) or not isinstance(required,int) or not 1 <= required <= window:
            raise ValueError("expected 1 <= required <= window")
        self.window=window
        self.required=required
        self.history=deque(maxlen=window)

    def update(self,status):
        if status not in ("suspected_defect","review","no_detected_regression"):
            raise ValueError("unknown status")
        self.history.append(status)
        if len(self.history)<self.window:
            return "warming_up"
        positives=self.history.count("suspected_defect")
        unknowns=self.history.count("review")
        if positives>=self.required:
            return "persistent_defect"
        if positives+unknowns>=self.required:
            return "review"
        return "no_persistent_defect"
