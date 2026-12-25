"""Sample from the KDP pipeline: how a coloring-book niche is scored.

The director agent scores every candidate niche out of 10 before a book
is approved. A score with no written evidence counts as zero, so agents
cannot inflate a niche they have not actually researched.
"""

from dataclasses import dataclass, field

# Criterion -> maximum points (total 10)
WEIGHTS = {
    "demand": 3.0,        # proven sales in the niche (BSR evidence)
    "competition": 2.0,   # room for a new entrant
    "originality": 2.0,   # a fresh angle, not a copy
    "feasibility": 1.5,   # can local GPU models draw it cleanly?
    "series": 1.5,        # can it become vol. 2, 3, ...?
}

TARGET_SCORE = 9.0   # aim
FLAG_SCORE = 8.0     # after 3 rounds, best niche is flagged to the owner


@dataclass
class NicheScore:
    name: str
    points: dict[str, float] = field(default_factory=dict)
    evidence: dict[str, str] = field(default_factory=dict)

    def total(self) -> float:
        score = 0.0
        for criterion, maximum in WEIGHTS.items():
            if not self.evidence.get(criterion):
                continue  # no written proof = 0 for this criterion
            score += min(self.points.get(criterion, 0.0), maximum)
        return round(score, 2)

    def verdict(self) -> str:
        total = self.total()
        if total >= TARGET_SCORE:
            return "approve"
        if total >= FLAG_SCORE:
            return "flag to owner"
        return "keep searching"


if __name__ == "__main__":
    niche = NicheScore(
        name="gothic bold & easy",
        points={"demand": 2.7, "competition": 1.6, "originality": 1.8,
                "feasibility": 1.5, "series": 1.4},
        evidence={
            "demand": "leaders BSR 1.7k / 5.3k / 17.6k, new entrant 30k with 8 reviews",
            "competition": "new books still rank with few reviews",
            "originality": "night-garden angle, no character likenesses",
            "feasibility": "thick lines, one object per scene, no hands/faces/text",
            "series": "vol.2 gothic cats, vol.3 apothecary",
        },
    )
    print(niche.name, niche.total(), niche.verdict())
