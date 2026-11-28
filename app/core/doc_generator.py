import json
import re
from pathlib import Path
from typing import List, Dict, Any, Optional
from app.config import settings

class LegalDocGenerator:
    """
    Automated Legal Drafting Engine.
    Generates standardized, compliant legal agreements and formal notices
    from vetted legal templates with dynamic parameter injection.
    """

    def __init__(self, templates_path: Optional[Path] = None):
        self.templates_path = templates_path or settings.TEMPLATES_FILE
        self.templates: Dict[str, Dict[str, Any]] = {}
        self._load_templates()

    def _load_templates(self):
        """Loads legal templates from disk."""
        if not self.templates_path.exists():
            print(f"[Warning] Templates file not found at {self.templates_path}")
            return

        with open(self.templates_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            self.templates = {tpl["id"]: tpl for tpl in data}
        print(f"[Info] Loaded {len(self.templates)} legal drafting templates.")

    def list_templates(self) -> List[Dict[str, Any]]:
        """Return list of templates with summary metadata and field requirements."""
        return [
            {
                "id": tpl["id"],
                "name": tpl["name"],
                "category": tpl["category"],
                "description": tpl["description"],
                "fields": tpl["fields"]
            }
            for tpl in self.templates.values()
        ]

    def get_template(self, template_id: str) -> Optional[Dict[str, Any]]:
        """Get full template by ID."""
        return self.templates.get(template_id)

    def generate_document(self, template_id: str, field_values: Dict[str, Any]) -> Dict[str, Any]:
        """Inject values into template placeholders and generate draft."""
        template = self.get_template(template_id)
        if not template:
            raise ValueError(f"Template with ID '{template_id}' not found.")

        raw_text = template["template_text"]

        # Fill default values for any missing fields
        full_values = {}
        for field in template.get("fields", []):
            fname = field["name"]
            val = field_values.get(fname)
            if val is None or str(val).strip() == "":
                val = field.get("default", f"[{field.get('label', fname)}]")
            full_values[fname] = str(val)

        # Replace {{placeholder}} tags
        def replacer(match):
            key = match.group(1).strip()
            return full_values.get(key, f"[{key.upper()}]")

        rendered_text = re.sub(r'\{\{\s*([a-zA-Z0-9_]+)\s*\}\}', replacer, raw_text)

        return {
            "template_id": template_id,
            "document_title": template["name"],
            "category": template["category"],
            "generated_text": rendered_text,
            "parameters_used": full_values
        }

# Singleton instance
doc_generator = LegalDocGenerator()
