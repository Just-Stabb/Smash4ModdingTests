using System;
using System.Collections.Generic;
using System.Drawing;
using System.Globalization;
using System.Linq;
using System.Windows.Forms;
using Sm4shCommand.Viewer;

namespace Sm4shCommand.GUI
{
    /// <summary>
    /// v1.7.38: the Hitbox Viewer's physics dummy (the Dummy tab). The move's hitboxes, frame by frame, hit a dummy that
    /// stands (or is held in the air) where it is put; each hit's knockback is the calculator's (its Target, Target %, rage,
    /// staleness, DI and multipliers), and the dummy then flies frame by frame with the game's launch decay, gravity, speed
    /// caps, landing and blast zones (Viewer\DummySim.cs; the README's "The physics dummy" says what is read from the
    /// executable and what is inferred). Ranges: the spacing (Distance, its buttons, the ruler) and a percent sweep (a
    /// flight per starting percent, and the lowest KO percent on the stage picked).
    /// </summary>
    public partial class HitboxViewer
    {
        static readonly CultureInfo IC = CultureInfo.InvariantCulture;

        void BuildDummy(TabPage page)
        {
            dummyFacing.Items.AddRange(new object[] { "Facing the attacker", "Facing away" });
            dummyFacing.SelectedIndex = 0;
            stageBox.Items.Add("No stage");
            string lastStage = Runtime.GetSettingText("ViewerStage", "");
            foreach (var st in StageInfo.Load())
            {
                stageBox.Items.Add(st);
                if (st.Name == lastStage) stageBox.SelectedItem = st;
            }
            if (stageBox.SelectedIndex < 0) stageBox.SelectedIndex = 0;
            var panel = new FlowLayoutPanel { Dock = DockStyle.Fill, FlowDirection = FlowDirection.TopDown, WrapContents = false, AutoScroll = true, Padding = new Padding(4) };
            Func<Control[], FlowLayoutPanel> line = cs =>
            {
                var l = new FlowLayoutPanel { AutoSize = true, WrapContents = false, Margin = new Padding(0, 1, 0, 1) };
                l.Controls.AddRange(cs);
                return l;
            };
            Func<string, Label> lab = t => new Label { Text = t, AutoSize = true, Padding = new Padding(0, 5, 0, 0) };
            var tipButton = new Button { Text = "Tip of the reach", AutoSize = true };
            tipButton.Click += (o, e) => MoveDummy(TipDistance(), (float)dummyY.Value);
            var presetLine = new List<Control> { lab("Spacing:"), tipButton };
            foreach (int d in new[] { 5, 10, 15, 20, 30 })
            {
                int dd = d;
                var b = new Button { Text = d.ToString(IC), Width = 34 };
                b.Click += (o, e) => MoveDummy(dd, (float)dummyY.Value);
                presetLine.Add(b);
            }
            var note = new Label
            {
                AutoSize = true, MaximumSize = new Size(410, 0), ForeColor = Color.DimGray, Padding = new Padding(0, 6, 0, 0),
                Text = "Drag the dummy (the dashed capsule) in the view, or in the stage view (drag anywhere else there to move " +
                       "the attacker). Its fighter, starting percent, rage, staleness, DI and multipliers are the calculator's below " +
                       "(Target, Target %); \"Target in the air\" holds it in the air at Height until it's hit.\r\n" +
                       "Ranges, two ways: the spacing (Distance and its buttons, shown on the ruler), and the percent sweep (its " +
                       "flight from each starting percent, red when it is KO'd; with a stage, the lowest KO percent).\r\n" +
                       "Physics: launch decay 0.051, gravity, max fall, speed caps and the blast zone as the executable does them; " +
                       "landing / bouncing and the hurtbox (a capsule from the fighter's size) are approximations: README, " +
                       "\"The physics dummy\".",
            };
            panel.Controls.Add(dummyOn);
            panel.Controls.Add(line(new Control[] { lab("Distance"), dummyZ, lab("Height"), dummyY, dummyFacing }));
            panel.Controls.Add(line(presetLine.ToArray()));
            panel.Controls.Add(line(new Control[] { lab("Stage"), stageBox, lab("Attacker at x"), attackerX }));
            panel.Controls.Add(line(new Control[] { showRuler, showInset, findKO }));
            panel.Controls.Add(line(new Control[] { sweepOn, sweepFrom, lab("% to"), sweepTo, lab("% step"), sweepStep }));
            panel.Controls.Add(koLabel);
            panel.Controls.Add(note);
            page.Controls.Add(panel);
            var tips = new ToolTip();
            tips.SetToolTip(dummyZ, "How far in front of the attacker's origin the dummy stands (negative: behind it).");
            tips.SetToolTip(dummyY, "Its feet's height above the floor (with \"Target in the air\" ticked, it is held there until hit).");
            tips.SetToolTip(tipButton, "Put the dummy where the move's furthest hitbox just reaches it.");
            tips.SetToolTip(attackerX, "Where the attacker stands on the stage (it faces right). The stage's floor is at the attacker's feet.");
            tips.SetToolTip(findKO, "With a stage: the lowest starting percent (0 - 999) at which the move KOs the dummy from here.");
            tips.SetToolTip(sweepOn, "Draw the dummy's flight from each starting percent (from / to / step), red when it is KO'd.");

            foreach (var n in new[] { dummyZ, dummyY, attackerX, sweepFrom, sweepTo, sweepStep })
                n.ValueChanged += (o, e) => { if (!dummySync) Calc(); };
            dummyFacing.SelectedIndexChanged += (o, e) => Calc();
            stageBox.SelectedIndexChanged += (o, e) =>
            {
                var st = stageBox.SelectedItem as StageInfo;
                Runtime.SetSettingText("ViewerStage", st != null ? st.Name : "");
                attackerX.Enabled = st != null;
                Calc();
            };
            attackerX.Enabled = stageBox.SelectedItem is StageInfo;
            dummyOn.CheckedChanged += (o, e) => { Runtime.SetSetting("ViewerDummy", dummyOn.Checked); Calc(); };
            showRuler.CheckedChanged += (o, e) => { Runtime.SetSetting("ViewerRuler", showRuler.Checked); view.ShowRuler = showRuler.Checked; view.Invalidate(); };
            showInset.CheckedChanged += (o, e) => { Runtime.SetSetting("ViewerStageView", showInset.Checked); view.ShowStageInset = showInset.Checked; view.Invalidate(); };
            findKO.CheckedChanged += (o, e) => { Runtime.SetSetting("ViewerFindKO", findKO.Checked); Calc(); };
            sweepOn.CheckedChanged += (o, e) => Calc();
            view.ShowRuler = showRuler.Checked;
            view.ShowStageInset = showInset.Checked;
            view.DummyMoved += (z, y) => MoveDummy(z, y);
            view.AttackerMoved += x => { if (attackerX.Enabled) attackerX.Value = Clamp(attackerX, x); };
        }

