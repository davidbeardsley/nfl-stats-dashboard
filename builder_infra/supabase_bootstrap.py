"""Fresh-session bootstrap helpers for Supabase account setup."""

from __future__ import annotations

import json
import shutil
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class SupabaseBootstrapWorkspace:
    session_id: str
    session_dir: Path
    browser_profile_dir: Path
    storage_state_path: Path


def create_fresh_bootstrap_workspace(
    root: Path, session_id: str
) -> SupabaseBootstrapWorkspace:
    """Create an isolated bootstrap workspace with empty browser auth state."""
    session_dir = root / session_id
    if session_dir.exists():
        shutil.rmtree(session_dir)

    browser_profile_dir = session_dir / "browser-profile"
    storage_state_path = session_dir / "storage-state.json"

    browser_profile_dir.mkdir(parents=True, exist_ok=True)
    storage_state_path.write_text(
        json.dumps({"cookies": [], "origins": []}, indent=2) + "\n",
        encoding="utf-8",
    )

    return SupabaseBootstrapWorkspace(
        session_id=session_id,
        session_dir=session_dir,
        browser_profile_dir=browser_profile_dir,
        storage_state_path=storage_state_path,
    )
