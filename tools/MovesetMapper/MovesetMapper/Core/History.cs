using System;
using System.Collections.Generic;

namespace MovesetMapper.Core
{
    /// <summary>Undo / redo for every change (v0.5.0): the project's whole state as text (Project.Snapshot) after each change
    /// is noted; Undo puts the one before back. Changes noted within `Coalesce` of the last (typing a note, a slider) make
    /// one step. Nothing in the app has to say what it changed: a change is any difference in the snapshot.</summary>
    public class History
    {
        class Step { public string State, Label; }

        readonly Func<string> snapshot;
        readonly Action<string> restore;
        readonly List<Step> undo = new List<Step>(), redo = new List<Step>();
        string last;
        DateTime lastAt = DateTime.MinValue;
        public TimeSpan Coalesce = TimeSpan.Zero;
        public int Limit = 200;
        public Func<DateTime> Now = () => DateTime.UtcNow;

        public History(Func<string> snapshot, Action<string> restore)
        {
            this.snapshot = snapshot;
            this.restore = restore;
            Reset();
        }

        /// <summary>Starts again from the current state (a new or opened mapping): nothing to undo.</summary>
        public void Reset()
        {
            last = snapshot();
            undo.Clear();
            redo.Clear();
            lastAt = DateTime.MinValue;
        }

        public int UndoCount { get { return undo.Count; } }
        public int RedoCount { get { return redo.Count; } }
        public string UndoLabel { get { return undo.Count > 0 ? undo[undo.Count - 1].Label : null; } }
        public string RedoLabel { get { return redo.Count > 0 ? redo[redo.Count - 1].Label : null; } }

        /// <summary>Notes a change, if there is one (true): the state before it becomes an undo step.</summary>
        public bool Note(string label = null)
        {
            string now = snapshot();
            if (now == last) return false;
            var t = Now();
            if (undo.Count > 0 && Coalesce > TimeSpan.Zero && t - lastAt < Coalesce && label == null) { /* same step as the last */ }
            else
            {
                undo.Add(new Step { State = last, Label = label ?? "change" });
                if (undo.Count > Limit) undo.RemoveAt(0);
            }
            lastAt = t;
            last = now;
            redo.Clear();
            return true;
        }

        public bool Undo()
        {
            Note();
            if (undo.Count == 0) return false;
            var s = undo[undo.Count - 1];
            undo.RemoveAt(undo.Count - 1);
            redo.Add(new Step { State = last, Label = s.Label });
            restore(s.State);
            last = snapshot();
            lastAt = DateTime.MinValue;
            return true;
        }

        public bool Redo()
        {
            Note();
            if (redo.Count == 0) return false;
            var s = redo[redo.Count - 1];
            redo.RemoveAt(redo.Count - 1);
            undo.Add(new Step { State = last, Label = s.Label });
            restore(s.State);
            last = snapshot();
            lastAt = DateTime.MinValue;
            return true;
        }
    }
}