        static decimal Clamp(NumericUpDown n, double v)
        {
            return Math.Max(n.Minimum, Math.Min(n.Maximum, (decimal)Math.Round(v, n.DecimalPlaces)));
        }

        /// <summary>Puts the dummy at z (forward of the attacker) and y (its feet); above the floor it is held in the air.</summary>
        void MoveDummy(float z, float y)
        {
            dummySync = true;
            dummyZ.Value = Clamp(dummyZ, z);
            dummyY.Value = Clamp(dummyY, y);
            bool air = dummyY.Value > 0;
            if (aerial.Checked != air) aerial.Checked = air;
            dummySync = false;
            Calc();
        }

        /// <summary>The distance at which the move's furthest hitbox (on the ground's side of the attacker) just touches the
        /// dummy: its furthest reach forward plus the hurtbox's radius.</summary>
        float TipDistance()
        {
            var s = DummyNow();
            float best = float.MinValue;
            for (int sf = 1; sf <= Math.Max(1, animCount); sf++)
                foreach (var b in BoxesAt(sf))
                    best = Math.Max(best, Math.Max(b.A[2], b.B[2]) + b.H.Size);
            if (best == float.MinValue) return (float)dummyZ.Value;
            return (float)Math.Floor((best + s.Radius - 0.2f) * 10) / 10;
        }

        DummySetup DummyNow()
        {
            return new DummySetup
            {
                Calc = new KnockbackInput
                {
                    Target = target.SelectedItem as FighterAttributes, TargetPercent = (float)targetPct.Value,
                    AttackerPercent = (float)attackerPct.Value, StaleCount = (int)stale.Value, ChargeFrames = (float)charge.Value,
                    Crouching = crouch.Checked, KbMultiplier = (float)kbMult.Value, LaunchRate = (float)launchRate.Value,
                    UseDI = useDI.Checked, DIAngle = (float)diAngle.Value, DIMultiplier = (float)diMul.Value,
                },
                Z = (float)dummyZ.Value, Y = (float)dummyY.Value, Airborne = aerial.Checked, FacingAttacker = dummyFacing.SelectedIndex != 1,
                Stage = stageBox.SelectedItem as StageInfo, AttackerX = (float)attackerX.Value, Floor = floor.Checked,
                HitstunMul = (float)hitstunMul.Value, AttackerStopMul = (float)selfStopMul.Value, TargetStopMul = (float)enemyStopMul.Value,
            };
        }

