# Tamer - "Tame your server"

A Windows desktop app for running ARK: Survival Ascended dedicated servers, including multi-map clusters. One person maintains it, for their own servers. It was first built in a claude.ai chat (v1.0 to v1.11.2) and moved here so changes can be run and tested on real Windows with a real ARK server.

## Ground rules
- **Python 3 standard library only.** Use tkinter/ttk, urllib, socket, ctypes and so on, with no pip dependencies, so Tamer runs from a plain Python install and builds into a single exe.
- **Keep everything in `tamer.py`.** `ark_manager.py` is only a compatibility shim for the old name.
- **Never block the UI thread.** Network and disk work runs in a `threading.Thread`, then hands results back with `self.q.put(("call", None, fn))` (also `("info"|"error", None, text)`). `App._pump` drains the queue on the Tk thread.
- **Write for someone who isn't a programmer.** Error messages say what happened and what to do next, in plain words. Add a README section for every user-facing feature.
- **Bump `APP_VERSION`** for each change the user receives.
- **Don't put test data in the real folder.** User data lives next to `tamer.py`: `manager_data/` (config.json, logs, service.json, gui.lock), plus `servers/`, `backups/` and `cluster/` by default. Run the tests with `tests/run_tests.py`, which works on a throwaway copy of the app in the temp folder.

## Layout of tamer.py (search by name; line numbers move)
- **Constants:** paths inside a server install (`SERVER_EXE_REL`, `CONFIG_REL`, `GAMELOG_REL`), `MAPS`, the CurseForge settings (`CF_*`, game id 83374), and the `CMD_FLAG_GROUPS` behind the Command line tab.
- **Helpers:** INI read/write (`ini_get`/`ini_set`), Windows process APIs through ctypes (`pid_alive`, `process_stats`, `apply_process_cpu`) and scheduling (`parse_times`, `staggered_times`, `next_occurrence`).
- **`RconClient`** speaks Source RCON. `parse_players` parses its player list.
- **`CurseForge`** handles mod search and lookups. With no key, or a key CurseForge rejects, it falls back to the free proxy at api.curse.tools. The `ASM_CF_BASE` environment variable overrides the address for tests.
- **`DiscordNotifier`** sends webhook embeds.
- **`AppConfig`** loads and saves `manager_data/config.json`. `default_server()` defines every per-server setting.
- **`Manager`** is the engine, with no GUI: start, stop and restart (with countdown warnings); `build_command`/`to_cmdline`; crash detection and auto-restart; SteamCMD install and update; "Update all", run one server at a time; backups and the second backup copy; the mod-update watcher; the memory-limit restart; timed tasks; and staggered start and restart.
- **`diagnose_server`** is the Troubleshoot button, driven by `LOG_PATTERNS`. **`check_connectivity`** covers ports, the firewall, `UPnP`, the public IP and BattleMetrics.
- **AsaApi:** `asaapi_*`, `list_plugins`, `install_plugin_zip` and `set_plugin_enabled`. Servers start through `Win64\AsaApiLoader.exe`, and Tamer tracks the real server process it launches.
- **Background service:** `ServiceAgent`/`run_service` run `tamer.py --service` as a Task Scheduler S4U task. The window and the service hand control back and forth through `gui.lock` and a localhost control socket (`service.json`).
- **`App`** is the tkinter GUI. It holds the server list plus tabs: Server, Launch (command line), Game (game settings), Mods, Plugins, Players, Schedule (automation), Messages, Stats (performance) and Log. The names are short so all ten fit at the Larger text size on a 1366-wide laptop; `gui_small` checks this. `FlowFrame` wraps button rows when the window is narrow. `ScrollFrame` makes tabs scrollable. `apply_ttk_theme` handles light and dark mode.
- **Text size:** use `ui_font(family, size, *styles)` for every font, never a plain `("Segoe UI", 9)` tuple. Those named fonts, and Tk's own (TkDefaultFont...), are resized by `set_text_scale()` (File > Settings > General > Text size).

