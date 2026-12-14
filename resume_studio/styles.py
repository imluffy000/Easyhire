"""Resume Studio layout. Colours and controls come from the shared theme."""

CSS = """
[role="dialog"] button[aria-label="Close"] { min-width:40px; min-height:40px; }
[data-testid="stAppViewContainer"] { background:#f5f7fb; }
[data-testid="stMainBlockContainer"] { max-width:1900px !important; }
.studio-title h1 { margin:0 !important; font-size:clamp(22px,2.4vw,28px) !important; }
.studio-title p { margin:2px 0 0 !important; color:#64748b !important; font-size:14px !important; }
.studio-title .target { display:inline-block; margin-top:4px; font-size:13px; font-weight:600; color:#204cdb; overflow-wrap:anywhere; }
.st-key-studio_head { flex-wrap:wrap; gap:8px; }
.st-key-studio_stages { flex-wrap:wrap; gap:6px; padding:10px 0; border-bottom:1px solid var(--line); }
[data-testid="stMain"] .st-key-studio_stages button { min-height:40px; padding:0 12px; font-size:13px; }
[data-testid="stMain"] .st-key-studio_view { display:none; }
.st-key-edit_side { background:#fff; border:1px solid #e2e8f0; border-radius:14px; padding:12px; }
.st-key-preview_side { position:sticky; top:12px; }
/* On wide screens the editor scrolls by itself, so the preview never leaves the window. */
@media (min-width:901px) {
    .st-key-edit_side { max-height:calc(100dvh - 24px); overflow-y:auto; flex-wrap:nowrap !important; position:sticky; top:12px; }
    .st-key-edit_side > * { flex-shrink:0; }
}
/* Keeps the preview column as tall as the editor, so the preview can stay in view. */
.st-key-workbench [data-testid="stColumn"]:has(.st-key-preview_side) > [data-testid="stVerticalBlock"] { height:100%; }
[data-testid="stMain"] .st-key-edit_side [role="tablist"] button { min-height:44px; padding:0 6px; border:0; border-radius:0; background:transparent; }
/* Section accordions: one level of border, an accent on the open one. */
[data-testid="stMain"] .st-key-edit_side [data-testid="stExpander"] details { border:1px solid #e2e8f0; border-radius:10px; }
[data-testid="stMain"] .st-key-edit_side [data-testid="stExpander"] details[open] { border-color:#204cdb; }
[data-testid="stMain"] .st-key-edit_side [data-testid="stExpander"] summary { min-height:48px; padding:12px 14px; gap:10px; border-radius:10px; }
[data-testid="stMain"] .st-key-edit_side [data-testid="stExpander"] summary:focus-visible { outline:3px solid #93c5fd; outline-offset:-3px; }
[data-testid="stMain"] .st-key-edit_side [data-testid="stExpander"] summary p { margin:0; font-size:15px; font-weight:600; line-height:1.4; overflow-wrap:anywhere; }
[data-testid="stMain"] .st-key-edit_side [data-testid="stExpander"] summary [data-testid="stIconMaterial"] { font-size:20px; flex:0 0 auto; }
.st-key-history, [class*="st-key-tools_"] { gap:6px; flex-wrap:wrap; }
[data-testid="stMain"] .st-key-history { flex-direction:row !important; }
.st-key-history > div { width:auto !important; flex:0 0 auto !important; }
[data-testid="stMain"] p.was { font-size:13px !important; color:#64748b !important; margin:0; }
.original { max-height:50vh; overflow:auto; white-space:pre-wrap; overflow-wrap:anywhere; font-size:13.5px; line-height:1.6; padding:12px; border:1px solid #e2e8f0; border-radius:10px; }
.diff { white-space:pre-wrap; overflow-wrap:anywhere; font-size:13.5px; line-height:1.6; padding:10px 12px; border:1px solid #e2e8f0; border-radius:10px; }
.diff small { display:block; font-weight:600; color:#64748b; }
.diff del { background:#fee2e2; color:#991b1b; }
.diff ins { background:#dcfce7; color:#14532d; text-decoration:none; }
.scores { display:flex; gap:10px; }
.scores div { flex:1; border:1px solid #e2e8f0; border-radius:10px; padding:10px 12px; }
.scores small { display:block; color:#64748b; font-size:12px; }
.scores b { font-size:30px; color:#204cdb; line-height:1.2; }
.req { border-top:1px solid #e2e8f0; padding:8px 0 2px; overflow-wrap:anywhere; }
.req b { display:block; font-size:14px; }
.req span { font-size:12px; font-weight:600; }
.req small { display:block; color:#64748b; font-size:12.5px; }
.req.yes span { color:#15803d; } .req.partly span, .req.no span { color:#b45309; }
.thumb { text-align:center; }
.thumb svg { width:100%; max-width:150px; height:auto; }
.thumb b { display:block; }
[data-testid="stMarkdownContainer"] .thumb p { font-size:13px; color:#64748b; margin:2px 0 6px; }
@media (max-width:900px) {
    [data-testid="stMain"] .st-key-studio_view { display:flex; }
    .st-key-workbench [data-testid="stHorizontalBlock"] { flex-direction:column; }
    .st-key-workbench [data-testid="stColumn"] { width:100% !important; flex:0 0 auto !important; }
    .st-key-preview_side { position:static; }
    .st-key-studio_head button { flex:1 1 auto; }
}
"""

# On narrow screens the editor and the preview are two views rather than two columns.
MOBILE_TABS = {
    "Edit": "@media (max-width:900px) { .st-key-workbench [data-testid='stColumn']:has(.st-key-preview_side) { position:absolute; left:-200vw; } }",
    "Preview": "@media (max-width:900px) { .st-key-workbench [data-testid='stColumn']:has(.st-key-edit_side) { display:none; } }",
}