        /// <summary>The move's hitboxes on script frame sf with their two ends in the attacker's space (cached until the
        /// script runs again).</summary>
        List<DummyHitbox> BoxesAt(int sf)
        {
            List<DummyHitbox> l;
            if (boxCache.TryGetValue(sf, out l)) return l;
            l = new List<DummyHitbox>();
            if (sf >= 1 && sf <= probe.Count && probe[sf - 1].Hitboxes.Count > 0)
            {
                float af = Math.Max(0, probe[sf - 1].AnimFrame);
                if (anim != null && anim.Frames > 0) af = Math.Min(af, anim.Frames - 1);
                var world = assets.Skeleton.World(anim, af);
                foreach (var h in probe[sf - 1].Hitboxes)
                {
                    if (h.Grab) continue;
                    int bi = assets.Skeleton.ScriptBone(h.Bone);
                    if (bi < 0 || bi >= world.Length) continue;
                    var m = world[bi].ClearScale();
                    var a = m.Transform(h.X, h.Y, h.Z);
                    l.Add(new DummyHitbox { H = h, A = a, B = h.Extended ? m.Transform(h.X2, h.Y2, h.Z2) : a });
                }
            }
            boxCache[sf] = l;
            return l;
        }

        IEnumerable<VarWrite> WritesAt(int sf) { return sf >= 1 && sf <= probe.Count ? probe[sf - 1].Writes : null; }
        bool ClearedAt(int sf) { return sf >= 1 && sf <= probe.Count && probe[sf - 1].Cleared; }

        void ClearDummyView()
        {
            dummyKey = null;
            view.DummyBox = null;
            view.DummyHome = null;
            view.Stage = null;
            view.DummyFlight = null;
            view.DummyFlightNow = -1;
            view.KOPoint = null;
            view.SweepPaths.Clear();
            view.SweepLabels.Clear();
            view.SweepKO.Clear();
            koLabel.Text = "";
        }

        void CalcDummy()
        {
            var s = DummyNow();
            int scriptFrames = Math.Max(1, animCount);
            string key = string.Join("|", new object[] {
                probeVersion, scriptFrames, s.Calc.Target != null ? s.Calc.Target.Name : "-", s.Calc.TargetPercent, s.Calc.AttackerPercent,
                s.Calc.StaleCount, s.Calc.ChargeFrames, s.Calc.Crouching, s.Calc.KbMultiplier, s.Calc.LaunchRate, s.Calc.UseDI, s.Calc.DIAngle,
                s.Calc.DIMultiplier, s.Z, s.Y, s.Airborne, s.FacingAttacker, s.Stage != null ? s.Stage.Name : "-", s.AttackerX, s.Floor,
                s.HitstunMul, s.AttackerStopMul, s.TargetStopMul, findKO.Checked, sweepOn.Checked, sweepFrom.Value, sweepTo.Value,
                sweepStep.Value }.Select(x => Convert.ToString(x, IC)).ToArray());
            if (key != dummyKey || dummyRun == null)
            {
                dummyKey = key;
                dummySetup = s;
                dummyRun = DummySim.Run(s, scriptFrames, BoxesAt, WritesAt, ClearedAt);
                sweep = sweepOn.Checked ? DummySim.Sweep(s, (float)sweepFrom.Value, (float)sweepTo.Value, (float)sweepStep.Value,
                                                         scriptFrames, BoxesAt, WritesAt, ClearedAt) : null;
                koPercent = findKO.Checked && s.Stage != null && dummyRun.Hits.Count > 0
                    ? DummySim.KOPercent(s, scriptFrames, BoxesAt, WritesAt, ClearedAt) : -1;
                FillDummyView();
                results.Text = DummyReport();
            }
            var run = dummyRun;
            // the slider: the move, or on to the frame the dummy can act (or is KO'd)
            int until = run.KOReal > 0 ? run.KOReal : run.ActsReal;
            int count = animCount;
            if (untilActionable.Checked && until > 0) count = Math.Max(animCount, run.At(until).Script + 1);
            if (SetTimeline(count, run.AttackerStops)) return;
            PlaceDummy(timeline[Pos()][1]);
            view.Recompute();
        }

