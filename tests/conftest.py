"""The tests never touch a player's saves: upstream's write to %APPDATA%."""

import os
import tempfile

_folder = tempfile.mkdtemp(prefix="echoes-tests-")
for _name in ("APPDATA", "LOCALAPPDATA", "XDG_STATE_HOME"):
    os.environ[_name] = _folder
