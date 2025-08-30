# utils_experience.py
import re

def get_latest_experience_block(experience_text: str) -> str:
    """
    Splits the Experience section into blocks that start with 'Client:' (or 'Company:').
    Returns the first block (assumed to be the latest, top-most).
    """
    # Normalize line endings
    t = experience_text.replace("\r\n", "\n")

    # Split into blocks starting at 'Client:' or 'Company:'
    # Keep the delimiter in the result by re-attaching it
    parts = re.split(r"(?=^Client:|^Company:)", t, flags=re.MULTILINE)
    blocks = [p.strip() for p in parts if p.strip()]

    if not blocks:
        return ""

    # First block is the latest
    return blocks[0]


def split_header_and_bullets(latest_block: str):
    """
    Split the latest block into header (Client/Role/… up to 'Responsibilities:')
    and the bullet lines under Responsibilities.
    """
    t = latest_block.replace("\r\n", "\n")
    # Find 'Responsibilities:' line (case-insensitive)
    m = re.search(r"(?im)^Responsibilities:\s*$", t)
    if not m:
        # If no explicit Responsibilities label, treat whole block as header (no bullets)
        return latest_block.strip(), []

    header = t[:m.end()].strip()  # includes "Responsibilities:"
    body = t[m.end():].strip()

    # Extract bullet lines (•, -, *). Keep order.
    bullets = re.findall(r"(?m)^(?:•|\-|\*)\s*(.+?)\s*$", body)
    bullets = [b.strip() for b in bullets if b.strip()]
    return header, bullets
