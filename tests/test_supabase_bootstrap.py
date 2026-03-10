import json

from builder_infra.providers import SupabaseProvider
from builder_infra.supabase_bootstrap import create_fresh_bootstrap_workspace


def test_create_fresh_bootstrap_workspace_resets_existing_auth_state(tmp_path):
    session_root = tmp_path / "bootstrap"
    stale_dir = session_root / "session-1"
    stale_profile = stale_dir / "browser-profile"
    stale_profile.mkdir(parents=True, exist_ok=True)
    (stale_profile / "Cookies").write_text("stale-cookie", encoding="utf-8")

    workspace = create_fresh_bootstrap_workspace(session_root, "session-1")

    assert workspace.browser_profile_dir.exists()
    assert (workspace.browser_profile_dir / "Cookies").exists() is False
    assert json.loads(workspace.storage_state_path.read_text(encoding="utf-8")) == {
        "cookies": [],
        "origins": [],
    }


def test_supabase_provider_creates_fresh_bootstrap_workspace(tmp_path):
    provider = SupabaseProvider()

    workspace = provider.create_bootstrap_workspace(tmp_path, "fresh-session")

    assert workspace.session_id == "fresh-session"
    assert workspace.session_dir == tmp_path / "fresh-session"
    assert workspace.browser_profile_dir == workspace.session_dir / "browser-profile"
    assert workspace.storage_state_path == workspace.session_dir / "storage-state.json"
