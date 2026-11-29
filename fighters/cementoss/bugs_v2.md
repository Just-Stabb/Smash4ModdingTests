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
