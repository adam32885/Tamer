# What's new in Tamer

Newest first. Each section is also the "What's new" text for that version's GitHub release.

## 1.24.5
- **Servers no longer restart over and over for a game update they already have.** The service Tamer asks for the latest build can be behind Steam. Tamer took its older number for an update and restarted every server at each check. Now only a newer build counts, and **Update all** skips servers that are already ahead too.
- **Stuck game updates are repaired.** If Steam keeps failing with an error such as *state is 0x6*, Tamer sets Steam's record of the installed files aside and has Steam check every file. If that doesn't work, the old record goes back. Your saves and settings aren't touched.
- **A failed update isn't retried forever.** Tamer used to say *Server files ready* and restart again at the next check. Now it alerts you, starts the server on its current build, and doesn't restart it for that build again by itself. Scheduled restarts that update and the **Update** button still try.
- **Newer ARK settings on the Game tab.** A new group has settings ARK added in 2026: how often Dragontopia's Elemental Island shuts down and for how long, limits for Tek Replicators, cloning chambers, Gachas and anchored ships, whether aquatic compartments need power, mixed packs (such as Raptors with Aberrant Raptors), and template building on saddles. Leave a setting blank to keep ARK's default.
- **Turn off the Hexagon store.** A new tick box on the Launch tab, under Server mechanics, stops players spending hexagons.
- **Club ARK is in the map list.** Studio Wildcard's minigame map (`BobsMissions_WP`) also needs mod 1005639 on the Mods tab. **Troubleshoot** tells you if the mod is missing.

## 1.24.4
- **Dragontopia is in the map list.** Pick **Dragontopia (DLC)** on the Server tab. Like the other paid maps, the server needs the Dragontopia DLC to load it.

## 1.24.3
- **Mod lookups without a CurseForge key work properly again.** The free lookup service Tamer uses when you haven't added a key moved to a new address. The old one still half-worked, so mod names and update checks carried on, but slowly (one request per mod) and over an insecure connection. Tamer now uses the new address, and keeps the old one as a backup in case the service moves again. Adding your own free key in **File > Settings** is still the most reliable option.
- **Limited CurseForge keys work now.** Some keys (for example CurseForge for Studios ones) may look mods up but aren't allowed to search. Tamer used to call these "rejected" and stop using them altogether. Now it uses your key for mod names and mod update checks, and the free proxy only for the Mods tab's search. **Test key** says exactly what your key can do. A key that really is wrong is still reported as rejected.

## 1.24.2
- The **Update all servers** window now opens big enough to show all your servers at any text size, and can be resized by dragging its edges or corners. The server list grows with the window and the text re-wraps to fit, and it can't be shrunk so small that buttons get cut off.
- **Delete the mods folder on next start:** a new tick box on the **Launch** tab makes every mod download fresh at the server's next start, which fixes broken or half-downloaded mods. It works once and then turns itself off. Tamer won't do it while another server sharing the same install folder is running, since that would break it.

## 1.24.1
- **Important fix:** when a mod update came out on a server set to **wait for an empty server** before restarting, Tamer's regular checks could stop for **every** server. That meant no backups, no scheduled restarts, no crash restarts and no Discord status message updates, while the servers kept running and Tamer looked normal. The cause: saving the Schedule tab stored **Longest wait for an empty server** as text instead of a number. That setting is now a real number, and settings already saved as text are repaired when Tamer opens. **If you're on 1.24.0 or older and use the mod update wait, update now.** Until then, closing Tamer fully and opening it again gets the checks running again.
- **Updates don't wait on an empty server:** when a game update comes out and nobody is online, the server now restarts straight away instead of counting down 15 minutes to nobody. If players are online they're warned as usual, and if everyone leaves during the countdown it restarts then. Mod update restarts work the same way. Scheduled restarts still happen at their set time.
- **Safety net:** if Tamer ever hits an unexpected error while checking one server, it now says so on that server's Log tab (once, plus again when it's working again) and carries on with the other servers. The Discord status message has its own safety net too.
- The **Discord status message** now says on the Log tab when it can't be updated (for example a deleted webhook), and when it's working again, instead of quietly staying out of date.

