"""
Presentation-only CSS for Learnova AI.

Single Responsibility: the app's look and feel lives here, not
inside routing logic, so restyling never risks breaking behavior.

PHASE 1 — Shared design system:
- CSS variables for the finalized Learnova palette (dark navy surfaces,
  soft lavender highlights, violet accents), typography, spacing, radii,
  borders, shadows and gradients.
- Gradients reserved for hero sections and primary buttons; cards use
  solid backgrounds with subtle borders and shadows.
- Reusable component styling: buttons, inputs, cards, alerts,
  metrics, dataframes, expanders and sidebar navigation.
- No cyan accents anywhere; one consistent purple/violet theme.
- Dashboard helper classes (lnv-*) moved here from pages.py so every
  page can reuse the same card system (Phase 2+).
"""

BASE_CSS = """
<style>

/* =========================================================
   Design tokens
   ========================================================= */
:root {
    /* Surfaces (dark navy) */
    --lnv-bg-0: #0b1020;            /* app background */
    --lnv-bg-1: #11182b;            /* sidebar / deep surface */
    --lnv-bg-2: #171f35;            /* main cards, forms, metrics */
    --lnv-bg-3: #202944;            /* secondary cards, inputs, raised elements */
    --lnv-bg-4: #2a3556;            /* hover / elevated surface */

    /* Accent (soft lavender / violet) */
    --lnv-accent: #9b83f5;
    --lnv-accent-strong: #8065e9;
    --lnv-accent-soft: #c4b5fd;

    /* Text */
    --lnv-text: #f5f3ff;            /* primary text */
    --lnv-text-body: #c4c8da;       /* body / secondary text */
    --lnv-text-muted: #929bb5;      /* captions, labels */
    --lnv-text-faint: #7e86a3;      /* hints, placeholders */

    /* Semantic */
    --lnv-success: #4ade80;
    --lnv-warning: #fbbf24;
    --lnv-error: #fb7185;
    --lnv-info: #9b83f5;

    /* Borders (lavender-tinted, subtle) */
    --lnv-border: rgba(196, 181, 253, 0.13);
    --lnv-border-strong: rgba(196, 181, 253, 0.28);
    --lnv-border-input: rgba(196, 181, 253, 0.25);

    /* Radii */
    --lnv-radius-sm: 8px;
    --lnv-radius-md: 12px;
    --lnv-radius-lg: 16px;
    --lnv-radius-xl: 20px;

    /* Spacing scale */
    --lnv-space-1: 4px;
    --lnv-space-2: 8px;
    --lnv-space-3: 12px;
    --lnv-space-4: 16px;
    --lnv-space-5: 24px;
    --lnv-space-6: 32px;

    /* Shadows (softer, less black-heavy) */
    --lnv-shadow-sm: 0 2px 10px rgba(6, 9, 22, 0.35);
    --lnv-shadow-md: 0 6px 20px rgba(6, 9, 22, 0.40);
    --lnv-shadow-glow: 0 4px 16px rgba(128, 101, 233, 0.28);

    /* Gradients — reserved for hero sections and primary buttons */
    --lnv-gradient-app: linear-gradient(135deg, #0b1020, #11182b);
    --lnv-gradient-accent: linear-gradient(135deg, #9b83f5, #8065e9);
    --lnv-gradient-hero: linear-gradient(135deg, #171f35 0%, #1e2547 55%, #2a2550 100%);

    /* Typography */
    --lnv-font: "Segoe UI", "Inter", -apple-system, BlinkMacSystemFont,
                Roboto, "Helvetica Neue", Arial, sans-serif;
    --lnv-font-size-xs: 0.74rem;
    --lnv-font-size-sm: 0.82rem;
    --lnv-font-size-base: 0.95rem;
    --lnv-font-size-lg: 1.08rem;
    --lnv-font-size-xl: 1.35rem;
    --lnv-font-size-2xl: 1.75rem;
}

/* =========================================================
   Base
   ========================================================= */

/* Main application */
.stApp {
    background: var(--lnv-gradient-app);
    color: var(--lnv-text);
    font-family: var(--lnv-font);
}

/* Main content */
[data-testid="stAppViewContainer"] {
    background: transparent;
}

[data-testid="stHeader"] {
    background: transparent;
}

/* =========================================================
   Typography
   ========================================================= */

h1, h2, h3, h4, h5, h6, p, label, span, li {
    font-family: var(--lnv-font);
}

h1 {
    color: var(--lnv-text) !important;
    font-size: var(--lnv-font-size-2xl) !important;
    font-weight: 700 !important;
    letter-spacing: -0.3px;
}

h2 {
    color: var(--lnv-text) !important;
    font-size: var(--lnv-font-size-xl) !important;
    font-weight: 700 !important;
}

h3 {
    color: var(--lnv-text) !important;
    font-size: var(--lnv-font-size-lg) !important;
    font-weight: 600 !important;
}

h4 {
    color: var(--lnv-text) !important;
    font-weight: 600 !important;
}

p, label, span {
    color: var(--lnv-text);
}

.stMarkdown p {
    color: var(--lnv-text-body);
    font-size: var(--lnv-font-size-base);
    line-height: 1.6;
}

/* Captions and help text */
[data-testid="stCaptionContainer"], .stCaption {
    color: var(--lnv-text-muted) !important;
    font-size: var(--lnv-font-size-sm) !important;
}

/* Form labels above inputs */
[data-testid="stWidgetLabel"] p {
    color: var(--lnv-text-body) !important;
    font-size: var(--lnv-font-size-sm) !important;
    font-weight: 500;
    margin-bottom: var(--lnv-space-1);
}

/* =========================================================
   Sidebar
   ========================================================= */

[data-testid="stSidebar"] {
    background: var(--lnv-bg-1);
    border-right: 1px solid var(--lnv-border);
}

[data-testid="stSidebar"] * {
    color: var(--lnv-text);
}

/* Sidebar section labels (e.g. "NAVIGATION") */
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {
    color: var(--lnv-text-faint) !important;
    font-size: 0.72rem !important;
    letter-spacing: 1.4px;
    text-transform: uppercase;
    font-weight: 600;
}

/* Sidebar navigation as pill list with active-page highlight */
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: transparent;
    border: 1px solid transparent;
    border-radius: var(--lnv-radius-sm);
    padding: 7px 12px;
    margin: 2px 0;
    transition: background 0.15s ease, border-color 0.15s ease;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(155, 131, 245, 0.10);
}

/* Selected (active) page */
[data-testid="stSidebar"] [data-testid="stRadio"] label[data-checked="true"],
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
    background: var(--lnv-gradient-accent);
    border-color: rgba(196, 181, 253, 0.35);
    box-shadow: var(--lnv-shadow-glow);
}

/* Active pill text */
[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) * {
    color: #ffffff !important;
}

/* Hide the radio dot for a clean pill look, keep the clickable circle */
[data-testid="stSidebar"] [data-testid="stRadio"] label > div:first-child {
    display: none;
}

/* Sidebar divider */
[data-testid="stSidebar"] hr {
    border-color: var(--lnv-border);
    margin: var(--lnv-space-4) 0;
}

/* Sidebar logout button — secondary (outlined) style */
[data-testid="stSidebar"] .stButton button {
    background: transparent;
    color: var(--lnv-text-body) !important;
    border: 1px solid var(--lnv-border-strong);
    border-radius: var(--lnv-radius-sm);
    width: 100%;
}

[data-testid="stSidebar"] .stButton button:hover {
    background: rgba(155, 131, 245, 0.12);
    border-color: var(--lnv-accent);
    color: var(--lnv-text) !important;
}

/* =========================================================
   Buttons
   ========================================================= */

/* Primary / default buttons — purple gradient */
.stButton button,
.stFormSubmitButton button {
    background: var(--lnv-gradient-accent);
    color: #ffffff !important;
    border: 1px solid transparent;
    border-radius: var(--lnv-radius-sm);
    padding: 8px 18px;
    font-weight: 600;
    font-size: var(--lnv-font-size-base);
    transition: filter 0.15s ease, box-shadow 0.15s ease;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    filter: brightness(1.12);
    box-shadow: var(--lnv-shadow-glow);
    border: 1px solid rgba(196, 181, 253, 0.45);
    color: #ffffff !important;
}

.stButton button:focus,
.stFormSubmitButton button:focus {
    color: #ffffff !important;
    box-shadow: 0 0 0 2px rgba(155, 131, 245, 0.35);
}

/* Secondary buttons (type="secondary") — outlined */
.stButton button[kind="secondary"],
[data-testid="baseButton-secondary"] {
    background: transparent;
    color: var(--lnv-text-body) !important;
    border: 1px solid var(--lnv-border-strong);
}

.stButton button[kind="secondary"]:hover,
[data-testid="baseButton-secondary"]:hover {
    background: rgba(155, 131, 245, 0.12);
    border-color: var(--lnv-accent);
    color: var(--lnv-text) !important;
}

/* =========================================================
   Inputs — Streamlit 1.68 (react-aria based widgets).

   Selector notes (verified against Streamlit 1.68 bundle):
   - Every text-like widget renders a real <input>/<textarea> inside a
     wrapper whose theme background is `secondaryBg` (light grey in the
     default Light base theme). We force that wrapper AND the native
     control to the dark palette.
   - Testids: stTextInputField, stTextAreaRootElement, stNumberInputField,
     stDateInputField, stTimeInputTimeDisplay, stChatInputTextArea,
     stMultiSelect (tags container), stSelectbox.
   - Focus state uses [data-focus-within] on the wrapper, not :focus on
     the control, so both are covered.
   - Native date/time pickers keep a light widget chrome; color-scheme
     dark forces their calendar/clock popup to dark as well.
   ========================================================= */

:root {
    /* Native widget chrome (scrollbars, date/time pickers) renders dark */
    color-scheme: dark;
}

.stApp,
[data-testid="stAppViewContainer"] {
    color-scheme: dark;
}

/* --- Shared dark surface for every text-like widget ------------------- */

/* Wrapper containers that carry the light `secondaryBg` in 1.68 */
[data-testid="stTextInputRootElement"],
[data-testid="stTextAreaRootElement"],
[data-testid="stNumberInputContainer"],
[data-testid="stDateInputField"],
[data-testid="stTimeInputTimeDisplay"],
[data-testid="stSelectbox"] [data-focus-within],
[data-testid="stMultiSelectTagsContainer"] {
    background-color: var(--lnv-bg-3) !important;
    border-color: var(--lnv-border-input) !important;
    color: var(--lnv-text) !important;
}

/* The native controls themselves (kept in sync with the wrappers) */
.stTextInput input,
.stNumberInput input,
.stTextArea textarea,
[data-testid="stDateInput"] input,
[data-testid="stTimeInput"] input,
[data-testid="stSelectbox"] input,
[data-testid="stMultiSelect"] input {
    background-color: var(--lnv-bg-3) !important;
    color: var(--lnv-text) !important;
    -webkit-text-fill-color: var(--lnv-text) !important;
    caret-color: var(--lnv-text) !important;
    border: 1px solid var(--lnv-border-input) !important;
    border-radius: var(--lnv-radius-sm);
    font-size: var(--lnv-font-size-base);
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
}

/* Focused state — accent border ring (wrapper + control variants) */
.stTextInput input:focus,
.stNumberInput input:focus,
.stTextArea textarea:focus,
[data-testid="stDateInput"] input:focus,
[data-testid="stTimeInput"] input:focus,
[data-testid="stTextInputRootElement"][data-focus-within],
[data-testid="stTextAreaRootElement"][data-focus-within],
[data-testid="stNumberInputContainer"][data-focus-within],
[data-testid="stDateInputField"][data-focus-within],
[data-testid="stTimeInputTimeDisplay"][data-focus-within] {
    border-color: var(--lnv-accent) !important;
    box-shadow: 0 0 0 2px rgba(155, 131, 245, 0.25) !important;
}

/* Placeholder / hint text — muted lavender-grey, clearly readable */
.stTextInput input::placeholder,
.stNumberInput input::placeholder,
.stTextArea textarea::placeholder,
[data-testid="stSelectbox"] input::placeholder,
[data-testid="stMultiSelect"] input::placeholder,
[data-testid="stDateInputField"] [data-placeholder],
[data-testid="stTimeInput"] [data-placeholder] {
    color: var(--lnv-text-muted) !important;
    -webkit-text-fill-color: var(--lnv-text-muted) !important;
    opacity: 1 !important;
}

/* Disabled state — muted but readable (not washed-out grey-on-grey) */
.stTextInput input:disabled,
.stNumberInput input:disabled,
.stTextArea textarea:disabled,
[data-testid="stDateInput"] input:disabled,
[data-testid="stTimeInput"] input:disabled,
[data-testid="stTextInputRootElement"][data-disabled],
[data-testid="stTextAreaRootElement"][data-disabled],
[data-testid="stNumberInputContainer"][data-disabled],
[data-testid="stDateInputField"][data-disabled],
[data-testid="stTimeInputTimeDisplay"][data-disabled] {
    background-color: var(--lnv-bg-2) !important;
    color: var(--lnv-text-muted) !important;
    -webkit-text-fill-color: var(--lnv-text-muted) !important;
    border-color: rgba(196, 181, 253, 0.10) !important;
    opacity: 1;
    cursor: not-allowed;
}

/* Error state keeps the semantic red, readable on dark */
[data-testid="stTextInputRootElement"][data-invalid],
[data-testid="stTextAreaRootElement"][data-invalid],
[data-testid="stNumberInputContainer"][data-invalid],
[data-testid="stDateInputField"][data-has-error],
[data-testid="stTimeInputTimeDisplay"][data-has-error] {
    border-color: var(--lnv-error) !important;
    background-color: rgba(251, 113, 133, 0.08) !important;
}

/* --- Chat input -------------------------------------------------------- */

[data-testid="stChatInput"] textarea,
[data-testid="stChatInputTextArea"] {
    color: var(--lnv-text) !important;
    -webkit-text-fill-color: var(--lnv-text) !important;
    caret-color: var(--lnv-text) !important;
    background-color: var(--lnv-bg-3) !important;
    border: 1px solid var(--lnv-border-input) !important;
    border-radius: var(--lnv-radius-md) !important;
}

[data-testid="stChatInput"] textarea:focus,
[data-testid="stChatInputTextArea"]:focus {
    border-color: var(--lnv-accent) !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: var(--lnv-text-muted) !important;
    -webkit-text-fill-color: var(--lnv-text-muted) !important;
    opacity: 1 !important;
}

[data-testid="stChatInput"] textarea:disabled {
    background-color: var(--lnv-bg-2) !important;
    color: var(--lnv-text-muted) !important;
    -webkit-text-fill-color: var(--lnv-text-muted) !important;
    opacity: 1;
}

/* --- Radio buttons & checkboxes ---------------------------------------- */

.stRadio label,
.stCheckbox label,
[data-testid="stRadioOption"],
[data-testid="stCheckbox"] {
    color: var(--lnv-text-body);
}

.stRadio [role="radiogroup"] label div,
.stCheckbox span[data-testid="stMarkdownContainer"] {
    color: var(--lnv-text-body);
}

/* Selected control dot / checkmark: lavender fill, readable tick */
.stRadio input:checked + div,
.stCheckbox input:checked + div {
    background-color: var(--lnv-accent) !important;
    border-color: var(--lnv-accent) !important;
    color: #ffffff !important;
}

/* Hover feedback on option rows */
.stRadio label:hover,
.stCheckbox label:hover {
    color: var(--lnv-text);
}

/* --- Selectbox / Multiselect ------------------------------------------- */

/* The trigger field (1.68 renders an input inside a bordered wrapper) */
[data-testid="stSelectbox"] [data-baseweb="select"] > div,
[data-testid="stMultiSelect"] > div > div:first-child {
    background-color: var(--lnv-bg-3) !important;
}

[data-testid="stSelectbox"],
[data-testid="stMultiSelect"] {
    color: var(--lnv-text);
}

/* Selected value / tag chips inside multiselect: lavender highlight */
[data-testid="stMultiSelect"] [data-tag] {
    background-color: rgba(155, 131, 245, 0.22) !important;
    color: var(--lnv-text) !important;
    border-color: rgba(196, 181, 253, 0.40) !important;
}

/* --- Dropdown menus, popovers, date/time pickers ------------------------ */

/* Overlay portals live outside .stApp at document level */
[data-testid="stSelectboxVirtualDropdown"],
[data-testid="stMultiSelectDropdown"],
[data-testid="stPopoverBody"],
[data-testid="stDateInputCalendar"],
[data-testid="stDateInputQuickSelectPopover"] {
    background-color: var(--lnv-bg-2) !important;
    border: 1px solid var(--lnv-border-strong) !important;
    border-radius: var(--lnv-radius-md) !important;
    box-shadow: var(--lnv-shadow-md) !important;
    color-scheme: dark;
}

/* Catch-all for react-aria overlay roots rendered into document.body */
[data-st-overlay-root="true"] {
    background-color: var(--lnv-bg-2) !important;
    border: 1px solid var(--lnv-border-strong) !important;
    color: var(--lnv-text) !important;
}

/* Option rows inside dropdown menus */
[data-testid="stSelectboxVirtualDropdown"] li,
[data-testid="stSelectboxVirtualDropdown"] [role="option"],
[data-testid="stMultiSelectDropdown"] li,
[data-testid="stMultiSelectDropdown"] [role="option"],
[data-testid="stPopoverBody"] [role="menuitem"] {
    background-color: transparent !important;
    color: var(--lnv-text-body) !important;
}

/* Hovered / focused option — soft lavender highlight (visible) */
[data-testid="stSelectboxVirtualDropdown"] [data-hovered],
[data-testid="stSelectboxVirtualDropdown"] [data-focused],
[data-testid="stMultiSelectDropdown"] [data-hovered],
[data-testid="stMultiSelectDropdown"] [data-focused],
[data-testid="stPopoverBody"] [role="menuitem"]:hover {
    background-color: rgba(155, 131, 245, 0.18) !important;
    color: var(--lnv-text) !important;
}

/* Selected option — stronger lavender highlight */
[data-testid="stSelectboxVirtualDropdown"] [aria-selected="true"],
[data-testid="stMultiSelectDropdown"] [aria-selected="true"] {
    background-color: rgba(128, 101, 233, 0.30) !important;
    color: var(--lnv-text) !important;
}

/* Date picker cells (react-aria CalendarCell) */
[data-testid="stDateInputCalendar"] [data-selected] {
    background-color: var(--lnv-accent-strong) !important;
    color: #ffffff !important;
}

[data-testid="stDateInputCalendar"] [data-hovered],
[data-testid="stDateInputCalendar"] [data-focused] {
    background-color: rgba(155, 131, 245, 0.18) !important;
}

[data-testid="stDateInputCalendar"] td,
[data-testid="stDateInputCalendar"] th,
[data-testid="stDateInputCalendar"] [role="spinbutton"] {
    color: var(--lnv-text-body) !important;
}

/* =========================================================
   Cards / forms / containers
   ========================================================= */

[data-testid="stForm"] {
    background: var(--lnv-bg-2);
    padding: var(--lnv-space-5);
    border-radius: var(--lnv-radius-lg);
    border: 1px solid var(--lnv-border);
    box-shadow: var(--lnv-shadow-sm);
}

[data-testid="stDataFrame"] {
    border: 1px solid var(--lnv-border);
    border-radius: var(--lnv-radius-md);
    color: var(--lnv-text-body);
}

/* Expander */
[data-testid="stExpander"] {
    background: var(--lnv-bg-2);
    border: 1px solid var(--lnv-border) !important;
    border-radius: var(--lnv-radius-lg) !important;
}

[data-testid="stExpander"] summary {
    color: var(--lnv-text) !important;
}

/* Bordered containers */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: var(--lnv-bg-2);
    border: 1px solid var(--lnv-border) !important;
    border-radius: var(--lnv-radius-lg) !important;
}

/* Dividers */
hr {
    border-color: var(--lnv-border);
}

/* =========================================================
   Metrics
   ========================================================= */

[data-testid="stMetric"] {
    background: var(--lnv-bg-2);
    border: 1px solid var(--lnv-border);
    padding: 18px;
    border-radius: var(--lnv-radius-lg);
}

[data-testid="stMetricLabel"] {
    color: var(--lnv-text-muted) !important;
}

[data-testid="stMetricValue"] {
    color: var(--lnv-accent-soft) !important;
}

[data-testid="stMetricDelta"] svg {
    fill: var(--lnv-success);
}

/* =========================================================
   Alerts (semantic, tinted — readable on dark)
   ========================================================= */

[data-testid="stAlert"] {
    border-radius: var(--lnv-radius-md);
    border: 1px solid var(--lnv-border);
    background: var(--lnv-bg-2) !important;
}

[data-testid="stAlert"] p,
[data-testid="stAlert"] span {
    color: var(--lnv-text-body) !important;
}

/* Info */
[data-testid="stAlert"][data-baseweb="notification"] {
    background: rgba(155, 131, 245, 0.10) !important;
    border-color: rgba(155, 131, 245, 0.35) !important;
}

/* Success */
div[data-testid="stAlert"]:has([data-testid="stSuccessIcon"]) {
    background: rgba(74, 222, 128, 0.10) !important;
    border-color: rgba(74, 222, 128, 0.35) !important;
}

/* Warning */
div[data-testid="stAlert"]:has([data-testid="stWarningIcon"]) {
    background: rgba(251, 191, 36, 0.10) !important;
    border-color: rgba(251, 191, 36, 0.35) !important;
}

/* Error / exception */
div[data-testid="stAlert"]:has([data-testid="stErrorIcon"]),
div[data-testid="stAlert"]:has([data-testid="stExceptionIcon"]) {
    background: rgba(251, 113, 133, 0.10) !important;
    border-color: rgba(251, 113, 133, 0.35) !important;
}

/* Icons follow the alert type; default to accent, never cyan */
[data-testid="stAlert"] svg {
    fill: var(--lnv-info) !important;
}

div[data-testid="stAlert"]:has([data-testid="stSuccessIcon"]) svg {
    fill: var(--lnv-success) !important;
}

div[data-testid="stAlert"]:has([data-testid="stWarningIcon"]) svg {
    fill: var(--lnv-warning) !important;
}

div[data-testid="stAlert"]:has([data-testid="stErrorIcon"]) svg,
div[data-testid="stAlert"]:has([data-testid="stExceptionIcon"]) svg {
    fill: var(--lnv-error) !important;
}

/* =========================================================
   Links
   ========================================================= */

a {
    color: var(--lnv-accent-soft) !important;
    text-decoration: none;
}

a:hover {
    color: var(--lnv-accent) !important;
}

/* Spinner */
.stSpinner > div {
    border-top-color: var(--lnv-accent) !important;
}

/* Scrollbars */
::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}

::-webkit-scrollbar-track {
    background: transparent;
}

::-webkit-scrollbar-thumb {
    background: rgba(155, 131, 245, 0.30);
    border-radius: 8px;
}

::-webkit-scrollbar-thumb:hover {
    background: rgba(155, 131, 245, 0.50);
}

/* Chat messages on dark background */
[data-testid="stChatMessage"] {
    background: var(--lnv-bg-2);
    border: 1px solid var(--lnv-border);
    border-radius: var(--lnv-radius-lg);
}

/* File uploader — dark surface with subtle lavender dashed border */
[data-testid="stFileUploaderDropzone"],
[data-testid="stFileUploaderDropzone"] [data-testid="stFileUploaderDropzoneInstructions"] {
    background: var(--lnv-bg-2);
    color: var(--lnv-text-body);
}

[data-testid="stFileUploaderDropzone"] {
    border: 1px dashed var(--lnv-border-strong) !important;
    border-radius: var(--lnv-radius-lg) !important;
    color: var(--lnv-text-body);
}

[data-testid="stFileUploaderDropzone"]:hover {
    border-color: rgba(196, 181, 253, 0.45) !important;
}

[data-testid="stFileUploaderDropzone"] button {
    background: transparent;
    border: 1px solid var(--lnv-border-strong);
    color: var(--lnv-text-body) !important;
}

[data-testid="stFileUploaderDropzone"] button:hover {
    border-color: var(--lnv-accent);
    color: var(--lnv-text) !important;
}

/* =========================================================
   Shared dashboard card system (moved from pages.py)
   ========================================================= */

.lnv-hero {
    background: var(--lnv-gradient-hero);
    border: 1px solid rgba(196, 181, 253, 0.22);
    border-radius: var(--lnv-radius-xl);
    padding: 28px 32px;
    margin-bottom: 22px;
    box-shadow: var(--lnv-shadow-md);
}

.lnv-hero h1 {
    margin: 0;
    font-size: var(--lnv-font-size-2xl);
    color: #ffffff;
}

.lnv-hero p {
    margin: 6px 0 0 0;
    color: var(--lnv-text-body);
    font-size: 1rem;
}

.lnv-hero .lnv-greeting {
    color: var(--lnv-accent-soft);
    font-weight: 600;
    letter-spacing: 0.4px;
    text-transform: uppercase;
    font-size: 0.8rem;
}

.lnv-stat-card {
    background: var(--lnv-bg-2);          /* solid, no gradient */
    border: 1px solid rgba(196, 181, 253, 0.16);
    border-radius: var(--lnv-radius-lg);
    padding: 18px 20px;
    height: 100%;
    box-shadow: var(--lnv-shadow-sm);
    transition: transform 0.18s ease, border-color 0.18s ease;
}

.lnv-stat-card:hover {
    transform: translateY(-3px);
    border-color: rgba(196, 181, 253, 0.42);
    box-shadow: var(--lnv-shadow-md);
}

.lnv-stat-icon {
    width: 38px; height: 38px;
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-size: 19px;
    margin-bottom: 10px;
    background: rgba(155, 131, 245, 0.16);
}

.lnv-stat-value {
    font-size: 1.7rem;
    font-weight: 700;
    color: var(--lnv-accent-soft);
    line-height: 1.15;
}

.lnv-stat-label {
    font-size: 0.82rem;
    color: var(--lnv-text-muted);
    margin-top: 4px;
}

.lnv-stat-sub {
    font-size: 0.74rem;
    color: var(--lnv-text-faint);
    margin-top: 6px;
}

.lnv-section-title {
    font-size: var(--lnv-font-size-lg);
    font-weight: 700;
    color: var(--lnv-text);
    margin: 26px 0 4px 0;
}

.lnv-section-caption {
    font-size: 0.85rem;
    color: var(--lnv-text-muted);
    margin-bottom: 12px;
}

.lnv-activity-card {
    background: var(--lnv-bg-2);
    border: 1px solid rgba(196, 181, 253, 0.14);
    border-radius: 14px;
    padding: 14px 18px;
    display: flex;
    align-items: center;
    gap: 16px;
}

.lnv-activity-score {
    min-width: 62px;
    text-align: center;
    font-weight: 700;
    font-size: 0.95rem;
    border-radius: 10px;
    padding: 8px 6px;
}

.lnv-score-good { background: rgba(74, 222, 128, 0.14); color: var(--lnv-success); }
.lnv-score-mid  { background: rgba(251, 191, 36, 0.14); color: var(--lnv-warning); }
.lnv-score-bad  { background: rgba(251, 113, 133, 0.14); color: var(--lnv-error); }

.lnv-activity-topic {
    font-weight: 600;
    color: var(--lnv-text);
}

.lnv-activity-meta {
    font-size: 0.78rem;
    color: var(--lnv-text-muted);
}

.lnv-action-card {
    background: var(--lnv-bg-3);           /* solid secondary card */
    border: 1px solid rgba(196, 181, 253, 0.16);
    border-radius: var(--lnv-radius-lg);
    padding: 20px;
    height: 100%;
    box-shadow: var(--lnv-shadow-sm);
    transition: transform 0.18s ease, border-color 0.18s ease;
}

.lnv-action-card:hover {
    transform: translateY(-3px);
    border-color: rgba(155, 131, 245, 0.50);
    box-shadow: var(--lnv-shadow-md);
}

.lnv-action-icon {
    font-size: 26px;
    margin-bottom: 8px;
}

.lnv-action-title {
    font-weight: 700;
    color: var(--lnv-text);
    font-size: 1rem;
}

.lnv-action-desc {
    font-size: 0.82rem;
    color: var(--lnv-text-muted);
    margin-top: 6px;
    line-height: 1.45;
}

.lnv-empty {
    background: var(--lnv-bg-2);
    border: 1px dashed rgba(196, 181, 253, 0.3);
    border-radius: var(--lnv-radius-lg);
    padding: 32px 24px;
    text-align: center;
}

.lnv-empty .lnv-empty-icon { font-size: 34px; margin-bottom: 8px; }

.lnv-empty .lnv-empty-title {
    font-weight: 700;
    color: var(--lnv-text);
    font-size: 1.05rem;
}

.lnv-empty .lnv-empty-desc {
    font-size: 0.86rem;
    color: var(--lnv-text-muted);
    margin-top: 6px;
}

@media (max-width: 768px) {
    .lnv-hero { padding: 20px; }
    .lnv-hero h1 { font-size: var(--lnv-font-size-xl); }
}

</style>
"""

MENU_ITEMS = [
    "Dashboard",
    "My Profile",
    "AI Tutor",
    "Study Materials",
    "Quiz Generator",
    "Performance Analytics",
    "Study Planner",
]
