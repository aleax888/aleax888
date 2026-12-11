"""Renders the five GitHub statistics SVG widgets."""
from __future__ import annotations

from pathlib import Path

from . import widget_templates


class SvgRenderer:
    """Renders each widget template with the shared statistics snapshot."""

    WIDGETS = (
        ("github_commits.svg", widget_templates.commits),
        ("github_recent_commits.svg", widget_templates.recent),
        ("github_highlights.svg", widget_templates.highlights),
        ("github_languages.svg", widget_templates.languages),
        ("github_account.svg", widget_templates.account),
    )

    def __init__(self, assets_dir: Path):
        self._assets_dir = assets_dir

    def render(self, stats: dict) -> list[Path]:
        """Render every SVG, returning the generated asset paths."""
        rendered = []
        for output_name, template in self.WIDGETS:
            output_path = self._assets_dir / output_name
            output_path.write_text(template(stats), encoding="utf-8")
            rendered.append(output_path)
        return rendered
