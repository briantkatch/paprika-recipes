"""User-Agent detection for Paprika Recipe Manager."""

import logging
import platform
import plistlib
import re
from pathlib import Path

logger = logging.getLogger(__name__)

# Installed app major versions to probe, newest first.
PAPRIKA_APP_MAJORS = (4, 3)

# Alamofire's default User-Agent suffix ("Alamofire/5.10.2") is compiled into
# the app's embedded framework binary; the version is read from there.
_ALAMOFIRE_RE = re.compile(rb"Alamofire/(\d+\.\d+\.\d+)")
_FRAMEWORK_BINARY = Path("Contents/Frameworks/Paprika.framework/Paprika")


def _detect_alamofire_version(app_path: Path) -> str | None:
    """Return the Alamofire version bundled in the Paprika app, if found."""
    try:
        data = (app_path / _FRAMEWORK_BINARY).read_bytes()
    except OSError:
        return None
    match = _ALAMOFIRE_RE.search(data)
    return match.group(1).decode("ascii") if match else None


def detect_user_agent() -> str | None:
    """Detect User-Agent from installed Paprika Recipe Manager application.

    Checks for Paprika Recipe Manager 4 first, then 3. Currently supports
    macOS only. Returns None on other platforms or if detection fails.

    Returns:
        User-Agent string, or None if app not found or detection fails.
    """
    if platform.system() != "Darwin":
        return None

    for major in PAPRIKA_APP_MAJORS:
        app_path = Path(f"/Applications/Paprika Recipe Manager {major}.app")
        if app_path.exists():
            return _user_agent_for_app(app_path, major)
    return None


def _user_agent_for_app(app_path: Path, major: int) -> str | None:
    """Build the User-Agent string from an installed Paprika app bundle."""
    try:
        # Read Info.plist
        plist_path = app_path / "Contents" / "Info.plist"
        if not plist_path.exists():
            return None

        with open(plist_path, "rb") as f:
            plist = plistlib.load(f)

        # Extract version info
        bundle_version = plist.get("CFBundleShortVersionString")
        build_number = plist.get("CFBundleVersion")
        bundle_id = plist.get("CFBundleIdentifier")

        if not all([bundle_version, build_number, bundle_id]):
            logger.warning(
                "Could not extract all required version info from Paprika app"
            )
            return None

        # Get macOS version
        macos_version = platform.mac_ver()[0]

        user_agent = (
            f"Paprika Recipe Manager {major}/{bundle_version} "
            + f"({bundle_id}; build:{build_number}; macOS {macos_version})"
        )

        # The app's HTTP client appends its own product token, so match it.
        alamofire_version = _detect_alamofire_version(app_path)
        if alamofire_version:
            user_agent += f" Alamofire/{alamofire_version}"

        return user_agent

    except Exception as e:
        logger.warning(f"Error detecting Paprika app User-Agent: {e}")
        return None
