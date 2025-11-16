from .base import BaseAssistant
from typing import Dict, List

__PROMPT__ = """
REPO: {repo}
PR: {pr_number}
HEAD_SHA: {head_sha}

TASK:
You will be shown a list of changed files in this pull request. For each file I include the filename and its unified diff patch. 
1) Produce a brief PR-level summary (2–4 sentences) describing overall risks or obvious issues.
2) For each file, produce zero-or-more findings (only about the changed code). Focus on correctness, missing error handling, security risks, and high-confidence performance issues. Avoid minor style nitpicks.
3) For each finding include: category, severity, file, start_line, end_line, explanation, suggested_fix (small code snippet if helpful), and confidence (0.0–1.0).
4) At the end, produce a prioritized list (up to 5) of files that deserve deeper per-file review, with one-sentence reason each.

INPUT FORMAT:
You will receive a JSON array called "files", each item:
{ "filename": string, "patch": string }

OUTPUT FORMAT:
Return a single JSON object exactly matching this schema:
{
  "pr_summary": string,
  "findings": [
    {
      "file": string,
      "category": "correctness"|"security"|"error-handling"|"performance"|"tests"|"other",
      "severity": "high"|"medium"|"low",
      "start_line": integer|null,
      "end_line": integer|null,
      "explanation": string,
      "suggested_fix": string|null,
      "confidence": float
    }
  ],
  "priority_files": [
    { "file": string, "reason": string }
  ]
}

RULES:
- Only comment on code shown in the patches. Do not invent knowledge about files not included.
- If uncertain, prefer no finding over speculative noise.
- Keep suggested_fix compact (max ~8 lines). If no fix, use null.
- Confidence should reflect how sure you are (0.0–1.0).
"""
class StandardReviewAssistant(BaseAssistant):
    def __init__(self):
        super().__init__()
        self.name = "StandardAssistant"

    async def review(self, context: Dict[str, str]) -> List[str]:
        # call your LLM here (mock or real)
        # e.g., prompt: "Review this code for possible bugs and improvements"
        return [
            "Consider handling edge cases in subtract().",
            "add() function has bugs.",
        ]