## 1.24.0
- **Rate events:** **Schedule tab > Rate events...** changes settings for a while, such as 2x taming and breeding every weekend, or once over a holiday. Pick the servers and the settings with their event values. Rates change at the first restart after the event starts and go back at the first restart after it ends, and the window shows exactly when for each server. Your normal values are remembered and put back. While an event is on, the header shows **EVENT:** and its name.
- **Live status message in Discord:** turn on **File > Settings > Discord > Keep a live status message** and Tamer keeps one message up to date with each server's status, players, map and any event or update, plus when it last checked. It edits the same message instead of posting new ones, and can use a webhook of its own so it sits in a #server-status channel. Player names are optional, and each server can be hidden on its Schedule tab. When Tamer closes, the message says so, unless the background service takes over.
- **Read-only files:** some server managers mark GameUserSettings.ini and other files read-only, which stopped Tamer saving to them with a bare "Access is denied". Now the Game tab shows which files are read-only, with a **Make them writable** button, and saving asks before fixing them. Starts, rate events, the admin list and copying settings say what's wrong instead of failing quietly, and **Troubleshoot** lists it. Fixed too: a `.bak` copy of a read-only file was read-only itself, so the next save failed.
- Fixed: **transfers between maps weren't being saved** for some imported clusters. If the imported launch line wrote the cluster folder with escaped quotes or extra backslashes (such as `\C:\...\New ArkData\`), Tamer kept them, and ARK got a folder that can't exist. Uploads seemed to work, but they never reached the other maps and were lost at the next restart. Tamer now cleans the path when importing, repairs a broken setting when it opens (and says so on the Log tab), and keeps the launch line's quotes right even when a folder ends in a backslash. A cluster folder that can't work is now refused in Settings, warned about at every start and in Discord, and listed by **Troubleshoot**. **If your cluster was imported, check File > Settings > General > Cluster data folder, then restart your cluster servers.**
- **About the admin list (from 1.22.0):** on some servers ASA never reads its admin list, even with the right ID in the right place, so `enablecheats <admin password>` is still needed. The Admins tab now says so. Tamer keeps writing the list in case a future ARK update starts reading it.
- **Crash details in Discord:** crash alerts now say the likely cause and what to do, and include ARK's own crash report and the last lines of ShooterGame.log, with passwords and player IDs removed.

## 1.23.0
- **Progress bar for installs and updates:** while a server installs, updates or validates, a bar under its name shows the step and how far along it is, for example "Updating: Downloading... 45% (3.9 of 8.6 GB)". The server list shows "Updating 45%" too, so you can follow **Update all** from anywhere. SteamCMD reports in bursts, so the bar can pause and then jump, and big updates often sit on "Putting files in place" for a while near the end.
- Fixed: closing the **Update all** window with the X while it was updating made Tamer forget the run. Opening the window again looked like nothing had started, with no way to cancel the remaining updates, and you could even start a second run. Now the X just hides the window (like Close), and opening it again shows where each server is, with **Cancel remaining**. A second Update all can't start until the first one is finished.

## 1.22.0
- **Admins without enablecheats:** a new **Admins** list on the Players tab. Players on it get admin powers as soon as they join. Pick an online player and click **Make admin**, or add someone by their EOS ID. Cluster servers share one list; a server outside the cluster has its own. Tamer writes ARK's `AllowedCheaterAccountIDs.txt` for you, and keeps any admins already in it. Changes work after the server's next restart.

