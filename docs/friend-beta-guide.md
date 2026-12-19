# Smash 4 netplay: the friend beta (F2, F3, F4)

A test build of Cemu that plays Super Smash Bros. for Wii U online with rollback, between two PCs over Radmin VPN (F2, F3) or
with an invite code and no VPN (F4, section 6c). It is a beta: a match may refuse to start, go out of sync or crash. The logs it writes tell us why, so please send them every time.

## 1. What you need

- A Windows PC with Cemu already running **your own** Smash 4 dump (update v288) **with the modpack** installed. Both players
  need the same modpack version, with the same exe file: the build checks it and says so if not.
- **An exact copy of the host's modpack graphic pack folder.** The modpack is a Cemu graphic pack (in Cemu's `graphicPacks` folder,
  shown as Super Smash Bros. for Wii U > Mods in Options > Graphic packs): Cemu lays its files over the game's update, and the build
  compares the game's files as Cemu loads them. A copy that is older, newer or has one file more or less is refused. So the guest
  **deletes his old modpack graphic pack folder first**, then copies the host's folder in its place (zip it on the host's PC and send
  it; don't merge it into an old one). Do it in the `graphicPacks` folder the new Cemu uses (section 2, step 2).
- **The same graphic packs on both PCs**, with the modpack's **Extended Memory** pack **on** (Cemu: Options > Graphic packs, Super
  Smash Bros. for Wii U). The modpack needs it (it gives the game more memory, so its heaps sit higher), and the two games must run
  with the same memory and code: the build compares the packs that change the game's memory or code and refuses the match if they
  differ ("the Extended Memory pack is on for the host's PC, off for the guest's PC"). Packs that only change the picture (resolution, filters) don't matter.
- **Radmin VPN** (free, radmin-vpn.com; not needed with the F4 bats, section 6c). Install it, then both join the same network (Network > Join network, with the name and
  password the host made). Each PC gets an address that starts with `26.`.
- **One controller** for yourself (the keyboard works too). Nothing for the other player: their moves come over the network.
- Voice chat, to start together.

## 2. Install the build

1. Unzip the kit into a **new, empty folder** (for example `C:\Smash4Netplay`). Never over your normal Cemu.
2. Settings: if your normal Cemu has a `portable` folder next to its `Cemu.exe`, copy that `portable` folder into the new folder.
   (An old Cemu that keeps `settings.xml` next to `Cemu.exe`: copy `settings.xml`, `controllerProfiles` and `graphicPacks`.)
   Otherwise there is nothing to copy: the new Cemu uses the settings, games and mods your normal Cemu keeps in `%APPDATA%\Cemu`.
3. Open the new `Cemu.exe` once and check that Smash 4 is in the list and starts with the modpack. In Options > Graphic packs, check
   that the **Extended Memory** pack and the modpack's pack are ticked, and tick **the same graphic packs, with the same presets, as the
   other player** (compare the two lists side by side). Close it. If your new Cemu has its own `portable` folder (step 2), its
   `portable\graphicPacks` is the one it uses: the modpack's folder there must be the host's exact copy too.

## 3. Windows Firewall

The first time Smash 4 starts with the bat (F2 connects the two games from the start), Windows asks whether Cemu may use the network. Tick **both Private and Public** (Radmin's network
counts as Public) and click Allow. If you missed it: Windows Security > Firewall & network protection > Allow an app through
firewall > Change settings > tick Private and Public for this Cemu (or "Allow another app" and pick the new `Cemu.exe`).

## 4. Controllers (Cemu: Options > Input settings)

- **Controller 1**: emulated controller **Wii U Pro Controller**, your own controller (a pad, or the keyboard). Map the buttons, save.
- **Controller 2 is no longer needed**: leave it (and Controllers 3 to 8) **Disabled**, no Wii U GamePad. The build makes the other
  player's controller itself (nobody plays it on your PC: their moves come over the network).
- Still have the keyboard as Controller 2 from an earlier test? **Turn it off**: while it is set, the one-controller way is off (it
  stands in for the other player, as before, and the bat warns about it). With the bat's window and Cemu closed, start Cemu.exe on
  its own: Options > Input settings, the **Controller 2** tab, **Emulated controller: Disabled**, close the window. (Or, with Cemu
  closed, rename `controllerProfiles\controller1.xml` in Cemu's folder to `controller1.xml.off`.) Then start the bat again: no
  warning means Controller 2 is off.

Both PCs the same way: Controller 1 a Wii U Pro Controller. If they don't match, the match is refused and the message says which
controller is wrong.

## 5. The guest's steps (the player who joins)

You pick only **your own** fighter and **your own stage**, with your one controller. The rules are the host's. The stage played is
drawn from your pick and the host's (either one, the same on both PCs).

In the character select, **P2 is the other player's place**: a **CPU** panel showing their last pick (Mario until anything has come
from them). Leave it alone: the game needs it to start, and the match puts the other player there. The top of the window tells you
what the other player is doing ("Netplay: the other player is choosing: ...", "... is ready").

