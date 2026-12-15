using System;
using System.Collections.Generic;
using System.Linq;
using System.Text.RegularExpressions;

namespace MovesetMapper.Core
{
    /// <summary>The slot list's groups (the same rules as tools/moveset_mapper.py slot_group) and a plain-words hint for
    /// the common script names.</summary>
    public static class SlotGroups
    {
        public static readonly string[][] All =
        {
            new[] { "ground", "Ground attacks" }, new[] { "smash", "Smash attacks" }, new[] { "aerial", "Aerials" },
            new[] { "special", "Specials" }, new[] { "throw", "Grabs and throws" }, new[] { "movement", "Movement" },
            new[] { "damage", "Damage" }, new[] { "appeal", "Taunts, entry and wins" }, new[] { "other", "Other" },
        };

        public static string Label(string id)
        {
            var g = All.FirstOrDefault(x => x[0] == id);
            return g == null ? id : g[1];
        }

        static readonly Regex Code = new Regex(@"^([A-Z])(\d\d)(.*)$");

        /// <summary>The script name of a motion key, as Sm4shCommand names the scripts: C00Attack11 -> Attack11.</summary>
        public static string ScriptName(string key)
        {
            return Regex.IsMatch(key, @"^[A-Z]\d\d") ? key.Substring(3) : key;
        }

        public static string Group(string folder, string key)
        {
            string f = folder.ToLowerInvariant();
            if (f == "bodyentry" || f == "bodyresult") return "appeal";
            if (f != "body" && f.StartsWith("body")) return "other";
            var m = Code.Match(key);
            if (!m.Success) return "other";
            char letter = m.Groups[1].Value[0];
            int num = int.Parse(m.Groups[2].Value);
            string rest = m.Groups[3].Value;
            switch (letter)
            {
                case 'C': return num <= 2 ? "ground" : num <= 4 ? "smash" : "aerial";
                case 'D': return "special";
                case 'E': return rest.StartsWith("Thrown") || rest.StartsWith("Capture") ? "damage" : "throw";
                case 'F': return "damage";
                case 'A': case 'B': case 'G': case 'I': case 'K': return "movement";
                case 'J': return "appeal";
                default: return "other";
            }
        }

