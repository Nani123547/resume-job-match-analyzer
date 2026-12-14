"""Run the scorer on built-in synthetic pairs and print measured numbers."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))

from data.samples import EVAL_PAIRS  # noqa: E402
from matcher import score_match  # noqa: E402

BANDS = {
    "high": (65, 100),
    "mid": (15, 65),
    "low": (0, 15),
}


def main() -> int:
    rows = []
    ok = 0
    for pair in EVAL_PAIRS:
        result = score_match(pair["resume"], pair["job"])
        low, high = BANDS[pair["expect"]]
        in_band = low <= result.overall <= high
        ok += int(in_band)
        rows.append(
            {
                "name": pair["name"],
                "expect": pair["expect"],
                "overall": result.overall,
                "skill": result.skill_score,
                "keyword": result.keyword_score,
                "text": result.text_score,
                "matched_skills": len(result.matched_skills),
                "missing_skills": len(result.missing_skills),
                "in_expected_band": in_band,
            }
        )
        flag = "OK" if in_band else "OUT"
        print(
            f"{pair['name']:16} expect={pair['expect']:4} "
            f"overall={result.overall:5.1f} skill={result.skill_score:5.1f} "
            f"kw={result.keyword_score:5.1f} text={result.text_score:5.1f} [{flag}]"
        )

    print(f"\nBand checks: {ok}/{len(EVAL_PAIRS)} pairs landed in the expected range.")
    print(json.dumps({"pairs": rows, "band_hits": ok, "n": len(EVAL_PAIRS)}, indent=2))
    return 0 if ok == len(EVAL_PAIRS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
