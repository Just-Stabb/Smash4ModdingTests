# Smash 4 netplay: the friend beta (F1)

A test build of Cemu that plays Super Smash Bros. for Wii U online with rollback, between two PCs over Radmin VPN. It is a
beta: a match may refuse to start, go out of sync or crash. The logs it writes tell us why, so please send them every time.

## 1. What you need

- A Windows PC with Cemu already running **your own** Smash 4 dump (update v288) **with the modpack** installed. Both players
  need the same modpack version, with the same exe file: the build checks it and says so if not.
- **Radmin VPN** (free, radmin-vpn.com). Install it, then both join the same network (Network > Join network, with the name and
  password the host made). Each PC gets an address that starts with `26.`.
- A controller for yourself, and your keyboard.
- Voice chat, to agree on fighters and to start together.

## 2. Install the build

1. Unzip the kit into a **new, empty folder** (for example `C:\Smash4Netplay`). Never over your normal Cemu.
2. Settings: if your normal Cemu has a `portable` folder next to its `Cemu.exe`, copy that `portable` folder into the new folder.
   (An old Cemu that keeps `settings.xml` next to `Cemu.exe`: copy `settings.xml`, `controllerProfiles` and `graphicPacks`.)
   Otherwise there is nothing to copy: the new Cemu uses the settings, games and mods your normal Cemu keeps in `%APPDATA%\Cemu`.
3. Open the new `Cemu.exe` once and check that Smash 4 is in the list and starts with the modpack. Close it.

## 3. Windows Firewall

The first time a match starts, Windows asks whether Cemu may use the network. Tick **both Private and Public** (Radmin's network
counts as Public) and click Allow. If you missed it: Windows Security > Firewall & network protection > Allow an app through
firewall > Change settings > tick Private and Public for this Cemu (or "Allow another app" and pick the new `Cemu.exe`).

## 4. Controllers (Cemu: Options > Input settings)

- **Controller 1**: emulated controller **Wii U Pro Controller**, your own controller. Map the buttons, save.
- **Controller 2**: emulated controller **Wii U Pro Controller**, the **keyboard**. It only picks the other player's fighter.
- Controllers 3 to 8: none (no Wii U GamePad).

Both PCs the same way. If they don't match, the match is refused and the message says which controller is wrong.

## 5. The match (both PCs exactly the same)

- **Smash** (not 8-Player). Rules: **Time, 2 minutes**; **items off**; **custom fighters off**; the rest as the game sets it.
- **Fighters from the original game** (not the modpack's new ones), the same colours on both PCs. For the first matches:
  **Mario and Donkey Kong on Kongo Jungle 64** (what we tested). Then try others and tell us which.
- **No name tags** (keep the default P1 / P2 names: default controls).
- **The host's fighter is P1, the guest's is P2, on both PCs.** The order you press A in the character select gives the slots:
  - the host presses A on their **controller** first (P1), then on the **keyboard** (P2) and picks the guest's fighter there;
  - the guest presses A on the **keyboard** first (P1) and picks the host's fighter there, then on their **controller** (P2).

## 6. Playing

1. **Host:** double-click `F1_host.bat` in the new folder. Its window shows your Radmin address (`26.x.x.x`): tell it to the
   other player. Cemu opens: start Smash 4, set up the match, start it. The picture stops on the first frame: it is waiting.
2. **Guest:** double-click `F1_join.bat`, type the host's `26.x.x.x` address, press Enter. Start Smash 4, the same match, start it.
3. A second or two after both are in, the match starts on both PCs. Play.
4. On the results screen, press A for **your own** player only. Go back to the menu and **close Cemu**. One match per start:
   for another match, start both bats again.

## 7. The messages (top of the Cemu window, "Netplay: ...")

| message | what it means |
|---|---|
| `connected to ...` | the match started on both PCs |
| `ended ... with no desync` | it went fine |
| `refused: ... the game's exe differs` | not the same modpack exe on both PCs |
| `refused: ... the mod files differ ... the mod folders: ...` | the modpack's files differ; the folders named are the ones to compare |
| `refused: ... the controllers don't match` | section 4 isn't the same on both PCs |
| `refused: ... the players are in different slots` | section 5: host P1, guest P2, on both PCs |
| `refused: ... the matches differ` | the stage, rules, fighters or colours aren't the same |
| `no agreement with the other side in ... s` | nothing came from the other PC: Radmin, the address, the firewall |
| `the other side left` | the other PC stopped answering (closed, crashed or lost the connection) |
| `DESYNC at battle frame ...` | the two games went apart: the logs show where |
| `the GPU stopped` | the graphics froze; the build ended the match instead of hanging |

## 8. Sending the logs

When Cemu closes, the bat window zips the logs and opens the folder with the zip selected: **`F1H_logs.zip`** (host) or
**`F1J_logs.zip`** (guest), in `%APPDATA%\Cemu` (or the new folder's `portable` folder). Send that zip, even when it went well,
with a line on what happened (lag, stutters, a freeze, a move that came out wrong, and roughly when). If Cemu crashed, close
everything normally: the bat still zips what is there. A large `..._crash_....dmp` file is left out of the zip: keep it, we
may ask for it.