        static readonly Dictionary<string, string> Names = new Dictionary<string, string>(StringComparer.OrdinalIgnoreCase)
        {
            {"Wait1", "idle"}, {"Wait2", "idle 2"}, {"Wait3", "idle 3"}, {"WaitItem", "idle holding an item"},
            {"Attack11", "jab 1"}, {"Attack12", "jab 2"}, {"Attack13", "jab 3"}, {"Attack100", "rapid jab"},
            {"Attack100Start", "rapid jab start"}, {"Attack100End", "rapid jab end"}, {"AttackDash", "dash attack"},
            {"AttackS3S", "forward tilt"}, {"AttackS3Hi", "forward tilt (up)"}, {"AttackS3Lw", "forward tilt (down)"},
            {"AttackHi3", "up tilt"}, {"AttackLw3", "down tilt"},
            {"AttackS4S", "forward smash"}, {"AttackS4Hi", "forward smash (up)"}, {"AttackS4Lw", "forward smash (down)"},
            {"AttackS4Charge", "forward smash charge"}, {"AttackHi4", "up smash"}, {"AttackHi4Charge", "up smash charge"},
            {"AttackLw4", "down smash"}, {"AttackLw4Charge", "down smash charge"},
            {"AttackAirN", "neutral air"}, {"AttackAirF", "forward air"}, {"AttackAirB", "back air"},
            {"AttackAirHi", "up air"}, {"AttackAirLw", "down air"},
            {"LandingAirN", "neutral air landing"}, {"LandingAirF", "forward air landing"}, {"LandingAirB", "back air landing"},
            {"LandingAirHi", "up air landing"}, {"LandingAirLw", "down air landing"},
            {"Final", "Final Smash"}, {"FinalAir", "Final Smash (air)"},
            {"Catch", "grab"}, {"CatchDash", "dash grab"}, {"CatchTurn", "pivot grab"}, {"CatchWait", "holding"},
            {"CatchAttack", "pummel"}, {"CatchCut", "grab release"},
            {"ThrowF", "forward throw"}, {"ThrowB", "back throw"}, {"ThrowHi", "up throw"}, {"ThrowLw", "down throw"},
            {"AppealHi", "up taunt"}, {"AppealS", "side taunt"}, {"AppealLw", "down taunt"},
            {"Entry", "entrance"}, {"Win1", "victory 1"}, {"Win2", "victory 2"}, {"Win3", "victory 3"},
            {"Win1Wait", "victory 1 (held)"}, {"Win2Wait", "victory 2 (held)"}, {"Win3Wait", "victory 3 (held)"},
            {"Lose", "clapping (lost)"},
            {"WalkSlow", "walk (slow)"}, {"WalkMiddle", "walk"}, {"WalkFast", "walk (fast)"}, {"Turn", "turn around"},
            {"Dash", "initial dash"}, {"Run", "run"}, {"RunBrakeL", "run stop"}, {"RunBrakeR", "run stop"},
            {"TurnRun", "run turn"}, {"JumpSquat", "jump squat"}, {"JumpF", "jump"}, {"JumpB", "jump (backward)"},
            {"JumpAerialF", "double jump"}, {"JumpAerialB", "double jump (backward)"}, {"Fall", "fall"},
            {"FallSpecial", "helpless fall"}, {"LandingLight", "landing"}, {"LandingHeavy", "landing (heavy)"},
            {"LandingFallSpecial", "helpless landing"}, {"Squat", "crouch"}, {"SquatWait", "crouching"}, {"SquatRv", "stand up"},
            {"Guard", "shield"}, {"GuardOn", "shield up"}, {"GuardOff", "shield down"}, {"GuardDamage", "shield hit"},
            {"EscapeF", "roll forward"}, {"EscapeB", "roll back"}, {"EscapeN", "spot dodge"}, {"EscapeAir", "air dodge"},
            {"CliffCatch", "ledge grab"}, {"CliffWait", "on the ledge"}, {"CliffAttackQuick", "ledge attack"},
            {"CliffClimbQuick", "ledge climb"}, {"CliffEscapeQuick", "ledge roll"}, {"CliffJumpQuick1", "ledge jump"},
            {"Ottotto", "teeter"}, {"OttottoWait", "teetering"}, {"Pass", "drop through"},
            {"DamageHi1", "hurt (high)"}, {"DamageN1", "hurt"}, {"DamageLw1", "hurt (low)"}, {"DamageAir1", "hurt (air)"},
            {"DamageFlyHi", "launched (up)"}, {"DamageFlyN", "launched"}, {"DamageFlyLw", "launched (down)"},
            {"DamageFlyRoll", "launched (tumbling)"}, {"DownAttackU", "getup attack (face up)"}, {"DownAttackD", "getup attack (face down)"},
            {"DownStandU", "getup (face up)"}, {"DownStandD", "getup (face down)"}, {"Passive", "tech"},
            {"FuraFura", "dizzy"}, {"FuraSleepLoop", "asleep"}, {"Swim", "swimming"},
            {"DamageHi2", "hurt (high, 2)"},
            {"DamageHi3", "hurt (high, 3)"},
            {"DamageN2", "hurt 2"},
            {"DamageN3", "hurt 3"},
            {"DamageLw2", "hurt (low, 2)"},
            {"DamageLw3", "hurt (low, 3)"},
            {"DamageAir2", "hurt (air, 2)"},
            {"DamageAir3", "hurt (air, 3)"},
            {"DamageFall", "tumbling"},
            {"DownBoundU", "bounce (face up)"},
            {"DownBoundD", "bounce (face down)"},
            {"DownWaitU", "lying (face up)"},
            {"DownWaitD", "lying (face down)"},
            {"PassiveStandF", "tech roll forward"},
            {"PassiveStandB", "tech roll back"},
            {"FuraFuraEnd", "dizzy end"},
            {"ShieldBreakFly", "shield break"},
            {"FallF", "fall (forward)"},
            {"FallB", "fall (backward)"},
            {"FallAerial", "fall after a double jump"},
            {"FallAerialF", "fall after a double jump (forward)"},
            {"FallAerialB", "fall after a double jump (backward)"},
        };

        static readonly Dictionary<string, string> Specials = new Dictionary<string, string>
        {
            {"N", "neutral special"}, {"S", "side special"}, {"Hi", "up special"}, {"Lw", "down special"},
        };

        /// <summary>A plain-words hint for a script name ("" when there is none).</summary>
        public static string Friendly(string script)
        {
            if (string.IsNullOrEmpty(script)) return "";
            string s;
            if (Names.TryGetValue(script, out s)) return s;
            var a = Regex.Match(script, @"^Appeal(Hi|S|Lw)([RL])$");
            if (a.Success)
                return (a.Groups[1].Value == "Hi" ? "up" : a.Groups[1].Value == "S" ? "side" : "down") + " taunt (" + (a.Groups[2].Value == "R" ? "right" : "left") + ")";
            var m = Regex.Match(script, @"^Special(Air)?(N|S|Hi|Lw)(.*)$");
            if (m.Success)
                return Specials[m.Groups[2].Value] + (m.Groups[1].Success ? " (air)" : "") + (m.Groups[3].Value.Length > 0 ? " - " + m.Groups[3].Value : "");
            var f = Regex.Match(script, @"^Final(Air)?([A-Z].*)$");
            if (f.Success) return "Final Smash" + (f.Groups[1].Success ? " (air)" : "") + " - " + f.Groups[2].Value;
            return "";
        }
    }
}