## 1.21.1
- **Tamer now has a Discord** for questions and help: https://discord.gg/nj7tkY53gq. Open it with the **💬 Get help on Discord** link under **☕ Support Tamer** in the top-right corner, or **Help > Get help on Discord**.
- The Mods tab's **installed list is no longer squeezed** to a row or two on smaller windows and bigger text. It now has the whole right side to itself. **Details** moved under the search results (drag the line between them to resize), and the tip about restarting and passive mods shows in the Details box until you pick a mod. The Up / Down buttons are now **▲ / ▼**.

## 1.21.0
- **Rearrange your servers:** drag them up or down in the list, or use the **▲ / ▼** arrows next to "Servers" (or Ctrl+Up / Ctrl+Down). The order is saved, and Start all, Update all and auto-start follow it.
- Fixed: updating could stop with "DeleteFile failed; code 5. Access is denied" because Tamer was still running. It might be waiting on a question, sitting in the tray, or running as the background service. Now Tamer closes without asking anything when it updates, and stops the background service first (letting a running backup or update finish). The installer also closes any Tamer.exe still running from its folder, then starts the background service again if it's installed. This also fixes updates started from older versions.
- **Bigger text, and a Text size setting:** File > Settings > General > Text size offers Normal (the old size), Large (the new default) and Larger. Everything grows together and changes straight away.
- Shorter tab names, so all ten fit at the bigger sizes on laptop screens too: **Command line** is now **Launch**, **Game settings** is now **Game**, **Automation** is now **Schedule** and **Performance** is now **Stats**. Everything inside them is the same.
- Server names can now contain `"` quote marks. ARK can't read straight quotes inside its launch line, so Tamer passes them as curly quotes (The “Best” Server), which look the same in the server list. Passwords still can't contain `"` or `?`, and the welcome now checks that too.

## 1.20.0
- **Mod settings:** a new tab under Game settings for the settings mods read from GameUserSettings.ini. It lists each mod's section (such as `[StructuresPlus]`) with a best guess at which installed mod it belongs to, and its settings. You can edit, add and remove settings and sections. Only what you change is rewritten, and it stays in step with Common settings and the raw INI editor.
- **Check for updates** link in the top-right corner, next to Ko-fi. The green **⬆ Update to x.y.z** link takes its place when there's an update.
- **Help > Send a bug report...** makes one zip file to attach to a GitHub issue: Tamer's version, your Windows version, a summary of each server, and Tamer's settings and logs, plus each server's ShooterGame.log if you tick the box. Every password, API key, token and Discord webhook is removed first, and nothing is sent anywhere. It then opens the GitHub bug report form for you.
- **Bug report and feature request forms** on GitHub (New issue), so reports include what's needed to fix them.

## 1.18.3
- Fixed: importing a server whose launch line uses `\"` as its quotes, such as `SessionName=\"JAG(Just A Game) The Island\"` with no other quotes around it, cut the name at the first space (`"JAG(Just`). Tamer now reads it the way ARK does and gets the whole name. Servers already imported this way need their name fixed by hand on the Server tab, or importing again.

## 1.18.2
- **Download and install** now shows a progress window ("Downloading Tamer… 4.3 of 15.0 MB") with a **Cancel** button, instead of a silent wait. If the download or the installer can't start, Tamer says why and offers the release page. Each step is written to `manager_data\logs\update.log`.
- Fixed: without your own CurseForge API key, the Mods tab could show "(loading...)" for every installed mod, and the mod update check quietly stopped noticing new versions. The free CurseForge service Tamer uses stopped answering requests for several mods at once. Tamer now fetches them one at a time when that happens (41 mods take a few seconds). If a name really can't be found, the row says "(name not found - click Refresh)" and the reason goes to the Log tab.
- Fixed: after removing all your servers, reopening Tamer made a new blank "Server 1". Now the list stays empty and the welcome opens, so you can set up a server or import one, or click Skip.