1. Double-click **`F2_join.bat`** in the new folder.
2. Type the host's address (`26.x.x.x`, the host tells you) and press **Enter**.
3. In Cemu, start **Super Smash Bros. for Wii U**.
4. Choose **Smash**.
5. Press **A** on **your controller**. P2 is already there as a CPU (the host's place): don't change it.
6. Pick **your** fighter and colour.
7. Press **Start** (or "Ready to fight").
8. Pick **your** stage (**not Random**). You don't wait before it: each of you is on his own stage select.
9. Wait: if the host hasn't picked his stage yet, "Netplay: waiting for the host's match". The match loads on the stage drawn from
   the two picks: the host is **P1**, you are **P2**, on your controller.
10. After the match, on the results screen, press **A** once. Go back to the menu and **close Cemu**.
11. Send the file that opens (`F2J_logs.zip`) to the host.

If you see **"Netplay: waiting for the host's match"**, the host hasn't picked his stage yet: just wait (2 minutes at most).

After the match, back at the character select, you find your own fighter, name tag and rules as you left them, and the CPU in P2
now shows the other player's fighter.

**Name tags:** you may use **your own name tag**: pick it on your panel at step 6. Both PCs then use **its controls** for you and
show its name over your fighter. Netplay matches are **not added** to the name tag's records (games played, fighter stats).

## 6. The host's steps (the player who hosts)

You pick **your own** fighter, the **rules** and **your own stage**. The guest picks his own fighter and stage on his PC; the stage
played is drawn from the two picks (either one, the same on both PCs).

1. Double-click **`F2_host.bat`**. Its window shows your Radmin address (`26.x.x.x`): tell it to the guest.
2. In Cemu, start Smash 4, choose **Smash**.
3. Rules: **Time, 2 minutes**; **items off**; **custom fighters off**.
4. Press **A** on **your controller** and pick **your** fighter and colour (and your own name tag if you like: as for the guest,
   its controls are used on both PCs, and netplay matches aren't added to its records). **P2 is the guest's place**, a CPU panel
   with the guest's last pick: leave it (the guest's fighter takes its place). Only you join: one controller is enough.
5. Start (no wait here), then pick **your** stage (**not Random**). For the first matches: **Kongo Jungle 64**, fighters from the
   original game (not the modpack's new ones).
6. If the guest hasn't picked his stage yet: **"Netplay: waiting for the other player's pick"** (2 minutes at most).
7. The picture stops on the battle's first frame: it waits for the guest. A second or two after both are in, the match starts.
   You are **P1**, the guest **P2**, on both PCs. Play.
8. On the results screen press A for **your own** player only. Go back to the menu and **close Cemu**. One match per start:
   for another match, both start the bats again.

Either of you can be first: nobody waits at the character select; after both stage selects, the one who finished first waits for the
other, then both games load the same match (your rules, both fighters, the drawn stage). Back at the character select after a match,
each PC shows its own picks again.

With the F2 bats only **Smash** matches are played online (with the F3 bats only **Online** ones, section 6b): the Controls test (Options > Controls), Training and the other modes (Classic, All-Star,
Home-Run Contest, Multi-Man, ...) are played on your PC alone, with no waiting for the other player.

## 6b. The F3 bats: the Online button (the Smash button stays yours)

The kit also has **`F3_host.bat`** and **`F3_join.bat`**. They are the F2 bats with one difference in where netplay starts:

- **Netplay matches start from the main menu's Online button.** Press **Online**: no "Connect to Nintendo Network?" message, no login,
  no online menu. It goes straight to a **1on1 character select** (two places: yours, and P2 the other player's CPU panel as in F2),
  then your stage select and the match, exactly as in sections 5 and 6 (the host's rules, each player's own fighter and stage, the
  stage drawn from the two picks). Back (B) out of that select returns to the **main menu**.
- **The Smash button stays your own local game**: CPUs, friends on the same PC, any rules, with nothing sent to the other PC. Only
  matches started from Online are netplay matches.
- **Sudden Death works over netplay**: a tie (Time, or Stock with a time limit) goes to Sudden Death, played on both PCs together (it
  used to stop at the timer, with nobody able to move). Its first second plays a little stiffer (no rollback yet), then as in the match.

Both players use the **same** bats: F3 on one side and F2 on the other is refused (`CEMU_SMASH4_NET_ENTRY: here online, there smash`).
The steps are those of sections 5 and 6 with **`F3_join.bat`** / **`F3_host.bat`**, and **Online** in place of Smash. **The host sets the
rules in the Online select** (0163): its select has a **Rules button** in the top bar, as the Smash select has; press it, set the rules
(Time or Stock, the stocks or the time, items and their frequency, handicap, damage ratio, stage choice ...) and go back (B): your pick
is kept. The guest's select has no Rules button (its bar only shows the rules): the guest's screen shows "the host's rules for the
match: ..." whenever the host changes them, and "the other player is setting the match's rules" while the host is in that screen (the
guest's wait for the host's match doesn't run out meanwhile). Both PCs show "this match's rules ..." when the match is set up. The
match always uses the host's rules. The logs zip is **`F3H_logs.zip`** /
**`F3J_logs.zip`**.

**Rules and items (0159, 0163).** The match always plays the **host's** rules on both PCs, byte for byte (the guest's own Smash rules
don't matter), items included: the item setting in the host's Rules screen (or its Smash rules) is the match's. To force no items
whatever the host's rules say, both bats get `set CEMU_SMASH4_NET_ITEMS=off`. (Run 98's desyncs were each PC using its own item
setting; the guest now always takes the host's.) If the host's select has no Rules button (`set CEMU_SMASH4_NET_RULES=off` in the
host's bat, or a game this build doesn't know: it says so on screen), the host sets the rules in Smash -> Rules first, backs out to the
main menu and presses Online. `set CEMU_SMASH4_NET_RULES=first` in the host's bat opens the rules screen by itself at the first select
after each Online press. The 1on1 select has **no countdown** any more ("Left: N" ran out and picked for you): take your
time (`CEMU_SMASH4_NET_CSS_COUNTDOWN=on` brings it back).

**Smashville's clock (0161).** Smashville shows the time of day of the console's clock (morning, day, evening, night; K.K. Slider on
Saturday evenings). In a netplay match both PCs use **the host's** local time, so friends in other time zones see the same Smashville
(run 99's Smashville match was refused at its first frame because the two clocks were an hour apart). The host's bat can set
`CEMU_SMASH4_NET_CALENDAR=fixed` instead (always just after midnight on a Thursday, on both PCs).

## 6c. The F4 bats: an invite code instead of Radmin VPN

The kit also has **`F4.bat`** (and `F4_host.bat` / `F4_join.bat`): the F3 bats (Online, section 6b) **without Radmin VPN and
without typing an address**. The two Cemus connect with an **invite code** (through iroh: straight between the two PCs when the
routers allow it, else through a relay server on the internet). Nobody opens a port, nobody sees the other's IP address in the bats
or in Cemu.

**Both players start the same file, `F4.bat`**, and start Smash 4 in the Cemu window that opens. Nothing pops up at the game's start.
Who hosts is picked in the game, at the Online button:

1. On the game's main menu, press **Online**. Cemu's **"Netplay room"** window opens and the game waits there. One player picks
   **Host a room**, the other **Join a room**.
2. **The host:** the window ("Netplay room (host)") shows a long code of letters and numbers; it is **already copied**: paste it to
   the other player (Discord, a message: Ctrl+V). **Copy** copies it again. The window says "waiting for the other player".
3. **The guest:** in "Netplay room (join)", paste the code into the box (Ctrl+V, or **Paste**): it says "The code looks right" once
   the whole code is there; press **Connect**.
4. Both windows say **"Connected (direct), N ms"** or **"Connected (relay), N ms"** (the round trip); the game goes on to the 1on1
   character select by itself and the window hides. Direct is better; relay works too, with more delay. Then picks and the match as
   in section 6b (the host sets the rules with the **Rules** button at the top of its select).
5. Windows may ask whether Cemu may use the network: allow it (section 3).

**Cancel** (or closing the window) closes the room and the game goes back to the main menu: press Online again to pick again. After
a match, backing out to the main menu and pressing **Online** again goes **straight to the select** while the connection is up: no
new code between matches. **Leave the room** (the window's Cancel button once connected, for the few seconds before the window hides) ends the connection; the next Online press asks again.
If the connection drops, the window comes back: the host presses **New room (new code)** and sends the new code, the guest pastes
it (or both Cancel, and Online again). The code only works while the host's Cemu runs. A code typed wrong is refused in the window
("Not a good code yet: ...").

**`F4_host.bat` / `F4_join.bat`** do the same with the role fixed by the bat: at the Online press the window opens straight on the
host's code / the guest's paste box (no Host / Join choice). Either works with `F4.bat` on the other PC.

Messages in this mode: `Netplay: Online: pick Host or Join in the netplay room window (the game waits here; Cancel goes back)`,
`the room is open: send the invite code to the other player`, `connecting to the host ...`, `connected to the other player
(direct|relay), N ms`, `Online cancelled: the netplay room is closed`, `the connection ended: ...` / `couldn't connect: ...` (the
reason). The logs zip is named by the role picked: **`F4H_logs.zip`** (hosted) / **`F4J_logs.zip`** (joined), `F4_logs.zip` if
nobody picked (F4_host.bat / F4_join.bat: always F4H / F4J). Both players use F4 bats (F4 on one side and F3 on the other never
connect). The invite code is never written to the logs.

## 6d. Your profile picture (instead of the Mii)

Cemu has no Miis, so the game shows a white square where your Mii would be. You can put a picture of your own there:

1. In the game: **Online > Internet Options > Profile**.
2. From your name (the purple oval) press **Left**: a red frame goes round the white box on the left. Press **A** (or tap / click
   the box).
3. A window asks: **Choose a picture...** (or, once you have one, **Remove the picture**). Pick any image (PNG, JPEG, BMP, GIF ...).
   The middle square of it is used, so a photo with your face in the middle works best. The box shows it at once.
4. That's it: in a With Friends room (the F6 bats) the other player sees your picture where your Mii would be, and you see theirs.
   It goes over by itself when you connect (never during a battle), and comes back by itself after either of you restarts Cemu.

The picture is kept as `smash4_profile_icon.png` in Cemu's settings folder (next to `settings.xml`); the other player's is kept there
too as `smash4_peer_icon_....png`. Only the picture is sent, never the file's name or where it was. A player with no picture gets
a plain placeholder picture instead of the white square (also the guest's "Create Room" box, the waiting stage's plates and the
results). If a white square still shows somewhere, the log says why, so send it. `CEMU_SMASH4_PROFILE_ICON=off` in the bat turns
the picture off.

## 6e. Who is P1 in a With Friends room (the F6 bats)

In a room the **host is P1 (red) and the guest P2 (blue) on both screens**, in the waiting stage's practice, in the battle and on the
results screen (the game on its own shows each player as P1 on their own screen; the two PCs must play the same battle, so both use
the host's way). Back in the room's character select each of you is the first player on your own screen again, as the game does it.
A name tag with its own controls works for both of you: each PC sends its player's controls to the other, so your layout is the
same on both screens. If the battle says "This match isn't synced", send both logs.

In the room's character select and on the waiting stage the game marks a friend's name plate with a heart; these builds leave it
off (on every plate; the waiting stage's since 0225), since every room player is your friend anyway.
`CEMU_SMASH4_ROOM_FRIEND_HEART=show` in the bat gives it back. Since 0225 the waiting stage's plates show both players' names and
pictures (`CEMU_SMASH4_ROOM_PLATES=game`: the game's own), and a friend's room on the With Friends list shows that friend's picture. The first battle of a
room has to start on both PCs: if the two games set up a player's battle record slightly differently, the builds now settle it right
at the battle's start (each log names the words it set). If they can't, the match is refused: within about 2 seconds both PCs show
the game's own communication error and leave the room (the message on top names the words that differ). Make the room again and
send both logs. `CEMU_SMASH4_ROOM_REFUSED=local` in the bat instead lets each PC play the refused battle on its own, as older builds
did.

A room battle now starts a little later than before (under a second) and at the same moment on both PCs: the
start no longer waits for the room's network message, which reached the two PCs a frame apart and put the two battles out of step.
The F6 bats now also zip the battle's checksum log, dumps and replay: send the whole zip.

After you confirm the match from the waiting stage, the battle no longer stands still for about 20 seconds, and it no longer
ends by itself soon after the fight starts: it starts about a second later, at the same moment on both PCs, and plays to its time or
stocks. If it still freezes at the start or ends early, send both zips. (`CEMU_SMASH4_ROOM_START_SYNC=game` in the bat brings the old
start back, for testing only.)

In the room battle both fighters now move: with the 0203 build the match ran but neither fighter took any input. If a fighter
still doesn't move, send both zips. (`CEMU_SMASH4_ROOM_START_INPUT=game` in the bat brings the frozen controls back, for testing only.)

After a room match, the room's host keeps the Rules (with the 0204 build the player who lost got them, as in the base game's With
Friends), and the guest's cursor on the character select moves with its own controller again. If either still happens, send both
zips. (`CEMU_SMASH4_ROOM_RULES_OWNER=game` in the bat gives the Rules to the loser, as the base game does; `CEMU_SMASH4_ROOM_PLACE_PADS=game`
brings the stuck cursor back, for testing only.)

Ending a room match from the pause menu ("End the battle?" / OK) now ends it for both players at the same moment, and both go back to
the character select together (with the 0205 build only the player who paused went back). If one player is still left in the match,
send both zips. (`CEMU_SMASH4_ROOM_END=game` in the bat brings the one-sided end back, for testing only.) If the rules look wrong when a
match starts, note what the character select's top bar showed on each PC and send both zips.

## 6f. Using Steam Input (a controller that only works through Steam): the F6 _steam bats

Steam Input only reaches a program that Steam starts itself. A bat added to Steam doesn't work: the bat starts Cemu through a
command window, and Steam doesn't pass the controller on to it. So for the With Friends room there are two more bats,
**F6_host_steam.bat** and **F6_join_steam.bat**: they do everything F6_host.bat / F6_join.bat do (your name, the room's settings,
the logs renamed and zipped at the end), but **you start Cemu from Steam** when the bat says so. The other player can use the
normal F6 bat or their own _steam bat: it is the same room.

Once:

1. In Steam: **Add a Game > Add a Non-Steam Game...** (bottom left of the Library; or the menu Games > Add a Non-Steam Game to My
   Library). Browse to the kit's folder and pick its **Cemu.exe** (the one next to the F6 bats, not your normal Cemu), then Add
   Selected Programs. Don't add the bat.
2. In the Library, right-click Cemu > **Properties > Controller**: set the override to **Enable Steam Input**.
3. Start Cemu from Steam (without a bat), Options > Input settings, **Controller 1**: emulated controller **Wii U Pro Controller**,
   API **XInput**, and pick the controller Steam makes (it shows as an Xbox controller). Map the buttons, save, close Cemu.

Each time:

1. Double-click **F6_host_steam.bat** (the host) or **F6_join_steam.bat** (the guest) in the kit's folder, as usual (not from Steam).
   Type your name or press Enter, as with the F6 bats.
2. When the window says **NOW START CEMU FROM STEAM**, start Cemu from your Steam Library. The window sees it start (and checks it is
   the kit's Cemu.exe). Then play as with the F6 bats: the steps the window showed above.
3. **Leave the bat's window open.** When you close Cemu it removes the settings file and zips the logs (F6H_logs.zip or
   F6J_logs.zip), as the F6 bats do. Send that zip.

If the window says **Cemu is running already**, close Cemu and press R. To give up while it waits, press **Q**. If it says **the Cemu
that started is NOT the one next to this window**, your Steam shortcut points at another Cemu: in Steam, Properties, set Target to
the Cemu.exe the window names (and Start In to its folder). The bat writes the room's settings to `smash4_rollback.ini` next to
Cemu.exe while it runs (a Cemu started by Steam gets nothing else from the bat). If you closed the bat's window before Cemu, that file
stays and a Cemu started on its own would open in the room mode, offline: run any F6 bat once (it removes it) or delete the file. If
you keep your own `smash4_rollback.ini` there, the bat sets it aside as `smash4_rollback.ini.before_steam` and puts it back.

## 6g. Friend Codes: Cemu's Friends window (patch 0213, stage 1)

This is the Friend system that replaces the bats for normal play: you and your friends add each other once here, then play from the
game's With Friends list (section 6h, patch 0216).

1. Start Cemu (no bat needed) and open **Tools > Smash 4 friends (Friend Codes)**.
2. **Your Friend Code** is at the top: press **Copy** and send it to your friend (Discord, a message). It never changes, so you only
   do this once per friend. It is kept in `smash4_friend_key.bin` in Cemu's folder (`%APPDATA%\Cemu`, or `portable`): don't delete it
   (you would get a new code) and don't send that file to anyone.
3. Your friend sends you theirs: press **Paste**, then **Add Friend**. The window checks the code as you type (a wrong letter, your own
   code, or a room invite code from the F4 / F6 window are refused).
4. In the list your friend shows **Waiting for them to add your code** until they add yours too; then **Online** (in Cemu, playing
   Smash 4, or in a room), with their name and greeting. You see each other only once **both** of you added the other.
5. **Remove** takes a friend off your list (they see "waiting" again).

What a friend sees of you: your netplay name, your greeting and your Mii (with your name on it), and whether you're in Cemu, in
Smash 4 or in a room. Never your address: the friends connection always goes through the relay.

**Save logs** (in the same window): when something went wrong, press it. It zips the logs of this session and of the one before into
`smash4_logs` in Cemu's folder (your Windows user name and home folder are taken out) and opens the folder: send that zip. Cemu keeps
the logs of your last 5 game starts there by itself, so this works without a bat; the bats still zip their own as in section 8.

## 6h. Playing without a bat (patches 0215 - 0216)

With this build you don't need any bat for normal play: start `Cemu.exe` (or start it from Steam, for Steam Input) and play from the
game's own With Friends.

1. **Once per friend**: add each other's Friend Code (section 6g). The game's Online menu has an **Add Friend** button (the "+") that
   opens the same window. Cemu adds that button by itself (patch 0221), with your mods or without any: there is nothing to install. If
   you installed the earlier Add Friend package, keep it or remove it, either works. The button's text is in English in every
   language for now. A player who added your code but whom you haven't added yet shows only as a count ("1 player added your
   Friend Code: add theirs to see each other"): ask them for their code.
2. **To host**: Online > With Friends > **Create Room**. You are the host: you choose the rules, and your guests play by them every
   match. Your friends' game shows you "in a room" in their With Friends list. **Up to 4 players** (patch 0237): you and three
   friends; each of them has to be your friend (they don't need to be each other's). The room shows as full in your friends' lists
   at 4.
3. **To join**: Online > With Friends, pick the friend who is in a room, **Join**. Nothing to type: the room's code comes with your
   friend's status (only friends who added each other get it). If the game says it couldn't join, your friend's room is full, or it
   didn't answer in 30 seconds: try again, or ask them to make a new room. If the room is in a match when you join, you wait in the
   room ("the room's match is under way: you join when it ends") and join when it ends. Two friends can join at the same moment: both
   get in while the room has space. Everyone in a room of 3 - 4 needs this build
   (0237 or later): a friend with an older build can only join a room where they are the only guest (otherwise their game can't join, and the
   host's screen says why).
4. Your friends in the list have their own names, Miis and greetings (the greeting from their save's profile). Only friends who are
   online show there.
5. **A room of 3 - 4 players** (patch 0237) is a free-for-all: each player picks their own fighter, the host's rules for everyone.
   Every player's profile picture is on their plate, every Mii Fighter is the one its player made, and the "Before you play" setup
   check names the player whose setup differs from yours.
   Each PC has its own input delay (the lowest its connections allow; your lobby setting still works for your PC). A player who leaves
   during a match stands still until it ends; when the host leaves, the room closes. `CEMU_SMASH4_ROOM_SIZE=2` in
   `smash4_rollback.ini` makes your rooms take one guest, as before 0237 (3 or 4: up to 3 or 4 players).

The settings the F6 bats used to set (the rollback netplay, the checksums, the controllers, the guards) are now Cemu's defaults
(the "preset"). To change one, put it in `smash4_rollback.ini` next to `Cemu.exe` as before; `NAME=` with nothing after it switches
that one off. `CEMU_SMASH4_FRIENDS=off` (in that file) turns Friend Codes and the whole preset off; `CEMU_SMASH4_PRESET=off` keeps
Friends but not the preset. While the preset is on, this Cemu never goes online to Nintendo (or Pretendo) for any game.

**Logs without a bat**: Cemu keeps every session's logs by itself (`smash4_logs\sessions` in Cemu's folder). After a problem, open
Tools > Smash 4 friends and press **Save logs**: send the zip it makes (section 6g). The bats still work exactly as before (they keep
their own settings and their own zips) and stay as test tools.

**The debug text at the top left (patch 0226)**: the test bats show the probes' debug lines in the top-left corner (`Friends probe:
...`, `Netplay: connected to ...`, the rules, the scenes); normal play (Cemu.exe started on its own, or from Steam without a bat)
doesn't. The logs are written the same either way (each hidden line is in `smash4_probe.log` as `[osd] 0226: not drawn ...`), so
Save logs has everything. The messages you need still show in normal play: a match refused and why, a desync, the connection lost,
a join that failed, who is choosing the stage, a Quit that kept the room, a name not saved. To see the debug text for a bug report,
put the line `CEMU_SMASH4_OVERLAY=on` in `smash4_rollback.ini` next to `Cemu.exe` (make the file if it isn't there) and restart
Cemu; delete the line (or write `CEMU_SMASH4_OVERLAY=off`) to hide it again. It changes only what is drawn, nothing in the game.

### Your input delay (patch 0227)

On the With Friends room's character select (after Create Room or Join), a small grey box sits between the back arrow and the rules
bar: **Delay** and its value, with **ZL ZR** next to it.

- **ZR**: one step up: Auto, 1, 2, ... 8, then back to Auto. **ZL**: one step down. On the GamePad or a Pro Controller (a Classic
  Controller too); the buttons do nothing else on that screen. Holding a button changes it only once.
- **Auto** (the default) is what every match used before: Cemu picks the delay from the connection with your friend, the least that
  keeps the game smooth. A **number** is a fixed delay in frames, whatever the connection: 1 is the least (a press is used the
  frame after); a higher number means fewer corrections (smoother on a far connection), but your presses come later.
- It is **yours alone**: your friend sets theirs on their own PC; your number doesn't change their delay.
- It is **saved** (in `smash4_net_delay.txt` in Cemu's settings folder) and kept the next time you start Cemu.
- It counts **from the next match**: a change never applies inside a match. The log says the delay each match was played with
  (`[ds] 0227: this match's input delay on this PC: ...`).
- If you set `CEMU_SMASH4_NET_DELAY` in a bat or in `smash4_rollback.ini`, that setting wins: the box shows it and the buttons only
  say where it is set. Remove it there to choose in the lobby. `CEMU_SMASH4_LOBBY_DELAY=off` (in `smash4_rollback.ini`) hides the box.
- The "Buffer" badge some modpacks show on the character select is not this: it is the handicap badge (a 4xM leftover that only sets
  handicap damage). It adds no input delay, and 0227 leaves it as it is.

## 6i. Test bat: F7, 3 - 4 players (patch 0220)

A test of matches with **3 or 4 players**, each on their own PC (a free-for-all: every player for themselves). It works like the F4
bats (section 6c: an invite code, no VPN, one controller per PC), with every PC connected to every other one. It is a test: one
player, the host, sets the whole match up. (Since patch 0237 the With Friends room itself takes 3 - 4 players without a bat:
section 6h; F7 stays a test.)

**What you need:** the build with patch 0220 on every PC; Controller 1 a "Wii U Pro Controller" on your own controller; **Controllers
2 - 4 not set** in Cemu's input settings (Cemu makes them itself for the other players; nobody plays them). Every player uses an F7
bat: one **`F7_host.bat`**, the others **`F7_join.bat`**. Each bat first asks **how many players** (3 or 4): press the same number on
every PC. A start without a bat (section 6h) plays the With Friends room instead (up to 4 players since 0237).

1. **The host** starts `F7_host.bat`, starts Smash 4 and presses **Online** on the main menu. The "Netplay room (host)" window shows the
   invite code, already copied: send it to **every** other player.
2. **Each guest** starts `F7_join.bat`, starts Smash 4, presses **Online**, pastes the code into the "Netplay room (join)" window and
   presses **Connect**.
3. The game waits at the Online button until **all** the players are in and every PC is connected to every other one; then every PC
   goes to the character select (the Smash one, with 4 places). The bottom of the Cemu window says which player you are: the host is
   player 1, the guests players 2, 3 and 4 in the order they joined. You are **P1 / P2 / P3 / P4** in the match by that number.
4. **The host** presses A on their controller and picks their own fighter in **P1**. P2 is a CPU panel already; the host turns P3 (and
   P4 for 4 players) into CPU panels too and **picks every other player's fighter and colour** there (P2 = player 2, and so on; ask
   them what they want). The rules are the host's. Start, pick the stage (not Random).
5. **Each guest** presses A on their own controller, picks any fighter (the host's pick replaces it), starts and picks any stage. The
   picture stops at "Netplay: waiting for the host's match" until the host is done (2 minutes at most).
6. Play. Each of you moves your own player (your number) with your own controller. After the results (press A for your own player
   only) go back to the character select for another match.

What happens when:
- **A player leaves mid-match** (closes Cemu, loses the connection): their fighter **stands still** to the end of the match on every
  PC; the others play on. A note at the top says "player N left: their fighter stands still for the rest of the match".
- **A desync** (the PCs' games differ): the match **ends for everybody**, and the message names the two players whose games differed.
- **The host leaves**: the room closes for everybody (start again with a new code).

**Logs**: when Cemu closes, the bat zips them: **`F7H_logs.zip`** (the host) / **`F7J_logs.zip`** (a guest). Every guest's zip has the
same name: before sending, rename yours with your player number (e.g. `F7J_logs_player3.zip`). Write down your player number, what
you saw and when (the match timer).

**On one PC** (a test of the room's flow, not of its speed): put Cemu in 3 or 4 folders, each with a `portable` folder next to its
Cemu.exe (section 2); `F7_host.bat` in one, `F7_join.bat` in the others; paste the host's code into each guest's window. Each Cemu
needs a few GB of memory.

**Stage 0's measuring run, `M4_cost.bat`** (one PC, no network, no other player): it plays a battle of CPUs twice under Cemu's own
rollback test, so we can see what 4 fighters cost against 2. Run it twice on the same PC with nothing else running: press **2** the
first time (Smash, Time 2 minutes, items off, Battlefield, a level 9 CPU Donkey Kong vs a level 9 CPU Mario, no human player), **4**
the second time (level 9 CPUs Donkey Kong, Mario, Link and Pikachu). Don't touch the controller while it plays; after the results
close Cemu. Send both zips (`M4_2F_logs.zip`, `M4_4F_logs.zip`).

## 7. The messages (top of the Cemu window, "Netplay: ...")

Rows marked *(debug)* are status lines: since patch 0226 they show only on a test bat's run or with `CEMU_SMASH4_OVERLAY=on`
(section 6h); every other message shows always. A room's own messages start with `Room:` (they started with `Friends probe:`
before 0226: `Room: couldn't join ...`, `Room: the connection to the other player dropped`, `Room: Stage choice: ...`,
`Room: Quit: ...`); every `Friends probe: ...` line is debug text.

| message | what it means |
|---|---|
| `connected to ...` *(debug)* | the match started on both PCs |
| `ended ... with no desync` *(debug)* | it went fine |
| `refused: ... the game's exe differs` | not the same modpack exe on both PCs |
| `refused: ... the Extended Memory pack is on for the host's PC, off for the guest's PC` (or the other way round) | tick the Extended Memory graphic pack on the PC named "off" (section 1), restart Cemu |
| `refused: ... the graphic packs that change the game's memory or code differ (only on the host's PC: ...; only on the guest's PC: ...)` | the packs named are on one PC only: the same packs on both |
| `refused: ... the game's files as Cemu loads them differ (... the graphic packs active on the host's PC: ...; on the guest's PC: ...) ... the folders that differ: ...` | the modpack's graphic pack folders aren't the same copy (or the update's files differ). The message lists each PC's file count and active graphic packs, and each differing folder's source (`[graphic pack]`: a graphic pack's files, `[update]`: the game's update). The guest deletes his modpack graphic pack folder and copies the host's in its place (section 1), both tick the same packs, restart Cemu |
| `refused: ... the controllers don't match` | section 4 isn't the same on both PCs |
| `refused: ... the players are in different slots` | the picks didn't reach the other PC in time (see the waiting messages below) |
| `refused: ... the matches differ` | the same: the other PC's pick or the host's match didn't arrive in time |
| `refused: ... the controls differ for P1 / P2` | a name tag's controls didn't reach the other PC (its pick came too late, or a bat without F2): start both again |
| `This match isn't synced: ... Leave the match (pause, then press L + R + A + Start together) and start again from the character select.` | the match was refused at its start (the reason in the message and the `refused: ...` line): each PC is playing on alone. Leave it as it says (the results then go on without waiting for the other player) and pick again; send the logs if it happens twice |
| `This match isn't synced: ... The room closes (the game's communication error): make the room again.` | a room battle (F6 bats) was refused at its start: the game shows its communication error and both PCs leave the room. Make the room again; send both logs (the message names what differed) |
| `refused: ... the match's rules differ ... (SETTINGS +0x.. here .., there ..)` | the two games built different rules even after the guest took the host's (0177): start again from the character select, send both PCs' logs (the bytes named are what to look at) |
| `the other player's build: ...; different from this one ..., the protocol the same, so you can play` *(debug)* | the two PCs run different kits that still play together; the same kit on both is best |
| `refused: ... two players have the same player number` | the match set-up is broken (an old or mixed copy): back to the character select, start again; send the logs |
| `refused: ... the players' numbers / colours differ` | the two PCs built the players differently: start both again; send the logs |
| `the match can't be copied: ... CEMU_SMASH4_NET_STAGE: here each, there host` | one PC runs an older F2 bat: use the same F2 bats on both |
| `waiting for the host's match` | the guest: the host hasn't picked his stage yet; it goes on by itself |
| `waiting for the other player's pick` | the host: the guest hasn't picked his fighter and stage yet; it goes on by itself |
| `the host's match didn't come in 120 s` / `the other player's pick didn't come in 120 s` | nothing came from the other PC; check the address, Radmin and the firewall, start both again |
| `P2 is the other player's place (a CPU panel until the match starts) ...` | the CPU in P2 stands for the other player: leave it, join with your own controller |
| `the other player hasn't joined the character select` / `... is choosing: P1 fighter 4 costume 1, "NAME"` / `... is ready` *(debug)* | what the other player is doing on their PC (the fighter as the game's number) |
| `your own controller (Controller 1) didn't join` | press A on your own controller (Controller 1) in the character select |
| `Cemu couldn't make the other player's controller ...` | set Controller 2 in Cemu's input settings (a Wii U Pro Controller on the keyboard), restart the bat |
| `the match can't be copied: ...` | the two PCs don't run the same build or bats (use F2 on both) |
| `no agreement with the other side in ... s` | nothing came from the other PC: Radmin, the address, the firewall |
| `the other side left` | the other PC stopped answering (closed, crashed or lost the connection) |
| `Online: the netplay match's select (back out of it to return to the main menu)` *(debug)* | F3: you pressed Online; this select is the netplay one |
| `A Smash-mode battle is played locally (netplay matches start from the Online button)` | F3: a match started from the Smash button: your own, local |
| `the Online button can't be used for netplay with this game (see the log): use the Smash button` | F3: this game's exe isn't the one the build knows; Smash is the netplay one, as with F2 |
| `refused: ... CEMU_SMASH4_NET_ENTRY: here online, there smash` (or the other way round) | one PC runs the F3 bats, the other the F2 bats: the same bats on both |
| `Online: pick Host or Join in the netplay room window (the game waits here; Cancel goes back)` | F4.bat: you pressed Online; the room window is open (it may be behind the game window: Alt+Tab) |
| `Online: send the invite code ...` / `Online: paste the host's invite code ...` | F4: the game waits at the Online button until the other player is connected |
| `connected to the other player (direct, 45 ms): on to the select` *(debug)* | F4: Online pressed again with the connection still up: no new code |
| `Online cancelled: the netplay room is closed` | F4: Cancel (or the window closed): back on the main menu; Online opens a new room |
| (the window keeps saying `waiting for the other player`) | F4: the other player hasn't joined with your code; if both of you picked Host, one Cancels, presses Online again and picks Join |
| `the host's rules for the match: Stock: 3 stocks, no time limit; items on (frequency 2)` *(debug)* | the guest: the rules the host set (Rules button in its select); the match uses them |
| `the other player is setting the match's rules` / `waiting for the host: it is setting the match's rules` | the host is in its Rules screen: wait for it to come back to the select |
| `this match's rules (yours, the host's): ...` / `this match's rules (the host's): ...` *(debug)* | the match is set up with the host's rules, on both PCs |
| `the host sets the match's rules (this PC plays them)` | the guest pressed Rules: only the host sets them |
| `the Online select has no Rules button with this game (see the log): ...` | set the rules in Smash -> Rules before pressing Online (send the logs) |
| `refused: ... the match's rules differ between the two games (...)` | the two PCs built different rules (an older build on one side?): the same kit on both, start again; send the logs |
| `DESYNC at battle frame ...` | the two games went apart: the logs show where |
| `the GPU stopped` | the graphics froze; the build ended the match instead of hanging |

## 8. Sending the logs

When Cemu closes, the bat window zips the logs and opens the folder with the zip selected: **`F2H_logs.zip`** (host) or
**`F2J_logs.zip`** (guest; with the F3 bats `F3H_logs.zip` / `F3J_logs.zip`, with F4 `F4H_logs.zip` / `F4J_logs.zip`, named by the role you picked), in `%APPDATA%\Cemu` (or the new folder's `portable` folder). Send that zip, even when it went well,
with a line on what happened (lag, stutters, a freeze, a move that came out wrong, and roughly when). If Cemu crashed, close
everything normally: the bat still zips what is there. A large `..._crash_....dmp` file is left out of the zip: keep it, we
may ask for it.

Wait for the bat window to finish before closing it. While it zips, the zip is named `..._logs.partial.zip`; it gets its real
name (`F2H_logs.zip` etc.) only when the zip is complete. A `..._logs.partial.zip` left behind (the window closed too soon) is
unfinished: don't send it; send the log files next to it instead (the ones named `F2H_...`, `F2J_...` etc., not the `.dmp`).