        void FillDummyView()
        {
            var s = dummySetup;
            var run = dummyRun;
            view.Stage = s.Stage;
            view.AttackerX = s.AttackerX;
            view.DummyFlight = run.Flight(s.Height);
            view.Trajectory = view.DummyFlight.Count >= 2 ? view.DummyFlight : null;
            view.TrajectoryOrigin = new[] { 0f, 0f, 0f };
            var ko = run.KOReal > 0 ? run.At(run.KOReal) : null;
            view.KOPoint = ko != null ? new[] { ko.Z, ko.Y + s.Height / 2 } : null;
            view.SweepPaths.Clear();
            view.SweepLabels.Clear();
            view.SweepKO.Clear();
            if (sweep != null)
                foreach (var kv in sweep)
                {
                    view.SweepPaths.Add(kv.Value.Flight(s.Height));
                    view.SweepLabels.Add(kv.Key.ToString("0.#", IC) + "%");
                    view.SweepKO.Add(kv.Value.KOReal > 0);
                }
            string stage = s.Stage != null ? s.Stage.Name : null;
            if (run.Hits.Count == 0)
                koLabel.Text = "No hit from here: the nearest hitbox stays " + run.ClosestGap.ToString("0.##", IC) +
                               " units away (script frame " + run.ClosestFrame + ").";
            else if (stage == null)
                koLabel.Text = "Pick a stage for the blast zones (KO and the KO percent).";
            else if (!findKO.Checked)
                koLabel.Text = run.KOReal > 0 ? "KO'd on " + stage + " from " + s.Calc.TargetPercent.ToString("0.#", IC) + "%." : "";
            else
                koLabel.Text = koPercent >= 0
                    ? string.Format(IC, "KO percent on {0}: {1}% (from this spacing, the calculator's settings)", stage, koPercent)
                    : "No KO on " + stage + " from here, up to 999%.";
        }

        string DummyReport()
        {
            var s = dummySetup;
            var run = dummyRun;
            var t = s.Calc.Target;
            var l = new List<string>();
            l.Add(string.Format(IC, "Physics dummy: {0} (weight {1}, gravity {2}, max fall {3}), {4:0.#}% , {5:0.#} forward{6}{7}",
                t != null ? t.Name : "default fighter", t != null ? t.Weight : 100, t != null ? t.Gravity : 0.08f, t != null ? t.FallSpeed : 1.5f,
                s.Calc.TargetPercent, s.Z, s.Airborne ? string.Format(IC, ", {0:0.#} up (held in the air)", s.Y) : "",
                s.Stage != null ? string.Format(IC, ", on {0} (attacker at x {1:0.#})", s.Stage.Name, s.AttackerX) : ""));
            if (run.Hits.Count == 0)
                l.Add(string.Format(IC, "No hit: the nearest hitbox stays {0:0.##} units from the hurtbox (script frame {1}). " +
                                        "Move the dummy closer (Dummy tab: Tip of the reach).", run.ClosestGap, run.ClosestFrame));
            for (int i = 0; i < run.Hits.Count; i++)
            {
                var h = run.Hits[i];
                var r = h.Result;
                l.Add("");
                l.Add(string.Format(IC, "Hit {0}: hitbox {1} on script frame {2} (real frame {3}), {4}", i + 1, h.Hitbox.Id, h.Script, h.Real,
                    h.Grounded ? "on the ground" : "in the air"));
                l.Add(string.Format(IC, "  {0:0.##}% -> {1:0.##}%   knockback {2:0.##}{3}, angle {4:0.#}{5}", h.PercentBefore,
                    h.PercentBefore + r.Damage, r.KB, r.Tumble ? " (tumble)" : "", r.Angle, r.KBLimit != null ? " (" + r.KBLimit + ")" : ""));
                l.Add(string.Format(IC, "  launch speed {0:0.###} forward, {1:0.###} up   hitlag: dummy {2}, attacker {3}   hitstun {4}" +
                    " (airdodge {5}, aerial {6})", h.VX, h.VY, r.FinalTargetHitlag, r.FinalAttackerHitlag, r.FinalHitstun,
                    r.FinalAirdodgeCancel, r.FinalAerialCancel));
                l.Add(string.Format(IC, "  SDI x{0:0.##} (smash DI in hitlag: not simulated, the dummy holds still)", h.Hitbox.SDI));
                if (h.How.Length > 0) l.Add("  " + h.How);
                if (r.Hold != null) l.Add("  " + r.Hold);
                foreach (var n in r.ScriptNotes) l.Add("  script: " + n);
            }
            if (run.Hits.Count > 0)
            {
                l.Add("");
                if (run.KOReal > 0)
                    l.Add(string.Format(IC, "KO: off the {0} blast zone on real frame {1} (script frame {2})", run.KOSide, run.KOReal,
                        run.At(run.KOReal).Script));
                else if (run.ActsReal > 0)
                {
                    if (run.FellReal > 0)
                        l.Add(string.Format(IC, "Out of the {0} blast zone on real frame {1}, after it could act (no recovery here): " +
                                                "not counted as a KO", run.FellSide, run.FellReal));
                    var a = run.At(run.ActsReal);
                    l.Add(string.Format(IC, "Can act on real frame {0} (script frame {1}), at {2:0.#} forward, {3:0.#} up{4}", run.ActsReal,
                        a.Script, a.Z, a.Y, a.Knockdown ? " (knocked down)" : ""));
                }
                var last = run.States[run.States.Count - 1];
                l.Add(string.Format(IC, "Last frame shown: {0:0.#} forward, {1:0.#} up, {2:0.#}%", last.Z, last.Y, last.Percent));
            }
            if (sweep != null)
            {
                l.Add("");
                l.Add("Percent sweep (starting percent: hits, KO / where it can act):");
                foreach (var kv in sweep)
                {
                    var r = kv.Value;
                    string end = r.KOReal > 0 ? "KO (" + r.KOSide + ") on real frame " + r.KOReal
                        : r.FellReal > 0 ? "no KO (fell out of the " + r.FellSide + " after it could act)"
                        : r.ActsReal > 0 ? string.Format(IC, "acts on real frame {0} at {1:0.#}, {2:0.#}", r.ActsReal, r.At(r.ActsReal).Z, r.At(r.ActsReal).Y)
                        : r.Hits.Count == 0 ? "no hit" : "still in hitstun";
                    l.Add(string.Format(IC, "  {0,5:0.#}%: {1} hit{2}, {3}", kv.Key, r.Hits.Count, r.Hits.Count == 1 ? "" : "s", end));
                }
            }
            l.Add("");
            l.Add("Knockback: Sm4sh-Calculator's formulas (the calculator's settings below). Flight: launch decay 0.051 a frame, " +
                  "gravity / max fall from fighter_param, the speed caps and the blast zone as the executable does them (README).");
            return string.Join("\r\n", l.ToArray());
        }

