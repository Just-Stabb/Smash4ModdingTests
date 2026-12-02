"""Sm4shCloneTool: clone Smash 4 (Wii U) fighters and stages into new slots; import animations, effects, sounds and
articles into a fighter (2.0), animations from FBX and COLLADA files too (2.1); a build that fails leaves the package as
it was (1.5.1); an Aroma plugin built for Aroma's plugin loader (2.1.1); a master scan of any executable, patch packs and their merge
into a project (2.2); the plugin patches any update number whose code is v288's (2.2.1); the plugin's hooks go through
Aroma's FunctionPatcher, so the cave works in the plugin's memory at 0x80000000 and up (2.3); notifications that stay up long enough to read and a clear message when a modified
cross_f.rpx is in use (2.3.1); it recognises its own patched cross_f.rpx in use (2.3.2); a restart of the game with its code still loaded is patched again, and the game's words
are put back at its end (2.3.3); a report of every start on the SD card (2.3.4); it waits for the game's code when it isn't mapped yet at the start (2.3.5); it looks for the game's code in the console's code area and reports where it is (2.3.6); the patch moves with the
game's code and data to where a console's loader puts them, and the patched cross_f.rpx carries relocations for its own
words (2.4); on its stage clones, collision bound to a part follows the part's animated bone in game, carrying who
stands on it (2.5); on its stage clones, the stage file's ladders, springs and water are made in game with the game's own
gimmick objects, and spikes / lava / frostbite floors hurt with the attack the file sets (2.6); its conveyors, wind,
barrel cannons, damage shapes and breaking / falling platforms work in game (2.7); its parts' animations play once or start on an
event (a time, a fighter touching an area or landing on a platform, a hazard, another animation's end), and its falling
platforms fall as Mario Maker's donut blocks do (2.8); Hyrule Castle 64's tornado works on its stage clones (its own classes),
and its parts' animations restart on their event or wait for an item (2.9); its stage clones run their stage's own rules (the
stage logic interpreter: conditions, actions, variables and timers written as data in the stage file, validated at the
setup, run each frame with the battle's random numbers) (2.10); its stage clones' enemy spawns (the stage file's enemy
points) are made in game by the game's own enemy manager: the Master Fortress minions or a stage boss (2.11); a stage
clone's form schedule (its stage file's `_tag_FRS` points, Sm4shEasyStageEditor 1.16's bake) switches its lvd record
(camera range, blast zone, collisions) with the game's own calls (2.12)."""
VERSION = "2.12.0"
