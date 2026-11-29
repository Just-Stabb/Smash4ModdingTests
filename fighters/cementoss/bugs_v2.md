# Cementoss v2 / v2.1: the user's bug report (Cemu, 2026-11-29)

Videos: the user's five Cemu clips (not committed). Each line is the user's report; "Wanted" is the behaviour asked for.

1. Walk / dash / run don't move him.
2. Air tech doesn't clamp his speed when it starts, and doesn't add enough speed to move him anywhere.
3. Forward air only moves him downwards and doesn't track even slightly above or below him.
4. Alpha and gamma have no hitbox while the projectile travels. Wanted: alpha's projectile does NOT flinch and does
   low damage; gamma's projectile flinches and does more damage than alpha's.
5. Alpha's pillar, beta's wall and gamma's floor have no hitboxes at all.
6. The holding animations look choppy when following the aim in 15-degree steps.
7. Every looping animation loops the whole animation from its loop point instead of its looping segment (e.g. idle,
   all holdable animations).
8. Pillars' growth is blocked by fighters, Cementoss included.
9. The pillars, walls and floors face the wrong direction (as Cementoss did before the facing fix).
10. Holding forward during beta doesn't move the wall forward unless it's first moved into the Z axis away from him.
11. Walls shot into each other, or moved backwards, jut backwards at once, their collision not matching the model,
    seemingly bouncing away rather than attaching.
12. All the blocks are unbreakable. Wanted: breakable.
13. Side special grows the wall in a direction while held, instead of creating new wall segments.
14. The aimable specials can be aimed behind him. Wanted: never behind him.
15. All the cement blocks are too small. Wanted: even the smallest pillar is taller than Cementoss.
16. Wanted: MHUR's cancel windows where possible. Now only jab 1 can be used: it can't cancel into jab 2 / 3.
17. The UI is too small and too high up. Wanted: the skill UI at least 2.5x its size, still around its current area
    but closer to the fighter icon.

## Round 2: the user's v2.2 test (Cemu)

18. Using a taunt freezes the game.
19. Cementoss can't damage his own cement. Wanted: he can (his jab does extra damage to it); cement attacks (balls,
    growing blocks) never damage other cement.
20. Neutral / down special aimed below him: he should ride the pillar / floor up as it grows under him, not be
    teleported away.
21. Side special now spawns several neutral-special pillars instead of its own segmented wall.
22. The pillars are too big for Smash's scale: about half the size. (The user's correction: halve the pillars (alpha)
    and the side special's wall sections (beta); keep gamma's floor / slab at its v2.2 size.) On hold (the user): v2.3
    shows MHUR's real sizes (its Projectile blueprints) first; the halving waits for the user's look at them. The user: halve the pillars (alpha) and the side
    special's wall sections (beta) only; the floors / slabs (gamma) keep their size.

## Round 3: the user's v2.3 test (Cemu; clip v6)

23. The blocks still don't take damage and don't take hits.
24. Any block move used on the ground under Cementoss (or under an invincible grounded opponent): they don't ride the
    pillar / block up (only works airborne); they're teleported to the side instead.
25. Down special's floors / ceilings have no side collision, and can't be fully dropped through: the fighter is left
    floating inside the slab, unable to land.
26. The specials' HUD should be slightly more transparent.
27. Pillars / blocks don't visually switch sides when attaching to a surface: the model clips into the surface it's on
    (attached to a wall / ceiling it should face out of it).
28. Pillars and walls are too large: cut them to half (the user, after seeing MHUR's real sizes; slabs unchanged).
29. The voice lines he uses leave out the lines specific to alpha, beta and gamma, and a few others. Wanted: each
    special plays its own MHUR skill lines, and every in-battle MHUR voice cue with a Smash equivalent is used.
29. His voice leaves out the lines specific to alpha, beta and gamma (and a few others). Wanted: each special its own
    MHUR skill lines, and every MHUR in-battle cue with a Smash equivalent used.
30. Neutral special's (alpha's) projectile disappears when it hits an opponent. Wanted: it pierces opponents (each hit
    once, no flinch) and flies on until it meets a surface (then the pillar) or leaves through the blast zone.
31. The pillar's side facing the camera renders open: you see through the front into the inside of its back faces
    (the user's Cemu screenshot). Wanted: every visible face of the pillar, wall and slab draws from the game camera in
    every orientation (floor / both walls / ceiling).
32. Jab 2 / 3 are still unusable in game: the cancel window doesn't work the way MHUR's does (v2.2's fix, Mario's
    combo flag at MHUR's chain frames 28 / 23, didn't work in Cemu). Wanted: an attack press any time during jab 1 is
    buffered and jab 2 starts at MHUR's chain frame (same for 2 -> 3); a press after the window does nothing (or
    restarts jab 1 after IASA, as Smash does).
33. Neutral / down special used on the ground at his feet still leave him on the ground (not carried up): the cave's
    carry works in its test but not in game.
34. Pillars slightly larger than v2.4's half size (~60 - 65 % of MHUR's); beta's walls (the user's v2.4 screenshot:
    five sections on Smashville, each far taller than him) about 60 % of v2.4's height and width (21.6 x 34.8 ->
    about 13 x 21), thickness in proportion, the collision matching; slabs unchanged.
35. Gamma's slab can't be rolled off its left end (the right end works).
36. Jab still doesn't work in game. Wanted (the user): his own MSC watches for a fresh attack press during jab 1 / 2
    (to the end of MHUR's input window), remembers it, and at MHUR's chain frame starts the next jab itself, not
    through Mario's combo flags.
37. No damage cracking on the cement: at MHUR's crack health (DB ひび割れ体力) the cracked look; the break visible at 0.
38. Air tech still doesn't clamp or add speed out of hitstun in game (the knockback keeps going): Smash 4's knockback lives in its own kinetic energy that the usual speed calls don't reach.
39. Forward air buffered in jumpsquat as MHUR's air melee: an attack press during JumpSquat (forward / neutral stick)
    comes out as forward air on the first airborne frame; other ground attacks out of jumpsquat unchanged.
40. He lands out of forward air too early: before MHUR's landing-enable time touching the ground keeps him in the
    forward air (grounded, the motion going on, his speed handled); from it, landing as normal.
41. Wall run (v2.6, the user's screenshot 60): he doesn't stand on the wall; the model leans / slides into it.
    Wanted: on the surface, running up it, both facings, slopes, over the top.
42. A dash started right next to a wall goes into StopWall instead of the wall run (stick held his way).
43. Riding a pillar upwards from the ground keeps him airborne until he attacks or jumps. Wanted: landed on its top.
44. The gamma floor doesn't move him up at all. Wanted: the slab lifts him (and opponents on it) onto its top.
45. The balls spawn too far from his hand and move far too fast (screenshot 62); gamma seems to expand on the ground
    before it can hit an opponent below him. Wanted: at his hand, speeds x 0.25 (gravity x 0.0625), hits first.
46. Forward air buffered from jumpsquat even when it wasn't the aerial pressed (jump + attack, stick neutral, gives
    forward air). Wanted: the aerial the stick / C-stick chose; only forward air keeps the MHUR buffer.