        /// <summary>The dummy on real frame `real`: its place, animation (standing, hitlag, hurt / tumbling, knocked down,
        /// falling) and status.</summary>
        void PlaceDummy(int real)
        {
            var s = dummySetup;
            var run = dummyRun;
            var st = run.At(real);
            float h = s.Height, rad = s.Radius;
            float z = st != null ? st.Z : s.Z, y = st != null ? st.Y : s.Airborne ? s.Y : 0;
            float shake = st != null && (st.Hitlag || st.Hitstop) ? ((real & 1) == 0 ? 0.35f : -0.35f) : 0;
            view.DummyBox = new[] { z, y, h, rad };
            view.DummyHome = new[] { s.Z, s.Airborne ? s.Y : 0 };
            view.DummyFlightNow = run.LaunchReal > 0 ? real - run.LaunchReal : -1;
            string name = enemy != null && enemy.Name.Length > 0 ? char.ToUpper(enemy.Name[0]) + enemy.Name.Substring(1)
                        : s.Calc.Target != null ? s.Calc.Target.Name : "Dummy";
            view.EnemyStatus = st == null ? null : string.Format(IC, "{0}: {1:0.#}%, {2}", name, st.Percent, st.Status);
            if (enemy == null || !showEnemy.Checked || st != null && st.KO) { view.Enemy = null; return; }
            bool towardAttacker = s.FacingAttacker;
            var e = new EnemyFigure { Assets = enemy, Z = z + shake, Y = y, FacingAway = towardAttacker ? z < 0 : z >= 0 };
            string pick = enemyStand;
            float frame = real;
            if (st != null && st.Hit >= 0)
            {
                var hit = run.Hits[st.Hit];
                int since = real - hit.Real - hit.Result.FinalTargetHitlag - 1;     // frames since the launch frame
                string damage = hit.Result.Tumble ? enemyFly ?? enemyHurt : enemyHurt ?? enemyFly;
                if (st.Hitlag) { pick = damage; frame = 0; }
                else if (st.Knockdown) { pick = enemyDown ?? damage; frame = since; }
                else if (st.InHitstun || st.Hitstop) { pick = damage; frame = Math.Max(0, since); }
                else if (!st.Grounded) { pick = enemyFall ?? enemyFly ?? enemyStand; }
            }
            e.Animation = pick != null ? enemy.GetAnimation(pick) : null;
            if (e.Animation != null && e.Animation.Frames > 0)
                e.Frame = pick == enemyStand || pick == enemyFall || pick == enemyDown ? frame % e.Animation.Frames : Math.Min(frame, e.Animation.Frames - 1);
            view.Enemy = e;
        }
    }
}
