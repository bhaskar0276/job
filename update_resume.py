# update_resume.py
import os
import re
import datetime
import win32com.client


# ---------- helpers ----------
STOP_MARKERS_GLOBAL = (
    "TECHNICAL SKILLS", "PROFESSIONAL EXPERIENCE:", "EDUCATION", "PROJECTS"
)
STOP_MARKERS_EXPERIENCE = (
    "Client:", "Company:", "Role:", "Environment:",
) + STOP_MARKERS_GLOBAL

def load_lines(path: str):
    """Load clean lines from a txt file (strip bullets/dashes/numbers, skip blanks)."""
    if not os.path.isfile(path):
        raise FileNotFoundError(f"File not found: {path}")
    lines = []
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            s = raw.strip()
            if not s:
                continue
            # skip accidental headers
            if s.lower().startswith(("client:", "company:", "role:", "responsibilities:", "environment:")):
                continue
            # strip leading bullet chars/dashes/asterisks and numbering like "1. " / "2) "
            s = s.lstrip("•*-–—- ").strip()
            s = re.sub(r"^\d+[\.\)]\s*", "", s).strip()
            if s:
                lines.append(s)
    return lines


def _next_stop_idx(doc, start_idx: int, stop_markers) -> int | None:
    """First paragraph index >= start_idx that starts with a stop marker,
    or is inside a table (we stop before tables to avoid COM delete errors)."""
    wdWithinTable = 12  # Word constant
    for i in range(start_idx, doc.Paragraphs.Count + 1):
        p = doc.Paragraphs(i)
        txt = p.Range.Text.strip()
        # stop if we reached a known section header
        if txt and (txt.startswith(stop_markers)):
            return i
        # also stop right before tables (common in resume layouts)
        try:
            if p.Range.Information(wdWithinTable):
                return i
        except Exception:
            pass
    return None


def delete_block_until_stop(doc, start_idx: int, stop_markers) -> None:
    """Delete from start_idx up to (but not including) the next stop paragraph.
    Uses a single Range.Delete() for robustness; falls back to tolerant loop."""
    stop_idx = _next_stop_idx(doc, start_idx, stop_markers)
    if stop_idx is None or stop_idx <= start_idx:
        return  # nothing to delete

    start = doc.Paragraphs(start_idx).Range.Start
    end   = doc.Paragraphs(stop_idx).Range.Start

    try:
        doc.Range(Start=start, End=end).Delete()
        return
    except Exception:
        # Fallback: tolerant per-paragraph deletion that skips paragraphs Word refuses to delete
        i = start_idx
        while i < stop_idx and i <= doc.Paragraphs.Count:
            try:
                doc.Paragraphs(i).Range.Delete()
            except Exception:
                i += 1  # skip this one if Word won't delete it



def overwrite_bullets(doc, start_idx: int, lines):
    """
    Overwrite existing bullet paragraphs starting at start_idx.
    If we run out of existing paragraphs (rare), we append new ones preserving bullet style.
    """
    # Use Word's end-of-paragraph marker
    EOP = "\r"
    idx = start_idx

    # First pass: overwrite as many existing paragraphs as we have lines
    for line in lines:
        if idx <= doc.Paragraphs.Count:
            p = doc.Paragraphs(idx)
            # keep the existing bullet formatting by just replacing the text
            p.Range.Text = line + EOP
            try:
                # if the paragraph lost bullets somehow, re-apply
                p.Range.ListFormat.ApplyBulletDefault()
            except Exception:
                pass
            idx += 1
        else:
            break

    # If more lines remain than existing paragraphs, append new bullet paragraphs
    if idx <= doc.Paragraphs.Count and len(lines) > (idx - start_idx):
        # anchor on the last paragraph we touched
        anchor = doc.Paragraphs(idx - 1)
    else:
        anchor = doc.Paragraphs(max(start_idx, 1))

    remaining = lines[(idx - start_idx):]
    if remaining:
        wdCollapseEnd = 0  # avoids constants AttributeError
        for line in remaining:
            rng = anchor.Range
            rng.Collapse(wdCollapseEnd)
            rng.InsertParagraphAfter()
            anchor = anchor.Next()
            anchor.Range.Text = line  # no \r needed here
            try:
                anchor.Range.ListFormat.ApplyBulletDefault()
            except Exception:
                pass
            idx += 1

    # Return the next free index after what we wrote
    return idx