## 1.18.1
- Fixed: after **Download and install**, the newly installed Tamer could fail to open with "Failed to load Python DLL". The update itself always worked, and opening Tamer from the Start menu was fine. Now it opens by itself, even when updating from an older version.
- Fixed: ARK's log window was hidden for servers that don't use AsaApi too (such as imported ones), which left them with no window at all. Now it's only hidden for servers started with AsaApi. A window that's already hidden comes back by itself.
- Fixed: importing a server whose launch line wraps values in escaped quotes (`\"`) left stray backslashes in its name and map, such as `\TheIsland_WP\`. Tamer now reads launch lines exactly the way Windows does.

## 1.18.0
- **Import an existing server:** File > Import existing server brings in a server you set up by hand, with a .bat file or with another manager. Pick it while it's running, pick its .bat file, or just its folder. Tamer reads the map, name, ports, passwords, mods (in order, including passive mods), cluster, flags and options, shows you a preview first, and keeps every INI setting and save, because the server stays in its own folder. The welcome links to it too.

## 1.17.1
- The update window shows release notes as plain text, without the asterisks and other formatting marks.

## 1.17.0
- **Welcome for new users:** the first time Tamer opens, a short step-by-step setup picks where to keep your servers (the drive with the most free space), sets up your first server's name, map, players and ports, and can start the install straight away. Run it again any time from **Help > Run the welcome again** to add another server.
- New servers go in the folder you picked in the welcome, instead of inside Tamer's own folder.
- The server list no longer squeezes the tab names on smaller windows. When space is tight, the Name and Map columns give way, and Status and Players always fit.

## 1.16.0
- **Tamer updates itself:** it checks for a new version once a day. When there is one, a green **⬆ Update to x.y.z** link appears in the top-right corner. Click it to see what's new and choose **Download and install**. Your settings are kept and your servers keep running. You can also use **Help > Check for Tamer updates now**, or switch the daily check off in **File > Settings > General**.
- The server list columns fit at any Windows display scaling. "Not installed" and "Players" were cut off at 150%.
- Tamer is now open source under the MIT licence.

## 1.15.2
- A **☕ Support Tamer** link to Ko-fi in the top-right corner, and in the **Help** menu.

## 1.15.1
- **Windows installer:** `Tamer-Setup-<version>.exe` installs Tamer just for you, with no admin prompt. It adds a Start menu entry and offers a desktop shortcut and start-with-Windows. Uninstalling keeps your settings, servers and backups.
- Hiding ARK's own log window now finds the real window. 1.15.0 looked for the wrong title and missed it.

## 1.15.0
- **Hide ARK's log window** (Server tab > Behaviour, on by default): only the AsaApi window shows for servers started with plugins. The server log is on Tamer's Log tab. Untick the box to bring the window back.

## 1.14.2
- **Plugins folder** button on the Plugins tab. The old "Open folder" button is now **Selected plugin's folder**.

## 1.14.1
- Scrolling up on a page that already fits the window no longer leaves an empty gap at the top.

## 1.14.0
- Tamer's green in light and dark mode: green main buttons (Start, Install / Update, Save...), coloured status dots in the server list, and green headings.

## 1.13.2
- The date columns on the Mods tab are no longer cut off, and the Active / Passive circles line up under their headings.

## 1.13.1
- The File / Help menu bar follows dark mode, and the window shows Tamer's own icon. Alt+F and Alt+H open the menus.

## 1.13.0
- **Copy to other servers:** copy one server's mods, game settings and Tamer settings to others, without changing their names, ports or passwords. A backup of each changed file is kept.

## 1.12.0
- **Wait for an empty server** before a mod update restart, with an optional time limit.

## 1.11.4
- Active and Passive mods are shown as tick circles in the installed mods list.

## 1.11.3 and earlier
- Built before Tamer had a version history here: server install and updates through SteamCMD, clusters, mods from CurseForge, AsaApi plugins, backups, schedules, Discord alerts, crash restarts, the troubleshooter, performance graphs and the background service.
