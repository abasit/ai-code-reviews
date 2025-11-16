from abc import ABC, abstractmethod
from typing import Any, Dict

class ContextGenerator(ABC):
    """
    Abstract base for language-specific context generators.
    Subclasses should implement `is_file_eligible` and `extract_patch_context`.
    """
    @property
    @abstractmethod
    def language(self) -> str:
        """Return language identifier, e.g. "python"."""
        raise NotImplementedError

    @abstractmethod
    def is_file_eligible(self, file_metadata: Dict[str, Any]) -> bool:
        """
        Return True if the file described by `file_metadata` should be processed.

        file_metadata is the dict returned by GitHub's PR files API (contains 'filename', 'patch', etc).
        """
        raise NotImplementedError

    @abstractmethod
    def generate_context(self, file_metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Given a file metadata dict, parse its 'patch' and return a dictionary with
        the minimal context needed by downstream reviewers.

        Expected minimal output shape (suggested, but subclasses control exact keys):
        {
            "filename": "<path>",
            "language": "<language>",
            "hunks": [
                {
                    "hunk_header": "<@@ -a,b +c,d @@...>",
                    "hunk_start_line_new": <int>,
                    "added_lines": ["..."],
                    "removed_lines": ["..."],
                    "context_lines": ["..."]
                },
                ...
            ],
            "source": "patch-only"  # or "raw_url" if subclass fetches full file (optional)
        }
        """
        raise NotImplementedError

    @staticmethod
    def _create_full_diff(filename: str, patch: str) -> str:
        """Convert GitHub patch format to unified diff format."""
        return f"--- a/{filename}\n+++ b/{filename}\n" + patch
