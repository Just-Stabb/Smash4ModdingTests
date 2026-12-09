# Smash 4 netplay: the friend beta (F2)

A test build of Cemu that plays Super Smash Bros. for Wii U online with rollback, between two PCs over Radmin VPN. It is a
beta: a match may refuse to start, go out of sync or crash. The logs it writes tell us why, so please send them every time.

## 1. What you need

- A Windows PC with Cemu already running **your own** Smash 4 dump (update v288) **with the modpack** installed. Both players
  need the same modpack version, with the same exe file: the build checks it and says so if not.
- **Radmin VPN** (free, radmin-vpn.com). Install it, then both join the same network (Network > Join network, with the name and
  password the host made). Each PC gets an address that starts with `26.`.
- A controller for yourself, and your keyboard.
- Voice chat, to tell the host your fighter and to start together.

## 2. Install the build

1. Unzip the kit into a **new, empty folder** (for example `C:\Smash4Netplay`). Never over your normal Cemu.
2. Settings: if your normal Cemu has a `portable` folder next to its `Cemu.exe`, copy that `portable` folder into the new folder.
   (An old Cemu that keeps `settings.xml` next to `Cemu.exe`: copy `settings.xml`, `controllerProfiles` and `graphicPacks`.)
   Otherwise there is nothing to copy: the new Cemu uses the settings, games and mods your normal Cemu keeps in `%APPDATA%\Cemu`.
3. Open the new `Cemu.exe` once and check that Smash 4 is in the list and starts with the modpack. Close it.

## 3. Windows Firewall

The first time Smash 4 starts with the bat (F2 connects the two games from the start), Windows asks whether Cemu may use the network. Tick **both Private and Public** (Radmin's network
counts as Public) and click Allow. If you missed it: Windows Security > Firewall & network protection > Allow an app through
firewall > Change settings > tick Private and Public for this Cemu (or "Allow another app" and pick the new `Cemu.exe`).

## 4. Controllers (Cemu: Options > Input settings)

- **Controller 1**: emulated controller **Wii U Pro Controller**, your own controller. Map the buttons, save.
- **Controller 2**: emulated controller **Wii U Pro Controller**, the **keyboard**. It stands in for the other player (the host
  picks the guest's fighter with it; the guest only presses A on it once).
- Controllers 3 to 8: none (no Wii U GamePad).

Both PCs the same way. If they don't match, the match is refused and the message says which controller is wrong.

## 5. The guest's steps (the player who joins)

The host sets up the whole match. Your game copies it. You only do this:

1. Double-click **`F2_join.bat`** in the new folder.
2. Type the host's address (`26.x.x.x`, the host tells you) and press **Enter**.
3. In Cemu, start **Super Smash Bros. for Wii U**.
4. Choose **Smash**.
5. Press **A** on the **keyboard**.
6. Press **A** on **your controller**.
7. Pick **any** fighter for each (it doesn't matter which).
8. Press **Start** (or "Ready to fight").
9. Pick **any** stage.
10. Wait. The match that loads is the host's: you play **P2** with your controller.
11. After the match, on the results screen, press **A** once. Go back to the menu and **close Cemu**.
12. Send the file that opens (`F2J_logs.zip`) to the host.

If you see **"Netplay: waiting for the host's match"**, the host isn't ready yet: just wait (2 minutes at most).
Tell the host by voice which fighter and colour you want: the host picks it for you.

## 6. The host's steps (the player who hosts)

You set **everything**; the guest's game takes it from yours.

1. Double-click **`F2_host.bat`**. Its window shows your Radmin address (`26.x.x.x`): tell it to the guest.
2. In Cemu, start Smash 4, choose **Smash**.
3. Rules: **Time, 2 minutes**; **items off**; **custom fighters off**.
4. Press **A** on **your controller** first (P1) and pick **your** fighter and colour.
5. Press **A** on the **keyboard** (P2) and pick **the guest's** fighter and colour (ask them).
6. **No name tags** (default P1 / P2 names).
7. Start, then pick the stage (**not Random**). For the first matches: **Mario and Donkey Kong on Kongo Jungle 64**, fighters
   from the original game (not the modpack's new ones).
8. The picture stops on the first frame: it waits for the guest. A second or two after both are in, the match starts. Play.
9. On the results screen press A for **your own** player only. Go back to the menu and **close Cemu**. One match per start:
   for another match, both start the bats again.

The guest can confirm before or after you: his game waits for your match at his confirm, and for your stage at his stage step.

## 7. The messages (top of the Cemu window, "Netplay: ...")

| message | what it means |
|---|---|
| `connected to ...` | the match started on both PCs |
| `ended ... with no desync` | it went fine |
| `refused: ... the game's exe differs` | not the same modpack exe on both PCs |
| `refused: ... the mod files differ ... the mod folders: ...` | the modpack's files differ; the folders named are the ones to compare |
| `refused: ... the controllers don't match` | section 4 isn't the same on both PCs |
| `refused: ... the players are in different slots` | the guest's controllers: both pressed A in the character select (section 5) |
| `refused: ... the matches differ` | the host's match didn't reach the guest's game (see the waiting messages below) |
| `waiting for the host's match` | the guest: the host hasn't confirmed yet; it goes on by itself |
| `the host's match didn't come in 120 s` | the guest: nothing came from the host; check the address, Radmin and the firewall, start both again |
| `the match can't be copied: ...` | the two PCs don't run the same build or bats (use F2 on both) |
| `no agreement with the other side in ... s` | nothing came from the other PC: Radmin, the address, the firewall |
| `the other side left` | the other PC stopped answering (closed, crashed or lost the connection) |
| `DESYNC at battle frame ...` | the two games went apart: the logs show where |
| `the GPU stopped` | the graphics froze; the build ended the match instead of hanging |

## 8. Sending the logs

When Cemu closes, the bat window zips the logs and opens the folder with the zip selected: **`F2H_logs.zip`** (host) or
**`F2J_logs.zip`** (guest), in `%APPDATA%\Cemu` (or the new folder's `portable` folder). Send that zip, even when it went well,
with a line on what happened (lag, stutters, a freeze, a move that came out wrong, and roughly when). If Cemu crashed, close
everything normally: the bat still zips what is there. A large `..._crash_....dmp` file is left out of the zip: keep it, we
may ask for it.