# ---------- updater functions ----------
def update_professional_summary(doc, lines):
    # Find "PROFESSIONAL SUMMARY:" and write bullets from the very next paragraph
    summary_idx = None
    for i in range(1, doc.Paragraphs.Count + 1):
        if doc.Paragraphs(i).Range.Text.strip().startswith("PROFESSIONAL SUMMARY:"):
            summary_idx = i
            break
    if summary_idx is None:
        raise RuntimeError("Could not find 'PROFESSIONAL SUMMARY:'")

    # Start writing right after the heading
    start = summary_idx + 1
    # Overwrite bullets from the heading downward
    end_idx = overwrite_bullets(doc, start, lines)
    # Clean any old extras until we hit a global stop marker
    # delete_until_stop(doc, end_idx, STOP_MARKERS_GLOBAL)
    delete_block_until_stop(doc, end_idx, STOP_MARKERS_GLOBAL)



def update_latest_experience(doc, lines):
    # Find 'PROFESSIONAL EXPERIENCE:'
    exp_idx = None
    for i in range(1, doc.Paragraphs.Count + 1):
        if doc.Paragraphs(i).Range.Text.strip().startswith("PROFESSIONAL EXPERIENCE:"):
            exp_idx = i
            break
    if exp_idx is None:
        raise RuntimeError("Could not find 'PROFESSIONAL EXPERIENCE:'")

    # Find first 'Client:' or 'Company:' after that => latest block start
    block_start = None
    for i in range(exp_idx + 1, doc.Paragraphs.Count + 1):
        t = doc.Paragraphs(i).Range.Text.strip()
        if t.startswith(("Client:", "Company:")):
            block_start = i
            break
    if block_start is None:
        raise RuntimeError("Could not find first Client/Company block after the heading.")

    # Find 'Responsibilities:' inside that block (case-insensitive)
    resp_idx = None
    for i in range(block_start, min(block_start + 300, doc.Paragraphs.Count + 1)):
        t_lower = doc.Paragraphs(i).Range.Text.strip().lower()
        if t_lower.startswith("responsibilities:"):
            resp_idx = i
            break
        t_norm = doc.Paragraphs(i).Range.Text.strip()
        if (t_norm.startswith(("Client:", "Company:"))) and i != block_start:
            break
    if resp_idx is None:
        raise RuntimeError("Could not find 'Responsibilities:' in latest block.")

    # Start writing on the next paragraph after 'Responsibilities:'
    start = resp_idx + 1
    # Overwrite bullets under Responsibilities
    end_idx = overwrite_bullets(doc, start, lines)
    # Delete any old extras until the next section marker
    # delete_until_stop(doc, end_idx, STOP_MARKERS_EXPERIENCE)
    delete_block_until_stop(doc, end_idx, STOP_MARKERS_GLOBAL)





    



# ---------- main ----------
if __name__ == "__main__":
    # === EDIT THESE PATHS ===
    DOC_PATH = r"C:\\Users\\tbhas\Desktop\\Test_Resume.docx"
    SUMMARY_TXT = "updated_professional_summary.txt"
    LATEST_EXP_TXT = "updated_latest_experience.txt"

    # Load the new lines from your text files
    summary_lines = load_lines(SUMMARY_TXT)
    latest_exp_lines = load_lines(LATEST_EXP_TXT)

    # Open Word and your document
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = True
    doc = word.Documents.Open(DOC_PATH)

    # Update sections
    update_professional_summary(doc, summary_lines)
    update_latest_experience(doc, latest_exp_lines)

    # Save as a time-stamped copy (avoid name-in-use issues)
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = DOC_PATH.replace(".docx", f"_updated_{ts}.docx")
    doc.SaveAs(out_path)
    print(f"✅ Saved: {out_path}")

    # leave Word open so you can review
    # doc.Close(False); word.Quit()
