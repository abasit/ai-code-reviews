from typing import Any, Dict, List
import ast
import unidiff

from app.context_generator.context_generator import ContextGenerator


class PythonContextGenerator(ContextGenerator):
    @property
    def language(self) -> str:
        return "python"

    def is_file_eligible(self, file_metadata: Dict[str, Any]) -> bool:
        return file_metadata["filename"].endswith(".py")

    def generate_context(self, file_metadata: Dict[str, Any]) -> Dict[str, Any]:
        context = {
            "filename": file_metadata.get("filename"),
            "language": self.language,
            "num_lines_added": file_metadata.get("additions"),
            "num_lines_deleted": file_metadata.get("deletions"),
            "patch": file_metadata.get("patch"),
            'hunks': self._extract_code_context_for_patch(
                file_metadata.get("filename"),
                file_metadata.get("patch"),
                file_metadata.get("contents"))
        }

        return context

    def _extract_code_context_for_patch(self, filename: str, patch: str, file_contents: str) -> List:
        file_lines = file_contents.splitlines()
        tree = ast.parse(file_contents)
        patch_set = unidiff.PatchSet(self._create_full_diff(filename, patch))[0]

        all_hunks = []
        for hunk in patch_set:
            changed_line_nos = [line.target_line_no for line in hunk if line.line_type == '+']

            enclosing_nodes = []

            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                    if any(node.lineno <= line_no <= node.end_lineno for line_no in changed_line_nos):
                        start_line = node.lineno - 1
                        end_line = node.body[0].lineno - 1 if node.body else node.end_lineno

                        signature_lines = file_lines[start_line:end_line]

                        enclosing_nodes.append({
                            'type': type(node).__name__,
                            'name': node.name,
                            'signature': '\n'.join(signature_lines).strip()
                        })

            hunk_context = {
                'hunk_header': f'@@ -{hunk.source_start},{hunk.source_length} +{hunk.target_start},{hunk.target_length} @@',
                'hunk_patch': str(hunk),
                'added_lines': [line.value for line in hunk if line.line_type == '+'],
                'removed_lines': [line.value for line in hunk if line.line_type == '-'],
                "changed_lines": changed_line_nos,
                'enclosing_nodes':enclosing_nodes,
            }
            all_hunks.append(hunk_context)

        return all_hunks
