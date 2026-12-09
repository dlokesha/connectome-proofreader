"""Save your CAVE token on this computer and check that it works.

The token is typed at a hidden prompt, so it stays out of your shell history and the repo.

Usage: python scripts/save_token.py
"""

import re
from getpass import getpass

from caveclient import CAVEclient

from proofreader.data.microns import DATASTACK


def clean(pasted: str) -> str:
    """Drop the spaces and quotation marks that come along when copying from the token page."""
    return pasted.strip(" \t\r\n\"'“”")


def main() -> None:
    token = clean(getpass("Paste your CAVE token (nothing will show), then press Enter: "))
    if not token:
        raise SystemExit("No token entered. Nothing was saved.")
    if not re.fullmatch(r"[0-9a-f]{32}", token):
        raise SystemExit(
            f"That doesn't look like a CAVE token: expected 32 letters and digits, got "
            f"{len(token)} characters. Nothing was saved. Copy it again and paste it once."
        )
    CAVEclient().auth.save_token(token=token, overwrite=True)
    try:
        version = CAVEclient(DATASTACK).materialize.version
    except Exception as err:  # noqa: BLE001 - any failure here gets the same advice
        raise SystemExit(
            f"Token saved, but {DATASTACK} could not be opened ({type(err).__name__}). "
            "Check that you accepted the MICrONS terms and copied the whole token."
        ) from None
    print(f"Token saved. Connected to {DATASTACK}, version {version}.")


if __name__ == "__main__":
    main()
