"""Day-theme skins must not change how the page stacks.

Every skin draws its pattern on a fixed ``body::before`` at z-index 0 and
lifts the page above it with ``html[data-event=…] body > * { position:
relative }``. That alone is enough: positioned boxes with z-index auto paint
in tree order, after ``::before``.

Until 1.28.2 the rule also carried ``z-index: 1``. That made ``.app-main`` a
stacking context at layer 1, below the sidebar (z-index 50), so the z-index 60
dialogs inside it (Tilføj åbne opgaver, Flet, PDF-visning) opened half hidden
under the sidebar whenever a day-theme was active (found with the Christmas
theme, December 2026).
"""

import re

from django.conf import settings

CSS = settings.BASE_DIR / "static" / "src" / "input.css"
SKIN_RULE = re.compile(r'html\[data-event="([a-z-]+)"\] body > \* \{([^}]*)\}')


def _skin_rules() -> dict[str, str]:
    return dict(SKIN_RULE.findall(CSS.read_text()))


def test_every_skin_lifts_content_with_position_only():
    rules = _skin_rules()

    assert len(rules) >= 6, "expected one body > * rule per day-theme skin"
    for theme, body in rules.items():
        assert "position: relative" in body, theme
        assert "z-index" not in body, (
            f"{theme}: a z-index on body > * traps every dialog under the sidebar"
        )


def test_dialogs_still_outrank_the_sidebar():
    """The fix relies on the dialogs' z-index beating the sidebar's."""
    css = CSS.read_text()
    sidebar = re.search(r"\n  \.sidebar \{[^}]*z-index: (\d+);", css)
    assert sidebar, "base .sidebar rule with a z-index not found"

    templates = settings.BASE_DIR / "templates"
    for name in (
        "logbook/partials/add_existing_dialog.html",
        "logbook/partials/merge_dialog.html",
        "cves/partials/pdf_lightbox.html",
    ):
        html = (templates / name).read_text()
        dialog_z = int(re.search(r"position: fixed; inset: 0; z-index: (\d+)", html)[1])
        assert dialog_z > int(sidebar[1]), name