## How ARK is launched
`ArkAscendedServer.exe <Map>?SessionName=..?Port=..?QueryPort=..?RCONEnabled=True?RCONPort=..?...?ServerAdminPassword=.. -flags`
- The `?options` go in the map string, with `ServerAdminPassword` last, followed by the `-flags`.
- `-mods=` keeps the load order.
- Passive mods (`passive_mods` in the server's settings) must also be listed in `-mods`, ahead of the rest, and are named again in `-passivemods=`.
- Cluster settings come from Settings: `-clusterid`, plus `-ClusterDirOverride`.
- SteamCMD installs app 2430930.

## Testing
`python tests/run_tests.py` runs everything this OS supports. `python tests/run_tests.py gui_passive test_cfkey` runs the named tests. Each test is a standalone script taking `<app folder> <screenshot folder>`.
- On Windows the runner starts itself on a hidden desktop (`run_on_hidden_desktop`), so test windows never pop up on the user's screen. `--show` turns that off.
- **Logic and GUI tests** (`test_core`, `test_urls`, `test_bm`, `test_cfkey`, `test_mods` and `gui_*`) run anywhere. The GUI tests drive the real `App` and stub `messagebox` so dialogs don't block. A test that hangs is usually waiting on a dialog that isn't stubbed.
- **Process tests** (`test_cmdline`, `test_crash_countdown`, `test_automation`, `test_diag_net`, `test_update_all`, `test_f4`, `test_asaapi`, `test_mod_wait`) start a pretend server through `tests/fakes.py`. On Windows that builds one real exe with PyInstaller (test-only, cached in the temp folder) which acts as both `ArkAscendedServer.exe` and `AsaApiLoader.exe`. `test_tasks_service` still doesn't run on Windows.
- Tests must never run a real install: stub `ensure_steamcmd` or `_update`, because on Windows the real ones download SteamCMD and ARK. Opening `App` with `autostart` on does this too, since auto-starting a server that isn't installed installs it.
- Screenshots need ImageMagick's `import` (Linux). Without it they are skipped.
- The tests were written on Linux under Xvfb. **Not yet verified on real Windows:** the tray icon, the Task Scheduler service and UAC prompts, the real AsaApiLoader, firewall rules and the GitHub release download. These are the most likely places for Windows bugs.

## Things learned the hard way
- **CurseForge proxy:** the base URL is `https://api.curse.tools/v1` (`CF_PROXY_BASES`), with paths `/mods/search`, `/mods` and `/mods/<id>`. It moved there from `/v1/cf` in late 2026. The old address only redirects, over plain http and not for POST, so batch lookups failed with 404. Tamer tries the address that worked last, then the other one, on a 404/405 or a connection error.
- **CurseForge keys** are 60 characters and start with `$2a$10$`. A 403 can mean the key is bad, or that it is limited: some keys (seen with CurseForge for Studios) may GET `/mods/<id>` but get 403 for `/mods/search`, `/games` and POST `/mods`. Tamer checks `/mods/<CF_PROBE_MOD>`: if that works, the key is limited (`_key_limits`) and only the refused request goes another way (search through the proxy, batch lookups one by one with the key); if it's refused too, the key is rejected and everything falls back to the proxy. Test key checks the lookup, then search. Tamer also cleans up pasted keys.
- **BattleMetrics** needs a free token (setting `battlemetrics_token`). Without one, the API returns 403.
- **UI layout:** narrow windows used to cut off the tables. Use paned windows (`initial_sash`) and `FlowFrame` button rows, and check `gui_small` after changing layout.
- **Update all:** a failed update must not leave a server stopped. Restore the server and carry on with the next one.

## Build
`build_exe.bat` runs PyInstaller (`--name Tamer --icon tamer.ico --add-data` for the icons). `Start Tamer.bat` runs it from source.

`build_installer.bat` builds the exe, then the installer from `installer/tamer.iss` (Inno Setup 6), passing `APP_VERSION` from `tamer.py`. The result is `installer/Output/Tamer-Setup-<version>.exe`.
- The install is per-user, into `AppData\Local\Programs\Tamer` with no admin prompt, because Tamer writes its data next to `Tamer.exe`. Program Files would be read-only.
- Never change `AppId` in `tamer.iss`: newer installers find older installs through it.
- The installer's "Start with Windows" writes the same `Startup\Tamer.bat` as `set_start_with_windows`. Keep the two in step.
- Uninstall never deletes data (manager_data, servers, backups).
- To test it, install silently into a temp folder (`/VERYSILENT /DIR=... /TASKS=...`), then run `unins000.exe /VERYSILENT`.

**Releasing (for Tamer's update check):**
1. Bump `APP_VERSION`, add a section for it at the top of `CHANGELOG.md` (plain words, newest first; every user-facing change goes there), then run `build_installer.bat`.
2. On https://github.com/adam32885/Tamer/releases, create a release tagged `v<version>`, and paste that version's CHANGELOG section as the notes. Tamer's update window shows them.
3. Attach `Tamer-Setup-<version>.exe`.

**The PyInstaller environment trap:** a onefile `Tamer.exe` puts `_PYI_*` variables in its environment, and anything it starts inherits them. If that chain reaches another `Tamer.exe` (installer, then "Open Tamer now"), the new one looks for the old one's unpacked files and fails with "Failed to load Python DLL ... _MEIxxxx". So:
- start such programs with `env=clean_child_env()`;
- the installer clears the variables itself in `installer/clean_env.iss`;
- `test_installer_env` covers both.

**A locked Tamer.exe** ("DeleteFile failed; code 5"): the installer can't replace a Tamer.exe that's still running. That includes one waiting on an exit question, one closed to the tray, or the background service, which a running window only pauses. So:
- the update flow calls `stop_service()`, then `_exit(quiet=True)`;
- the installer's `PrepareToInstall` closes any Tamer.exe running from `{app}`, and only from there;
- `[Run]` restarts the service task if it exists.

`test_installer_update` installs over a running stand-in. It passes its own `AppIdValue`, `AppTitle` and `TaskName`, so it can never touch a real install or service. Keep those overridable in `tamer.iss`.

Tamer (`tamer_latest`) reads the latest release, compares its tag with `APP_VERSION`, and offers the attached installer. It offers "Download and install" only to the installer's copy, i.e. when `unins000.exe` sits next to `Tamer.exe`. Other copies get the release page. `ASM_TAMER_API` overrides the address for tests.
