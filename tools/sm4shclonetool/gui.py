#!/usr/bin/env python3
"""Sm4shCloneTool: the window (Tkinter). Pick a base fighter or stage, name the clone, choose its options and
portraits, see where it lands on the character / stage select, then Check and Build the package.

  python gui.py [--data DATA] [--ui UI] [--exe EXE] [--out OUT] [--screenshot FILE.png [--tab fighters|stages]]
"""
import argparse
import base64
import io
import json
import os
import queue
import subprocess
import sys
import threading
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tkinter as tk  # noqa: E402
from tkinter import filedialog, messagebox, ttk  # noqa: E402

from sm4shclonetool import VERSION  # noqa: E402
from sm4shclonetool import roster as R  # noqa: E402
from sm4shclonetool import preview as P  # noqa: E402
from sm4shclonetool import textures as T  # noqa: E402
from sm4shclonetool.fighter import PORTRAIT_SETS  # noqa: E402
from sm4shclonetool.session import Session  # noqa: E402
from sm4shclonetool.anim_import import ANIM_TYPES  # noqa: E402

TITLE = 'Sm4shCloneTool %s' % VERSION
SETTINGS = os.path.join(os.path.expanduser('~'), '.sm4shclonetool.json')
ICON = 48
ICON_SETS = ['chr_10', 'chr_00', 'stock_90', 'chr_13']
EXE_OUTPUT_LABELS = {'rpx': 'patched cross_f.rpx (default)', 'aroma': 'Aroma plugin patch file (Wii U)',
                     'cemu': 'Cemu graphic pack', 'all': 'all three'}


def photo(img, size=None):
    """a PIL image as a Tk PhotoImage (PNG data: no ImageTk needed)"""
    if size:
        img = img.copy()
        img.thumbnail(size)
    buf = io.BytesIO()
    img.save(buf, 'PNG')
    return tk.PhotoImage(data=base64.b64encode(buf.getvalue()))


def load_settings():
    try:
        return json.load(open(SETTINGS))
    except Exception:
        return {}


def save_settings(s):
    try:
        json.dump(s, open(SETTINGS, 'w'), indent=1)
    except Exception:
        pass


class App:
    def __init__(self, root, args):
        self.root = root
        root.title(TITLE)
        root.geometry('1480x1010')
        self.q = queue.Queue()
        self.session = None
        self.images = []
        self.pending_f, self.pending_s = [], []
        self.portraits, self.icons = {}, {}
        st = load_settings()
        self.vars = {k: tk.StringVar(value=getattr(args, k, None) or st.get(k, '')) for k in ('data', 'ui', 'exe', 'out')}
        self.force = tk.BooleanVar(value=False)
        self.exe_output = tk.StringVar(value=EXE_OUTPUT_LABELS.get(getattr(args, 'exe_output', None) or
                                                                   st.get('exe_output') or 'rpx',
                                                                   EXE_OUTPUT_LABELS['rpx']))
        self._folders()
        nb = ttk.Notebook(root)
        nb.pack(fill='both', expand=True, padx=6, pady=4)
        self.nb = nb
        self.ftab, self.stab, self.xtab, self.vtab = ttk.Frame(nb), ttk.Frame(nb), ttk.Frame(nb), ttk.Frame(nb)
        self.itab = ttk.Frame(nb)
        self.mtab = ttk.Frame(nb)
        self.pending_i = []
        nb.add(self.ftab, text='Fighters')
        nb.add(self.xtab, text='Fighter extras (call, fanfare, Kirby, plates, languages)')
        nb.add(self.vtab, text='Voices (a built clone)')
        nb.add(self.stab, text='Stages')
        nb.add(self.itab, text='Import (animations, effects, sounds, articles)')
        nb.add(self.mtab, text='Master & packs (2.2)')
        self._fighter_tab()
        self._extras_tab()
        self._voices_tab()
        self._stage_tab()
        self._import_tab()
        self._master_tab()
        self._bottom()
        root.after(100, self._poll)
        if all(self.vars[k].get() for k in ('data', 'out')):
            root.after(200, self.reload)

    # ------------------------------------------------------------ layout
    def _folders(self):
        f = ttk.LabelFrame(self.root, text='Folders (remembered)')
        f.pack(fill='x', padx=6, pady=4)
        rows = [('data', 'Game data folder (param/, ui/, fighter/, stage/, sound/)', True),
                ('ui', 'Custom UI folder (optional; default data/ui)', True),
                ('exe', 'Current cross_f.rpx (vanilla, or patched by this tool)', False),
                ('out', 'Output / project folder', True)]
        for i, (k, label, is_dir) in enumerate(rows):
            ttk.Label(f, text=label).grid(row=i, column=0, sticky='w', padx=4)
            ttk.Entry(f, textvariable=self.vars[k], width=70).grid(row=i, column=1, sticky='we', padx=4)
            ttk.Button(f, text='Browse...', command=lambda k=k, d=is_dir: self._browse(k, d)).grid(row=i, column=2)
        ttk.Checkbutton(f, text='Patch anyway (executable with another mod\'s code space)', variable=self.force).grid(
            row=0, column=3, padx=8)
        ttk.Button(f, text='Load / refresh', command=self.reload).grid(row=1, column=3, padx=8)
        self.exe_state = ttk.Label(f, text='', foreground='#205080')
        self.exe_state.grid(row=2, column=3, rowspan=2, padx=8, sticky='w')
        o = ttk.Frame(f)
        o.grid(row=4, column=0, columnspan=4, sticky='w', padx=4, pady=(2, 0))
        ttk.Label(o, text='Executable output:').pack(side='left')
        for label in EXE_OUTPUT_LABELS.values():
            ttk.Radiobutton(o, text=label, value=label, variable=self.exe_output,
                            command=self._exe_output_changed).pack(side='left', padx=6)
        ttk.Button(o, text='Rebuild executable outputs', command=self.rebuild_outputs).pack(side='left', padx=6)
        self.outputs_state = ttk.Label(o, text='', foreground='#205080')
        self.outputs_state.pack(side='left', padx=6)
        f.columnconfigure(1, weight=1)

    def exe_output_key(self):
        return next((k for k, v in EXE_OUTPUT_LABELS.items() if v == self.exe_output.get()), 'rpx')

    def _exe_output_changed(self):
        st = load_settings()
        st['exe_output'] = self.exe_output_key()
        save_settings(st)
        if self.session:
            from sm4shclonetool.session import exe_outputs
            self.session.exe_output = exe_outputs(self.exe_output_key())
        self._show_outputs()

    def _show_outputs(self):
        """which executable outputs the package has (each build makes them again, with the chosen one)"""
        if not getattr(self, 'outputs_state', None):
            return
        if not self.session:
            self.outputs_state.config(text='')
            return
        from sm4shclonetool.session import EXE_OUTPUT_NAMES
        have = self.session.present_outputs()
        self.outputs_state.config(text='package has: %s' % (', '.join(EXE_OUTPUT_NAMES[o] for o in have) or 'none yet'))

    def rebuild_outputs(self):
        """the project's clones written again for the chosen executable output, adding no clone"""
        if not self.session:
            return
        s = self.session
        if not s.reg['fighters'] and not s.reg['stages']:
            self.say('Rebuild executable outputs: the project has no clones yet (build one first)')
            return
        if not s.exe:
            self.say('Rebuild executable outputs: choose the executable (cross_f.rpx) first')
            return

        def run():
            try:
                s.rebuild_outputs()
                from sm4shclonetool.session import EXE_OUTPUT_NAMES
                self.say('=== Executable outputs made for %d clone(s): %s' % (
                    len(s.reg['fighters']) + len(s.reg['stages']),
                    ', '.join(EXE_OUTPUT_NAMES[o] for o in s.present_outputs())))
                self.root.after(0, self.reload)
            except Exception as e:
                self.say('REBUILD FAILED (the package was put back as it was): %s' % e)
                self.say(traceback.format_exc())
        threading.Thread(target=run, daemon=True).start()

    def _browse(self, k, is_dir):
        p = filedialog.askdirectory() if is_dir else filedialog.askopenfilename(
            filetypes=[('cross_f.rpx', '*.rpx'), ('all', '*.*')])
        if p:
            self.vars[k].set(p)

    def _roster_panel(self, parent, title):
        lf = ttk.LabelFrame(parent, text=title)
        canvas = tk.Canvas(lf, width=330, background='#1e2433', highlightthickness=0)
        sb = ttk.Scrollbar(lf, orient='vertical', command=canvas.yview)
        inner = tk.Frame(canvas, background='#1e2433')
        inner.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.create_window((0, 0), window=inner, anchor='nw')
        canvas.configure(yscrollcommand=sb.set)
        canvas.pack(side='left', fill='y')
        sb.pack(side='left', fill='y')
        return lf, inner

    def _fighter_tab(self):
        t = self.ftab
        lf, self.f_grid = self._roster_panel(t, 'Base fighter (click one)')
        lf.pack(side='left', fill='y', padx=4, pady=4)
        mid = ttk.Frame(t)
        mid.pack(side='left', fill='y', padx=4)
        form = ttk.LabelFrame(mid, text='Clone')
        form.pack(fill='x')
        self.fv = {}
        fields = [('source', 'Base fighter'), ('name', 'Internal name (lowercase)'), ('cap', 'Cap name (files)'),
                  ('ui_name', 'UI name (portraits / labels)'), ('title', 'Title (shown name)'),
                  ('subtitle', 'Title line (CSS, Boxing Ring)'), ('series', 'Series icon id'), ('costumes', 'Costumes'),
                  ('kind', 'Fighter kind (auto)'), ('ui_id', 'Character id (auto)'),
                  ('after', 'CSS: place after (name / id)'), ('sort_key', 'CSS: or first sort key')]
        for i, (k, label) in enumerate(fields):
            ttk.Label(form, text=label).grid(row=i, column=0, sticky='w', padx=3, pady=1)
            v = tk.StringVar()
            self.fv[k] = v
            ttk.Entry(form, textvariable=v, width=26).grid(row=i, column=1, padx=3, pady=1)
            v.trace_add('write', lambda *_: self._schedule_preview())
        self.fv['name'].trace_add('write', self._auto_names)
        opt = ttk.LabelFrame(mid, text='Options')
        opt.pack(fill='x', pady=4)
        self.independent = tk.BooleanVar(value=True)
        self.own_sound = tk.BooleanVar(value=True)
        self.own_effects = tk.BooleanVar(value=True)
        ttk.Checkbutton(opt, text='Fully independent clone (recommended): own sounds, effects and articles',
                        variable=self.independent, command=self._preset).pack(anchor='w')
        ttk.Checkbutton(opt, text='  Own sound bank (copy of the base\'s)', variable=self.own_sound).pack(anchor='w')
        ttk.Checkbutton(opt, text='  Own effect bank (copy of the base\'s)', variable=self.own_effects).pack(anchor='w')
        self.random = tk.BooleanVar(value=True)
        ttk.Checkbutton(opt, text='In the random select', variable=self.random).pack(anchor='w')
        self.customs = tk.BooleanVar(value=True)
        self.fanfare = tk.BooleanVar(value=True)
        ttk.Checkbutton(opt, text='Custom moves (owns the base\'s; menu labels / icons)', variable=self.customs).pack(anchor='w')
        ttk.Checkbutton(opt, text='Victory fanfare and KO voices (sound config records)', variable=self.fanfare).pack(anchor='w')
        af = ttk.Frame(opt)
        af.pack(fill='x')
        ttk.Label(af, text='Own articles (selected; without an own sound bank they keep the base\'s sounds):').pack(side='left')
        ttk.Button(af, text='All', width=4, command=lambda: self.weapons.select_set(0, 'end')).pack(side='right')
        self.weapons = tk.Listbox(opt, selectmode='multiple', height=3, exportselection=False)
        self.weapons.pack(fill='x')
        ttk.Label(opt, text='Announcer call, fanfare, Kirby\'s copy, name plates, languages: the "Fighter extras" tab.',
                  foreground='#205080').pack(anchor='w')
        pf = ttk.LabelFrame(mid, text='Portraits (default: the base\'s, new texture ids)')
        pf.pack(fill='x', pady=4)
        self.p_set = ttk.Combobox(pf, values=PORTRAIT_SETS, width=9, state='readonly')
        self.p_set.set('chr_00')
        self.p_set.grid(row=0, column=0)
        self.p_nn = ttk.Combobox(pf, values=['all'] + ['%02d' % i for i in range(1, 17)] + [''], width=4)
        self.p_nn.set('01')
        self.p_nn.grid(row=0, column=1)
        ttk.Button(pf, text='Import PNG...', command=self._import_portrait).grid(row=0, column=2)
        ttk.Button(pf, text='Clear', command=self._clear_portraits).grid(row=0, column=3)
        self.p_list = tk.Listbox(pf, height=3, width=46)
        self.p_list.grid(row=1, column=0, columnspan=4, sticky='we')
        bf = ttk.Frame(mid)
        bf.pack(fill='x', pady=4)
        ttk.Button(bf, text='Add to plan', command=self._add_fighter).pack(side='left')
        ttk.Button(bf, text='Remove from plan', command=self._remove_pending).pack(side='left', padx=4)
        right = ttk.LabelFrame(t, text='Character select preview (your UI; the clone highlighted)')
        right.pack(side='left', fill='both', expand=True, padx=4, pady=4)
        self.css_label = tk.Label(right, background='#202840')
        self.css_label.pack(fill='both', expand=True)
        self.css_info = ttk.Label(right, text='', wraplength=820)
        self.css_info.pack(fill='x')

    def _extras_tab(self):
        t = self.xtab
        left = ttk.Frame(t)
        left.pack(side='left', fill='y', padx=6, pady=4)
        self.x = {}

        def radio(parent, key, values, default):
            v = tk.StringVar(value=default)
            self.x[key] = v
            fr = ttk.Frame(parent)
            fr.pack(anchor='w')
            for val, label in values:
                ttk.Radiobutton(fr, text=label, value=val, variable=v,
                                command=self._schedule_plate).pack(side='left')
            return fr

        def wav_row(parent, key):
            v = tk.StringVar()
            self.x[key] = v
            fr = ttk.Frame(parent)
            fr.pack(fill='x')
            ttk.Entry(fr, textvariable=v, width=40).pack(side='left')
            ttk.Button(fr, text='WAV...', command=lambda: v.set(filedialog.askopenfilename(
                filetypes=[('WAV', '*.wav'), ('all', '*.*')]) or v.get())).pack(side='left')
            ttk.Button(fr, text='Preview', command=lambda k=key: self._preview_sound(k)).pack(side='left')
        a = ttk.LabelFrame(left, text='Announcer call (character select and results screen)')
        a.pack(fill='x', pady=3)
        radio(a, 'call', [('own', 'Own copy of the base\'s (default)'), ('share', 'Share the base\'s'),
                          ('wav', 'Import WAV')], 'own')
        wav_row(a, 'call_wav')
        m = ttk.LabelFrame(left, text='Victory fanfare (results screen; the results music after it is the mode\'s)')
        m.pack(fill='x', pady=3)
        radio(m, 'music', [('own', 'Own copy of the base\'s (default)'), ('share', 'Share the base\'s'),
                           ('wav', 'Import WAV')], 'own')
        wav_row(m, 'music_wav')
        k = ttk.LabelFrame(left, text='Kirby\'s copy of the clone')
        k.pack(fill='x', pady=3)
        self.x_kirby = tk.BooleanVar(value=True)
        ttk.Checkbutton(k, text='Kirby copies the clone (its base\'s copy ability)', variable=self.x_kirby).pack(anchor='w')
        radio(k, 'kirby_hat', [('own', 'Own hat + copy motions (copies of the base\'s)'), ('share', 'The base\'s')], 'own')
        self.x_kirby_scripts = tk.BooleanVar(value=True)
        ttk.Checkbutton(k, text='Own copy scripts (his copy plays the clone\'s effects / sounds; names for Sm4shCommand)',
                        variable=self.x_kirby_scripts).pack(anchor='w')
        hf = ttk.Frame(k)
        hf.pack(fill='x')
        self.x['kirby_hat_dir'] = tk.StringVar()
        ttk.Label(hf, text='Import hat model folder:').pack(side='left')
        ttk.Entry(hf, textvariable=self.x['kirby_hat_dir'], width=28).pack(side='left')
        ttk.Button(hf, text='Folder...', command=lambda: self.x['kirby_hat_dir'].set(
            filedialog.askdirectory() or self.x['kirby_hat_dir'].get())).pack(side='left')
        ttk.Button(hf, text='Show hat', command=self._show_hat).pack(side='left')
        self.x_hat_info = ttk.Label(k, text='', wraplength=520)
        self.x_hat_info.pack(anchor='w')
        lg = ttk.LabelFrame(left, text='Names in every language (empty: the title / title line above)')
        lg.pack(fill='x', pady=3)
        self.lang_tree = ttk.Treeview(lg, columns=('title', 'subtitle'), height=5)
        self.lang_tree.heading('#0', text='language')
        self.lang_tree.heading('title', text='title')
        self.lang_tree.heading('subtitle', text='title line (Boxing Ring)')
        self.lang_tree.column('#0', width=90)
        self.lang_tree.pack(fill='x')
        ef = ttk.Frame(lg)
        ef.pack(fill='x')
        self.x['lang_title'] = tk.StringVar()
        self.x['lang_sub'] = tk.StringVar()
        ttk.Entry(ef, textvariable=self.x['lang_title'], width=22).pack(side='left')
        ttk.Entry(ef, textvariable=self.x['lang_sub'], width=22).pack(side='left')
        ttk.Button(ef, text='Set for the selected language', command=self._set_lang).pack(side='left')
        self.lang_over = {}
        right = ttk.LabelFrame(t, text='Name plates (chrn_*): the game\'s style; preview of the plate')
        right.pack(side='left', fill='both', expand=True, padx=6, pady=4)
        pf = ttk.Frame(right)
        pf.pack(fill='x')
        ttk.Label(pf, text='Plate text (empty: the title; a line break: \\n):').grid(row=0, column=0, sticky='w')
        self.x['plate'] = tk.StringVar()
        ttk.Entry(pf, textvariable=self.x['plate'], width=30).grid(row=0, column=1)
        ttk.Label(pf, text='Lines:').grid(row=0, column=2)
        self.x['plate_lines'] = tk.StringVar(value='auto')
        ttk.Combobox(pf, textvariable=self.x['plate_lines'], values=['auto', '1', '2'], width=5,
                     state='readonly').grid(row=0, column=3)
        self.font_vars = {}
        for i, (tt, label) in enumerate((('plate', 'Font: name plates'), ('title', 'Font: titles'),
                                         ('other', 'Font: other text images'))):
            ttk.Label(pf, text=label).grid(row=1 + i, column=0, sticky='w')
            v = tk.StringVar(value='bundled')
            self.font_vars[tt] = v
            ttk.Combobox(pf, textvariable=v, values=['bundled', 'mincho', 'gothic', 'game'], width=28).grid(
                row=1 + i, column=1, sticky='w')
            ttk.Button(pf, text='Choose font file...', command=lambda v=v: v.set(filedialog.askopenfilename(
                filetypes=[('fonts', '*.ttf *.otf *.ttc'), ('all', '*.*')]) or v.get())).grid(row=1 + i, column=2,
                                                                                          columnspan=2)
            v.trace_add('write', lambda *_: self._schedule_plate())
        self.x['plate'].trace_add('write', lambda *_: self._schedule_plate())
        self.x['plate_lines'].trace_add('write', lambda *_: self._schedule_plate())
        self.plate_label = tk.Label(right, background='#404040')
        self.plate_label.pack(fill='both', expand=True)
        self.plate_info = ttk.Label(right, text='')
        self.plate_info.pack(fill='x')

    def _schedule_plate(self):
        if getattr(self, '_pp', None):
            self.root.after_cancel(self._pp)
        self._pp = self.root.after(300, self.plate_preview)

    def _font_choice(self, tt):
        v = self.font_vars[tt].get().strip()
        return None if v in ('', 'bundled') else v

    def plate_preview(self):
        from sm4shclonetool import plates as PL
        try:
            text = self.x['plate'].get().replace('\\n', '\n') or self.fv['title'].get() or self.fv['name'].get() \
                or 'Clone'
            lines = None if self.x['plate_lines'].get() == 'auto' else int(self.x['plate_lines'].get())
            dirs = [self.vars['data'].get()] if self.vars['data'].get() else []
            font = PL.resolve_font(self._font_choice('plate'), 'plate', dirs)
            from PIL import Image
            pics = []
            for st in ('chrn_40', 'chrn_11', 'chrn_12'):
                style = None
                base = self.fv['source'].get()
                if self.session and base:
                    ui = next((f['ui_name'] for f in R.base_choices(self.session.param_dirs(), self.session.reg)
                               if f['name'] == base), None)
                    q = T.find_icon(self.session.ui_dirs(), [st], ui) if ui else None
                    img = T.decode(q) if q else None
                    style = PL.plate_style(img) if img is not None else None
                pics.append(PL.render(text, st, font, None, style, lines)[0])
            w = max(p.size[0] for p in pics)
            out = Image.new('RGBA', (w, sum(p.size[1] + 6 for p in pics)), (64, 64, 64, 255))
            y = 0
            for p in pics:
                out.paste(p, (0, y), p)
                y += p.size[1] + 6
            self.plate_img = photo(out, (760, 600))
            self.plate_label.configure(image=self.plate_img)
            self.plate_info.configure(text='%s; font %s' % (' / '.join(PL.split_lines(text, lines)),
                                                            os.path.basename(font or '?')))
        except Exception as e:
            self.plate_info.configure(text='plate preview: %s' % e)

    def _preview_sound(self, key):
        from sm4shclonetool import audio as AU
        p = self.x[key].get()
        if p and os.path.exists(p):
            AU.play(p)
            return
        if key == 'call_wav' and self.session:
            from sm4shclonetool import narration as N
            base = self.fv['source'].get()
            rec = next((f for f in R.base_choices(self.session.param_dirs(), self.session.reg) if f['name'] == base),
                       None)
            if rec:
                tones = N.call_tones({'ui_id': rec['id'], 'base_ui_id': rec['id']}, self.session.data,
                                     self.session.pkg_data)
                if tones:
                    AU.play(tones[0][1])
                    return
        self.say('no sound to preview (choose a WAV, or the data folder has no narration bank for the base)')

    def _show_hat(self):
        d = self.x['kirby_hat_dir'].get()
        if d and os.path.isdir(d):
            fs = [os.path.relpath(os.path.join(r, f), d) for r, _ds, fl in os.walk(d) for f in fl]
            self.x_hat_info.configure(text='hat folder: %d files: %s' % (len(fs), ', '.join(fs[:8])))
            return
        base = self.fv['source'].get()
        if not (self.session and base and self.session.exe):
            self.x_hat_info.configure(text='pick a base fighter (and the executable) first')
            return
        from sm4shclonetool.rpx import Rpx
        from sm4shclonetool import fighter as F
        x = Rpx(self.session.exe)
        try:
            bk = R.KINDS.index(next(f['base'] for f in self.session.reg['fighters'] if f['name'] == base)
                               if any(f['name'] == base for f in self.session.reg['fighters']) else base)
        except ValueError:
            return
        hat = F._rstr(x.r32, x.r32(F.KIRBY_HAT + 4 * bk))
        body = F._rstr(x.r32, x.r32(F.KIRBY_BODY + 4 * bk))
        d = os.path.join(self.session.data, 'fighter', 'kirby')
        self.x_hat_info.configure(text='the base\'s copy: hat fighter/kirby/model/%s/ (%s), motions motion/%sbody/ (%s)'
                                  % (hat, 'in your data' if hat and os.path.isdir(os.path.join(d, 'model', hat))
                                     else 'not in your data', body,
                                     'in your data' if body and os.path.isdir(os.path.join(d, 'motion', body + 'body'))
                                     else 'not in your data'))

    def _fill_languages(self):
        from sm4shclonetool import languages as L
        self.lang_tree.delete(*self.lang_tree.get_children())
        if not self.session:
            return
        for key, _p in L.languages(self.session.data):
            o = self.lang_over.get(key, {})
            self.lang_tree.insert('', 'end', iid=key, text=key, values=(o.get('title', ''), o.get('subtitle', '')))

    def _set_lang(self):
        sel = self.lang_tree.selection()
        for key in sel:
            o = {}
            if self.x['lang_title'].get().strip():
                o['title'] = self.x['lang_title'].get().strip()
            if self.x['lang_sub'].get().strip():
                o['subtitle'] = self.x['lang_sub'].get().strip()
            self.lang_over[key] = o
        self._fill_languages()

    def extras_opts(self):
        o = {'call': self.x['call'].get(), 'music': self.x['music'].get(), 'kirby': self.x_kirby.get(),
             'kirby_hat_mode': self.x['kirby_hat'].get(), 'kirby_scripts': self.x_kirby_scripts.get()}
        for k in ('call', 'music'):
            if o[k] == 'wav':
                if self.x[k + '_wav'].get():
                    o[k + '_wav'] = self.x[k + '_wav'].get()
                else:
                    o[k] = 'own'
        if self.x['kirby_hat_dir'].get():
            o['kirby_hat_dir'] = self.x['kirby_hat_dir'].get()
        if self.x['plate'].get():
            o['plate_text'] = self.x['plate'].get().replace('\\n', '\n')
        if self.x['plate_lines'].get() != 'auto':
            o['plate_lines'] = int(self.x['plate_lines'].get())
        fonts = {tt: self._font_choice(tt) for tt in self.font_vars if self._font_choice(tt)}
        if fonts:
            o['fonts'] = fonts
        titles = {k: v for k, v in self.lang_over.items() if v and k != 'main'}
        if titles:
            o['titles'] = titles
        return o

    def _voices_tab(self):
        t = self.vtab
        top = ttk.Frame(t)
        top.pack(fill='x', padx=6, pady=4)
        ttk.Label(top, text='Clone (built in this project):').pack(side='left')
        self.v_clone = ttk.Combobox(top, width=20, state='readonly')
        self.v_clone.pack(side='left')
        self.v_clone.bind('<<ComboboxSelected>>', lambda e: self._fill_voices())
        ttk.Button(top, text='Refresh', command=self._fill_voices).pack(side='left', padx=4)
        ttk.Button(top, text='Preview', command=self._voice_play).pack(side='left')
        ttk.Button(top, text='Replace with WAV...', command=self._voice_replace).pack(side='left', padx=4)
        ttk.Button(top, text='Import a folder of WAVs (by tone name)...', command=self._voice_folder).pack(side='left')
        ttk.Label(t, text='Every line of the clone\'s own banks (voice, sounds, cheer, Kirby\'s copy voices). A line the '
                  'game plays from code by the base\'s id (KO screams, damage, MSC) plays this same tone: the clone\'s '
                  'banks answer for the base\'s ids. Replacing changes only the clone\'s package files.',
                  wraplength=1300).pack(fill='x', padx=6)
        self.v_tree = ttk.Treeview(t, columns=('name', 'bank', 'secs'), height=28)
        for c, w, h in (('#0', 110, 'category'), ('name', 420, 'tone'), ('bank', 360, 'bank:tone'), ('secs', 70, 's')):
            self.v_tree.heading(c, text=h)
            self.v_tree.column(c, width=w)
        self.v_tree.pack(fill='both', expand=True, padx=6, pady=4)
        self.v_lines = []

    def _voice_rec(self):
        name = self.v_clone.get()
        return next((f for f in (self.session.reg['fighters'] if self.session else []) if f['name'] == name), None)

    def _fill_voices(self):
        from sm4shclonetool import voices as V
        if self.session:
            self.v_clone.configure(values=[f['name'] for f in self.session.reg['fighters']])
        rec = self._voice_rec()
        self.v_tree.delete(*self.v_tree.get_children())
        if not rec:
            return
        self.v_lines = sorted(V.lines(rec, self.session.pkg_data), key=lambda x: (x['category'], x['name']))
        for i, x in enumerate(self.v_lines):
            self.v_tree.insert('', 'end', iid=str(i), text=x['category'],
                               values=(x['name'], '%s:%d' % (x['file'], x['tone']), '%.2f' % x['seconds']))

    def _voice_sel(self):
        sel = self.v_tree.selection()
        return [self.v_lines[int(i)] for i in sel] if sel else []

    def _voice_play(self):
        from sm4shclonetool import audio as AU
        from sm4shclonetool import voices as V
        for x in self._voice_sel()[:1]:
            AU.play(V.tone_data(self._voice_rec(), self.session.pkg_data, x['file'], x['tone']))

    def _voice_replace(self):
        from sm4shclonetool import voices as V
        sel = self._voice_sel()
        if not sel:
            return
        p = filedialog.askopenfilename(filetypes=[('WAV', '*.wav'), ('all', '*.*')])
        if p:
            for x in sel:
                V.replace(self._voice_rec(), self.session.pkg_data, x['file'], x['tone'], p)
                self.say('voice %s replaced with %s' % (x['name'], os.path.basename(p)))
            self._fill_voices()

    def _voice_folder(self):
        from sm4shclonetool import voices as V
        rec = self._voice_rec()
        d = filedialog.askdirectory()
        if rec and d:
            for w, f, n in V.import_folder(rec, self.session.pkg_data, d):
                self.say('voice %s (%s) <- %s' % (n, f, w))
            self._fill_voices()

    # ------------------------------------------------------------ (2.0) the importer
    def _import_tab(self):
        t = self.itab
        top = ttk.Frame(t)
        top.pack(fill='x', padx=6, pady=4)
        ttk.Label(top, text='Fighter to import into (a vanilla fighter or a clone of this project):').pack(side='left')
        self.i_target = ttk.Combobox(top, width=20)
        self.i_target.pack(side='left', padx=4)
        self.i_target.bind('<<ComboboxSelected>>', lambda e: self._fill_imported())
        ttk.Label(t, text='Everything goes into the package (the data folder is never written) and the executable patch '
                  'is rebuilt with it (imported motions and articles need it). Add items, then Check / Build below; the '
                  'new motion kinds, effect ids, sound ids and article ids are printed in the log and README.txt. '
                  'Sm4shCommand: Sm4shCommand_names.txt and Sm4shCommand/Aliases/sounds/ in the output folder.',
                  wraplength=1400).pack(fill='x', padx=6)
        body = ttk.Frame(t)
        body.pack(fill='both', expand=True, padx=6)
        left = ttk.Frame(body)
        left.pack(side='left', fill='y')
        self.iv = {k: tk.StringVar() for k in ('m_name', 'm_omo', 'm_copy', 'm_part', 'm_part_omo', 'm_take', 'm_frames',
                                                'm_scale', 'e_source', 'e_efc',
                                                'e_name', 's_file', 's_name', 's_alias', 's_volume', 's_bank', 'a_name',
                                                'a_source_owner', 'a_source', 'a_max')}
        self.iv['s_bank'].set('se')
        self.iv['a_max'].set('1')
        self.iv['s_volume'].set('0')
        self.i_loop, self.i_sloop = tk.BooleanVar(value=False), tk.BooleanVar(value=False)

        def row(parent, label, key, browse=None, width=30):
            r = ttk.Frame(parent)
            r.pack(fill='x', pady=1)
            ttk.Label(r, text=label, width=22).pack(side='left')
            ttk.Entry(r, textvariable=self.iv[key], width=width).pack(side='left')
            if browse:
                ttk.Button(r, text='...', width=3, command=lambda: self._i_browse(key, browse)).pack(side='left')
        m = ttk.LabelFrame(left, text='Animation: a new motion kind (.omo, FBX or COLLADA .dae)')
        m.pack(fill='x', pady=3)
        row(m, 'Name (its script name)', 'm_name')
        row(m, 'Animation (.omo/.fbx/.dae)', 'm_omo', ANIM_TYPES)
        row(m, 'Copy scripts from', 'm_copy')
        ttk.Checkbutton(m, text='Loops (vl group 1 byte 1 = 6)', variable=self.i_loop).pack(anchor='w')
        row(m, 'Part (lhand, rhand ...)', 'm_part', width=12)
        row(m, 'Part animation', 'm_part_omo', ANIM_TYPES)
        r = ttk.Frame(m)
        r.pack(fill='x', pady=1)
        ttk.Label(r, text='FBX / .dae: take', width=22).pack(side='left')
        ttk.Entry(r, textvariable=self.iv['m_take'], width=12).pack(side='left')
        ttk.Label(r, text=' frames').pack(side='left')
        ttk.Entry(r, textvariable=self.iv['m_frames'], width=8).pack(side='left')
        ttk.Label(r, text=' scale').pack(side='left')
        ttk.Entry(r, textvariable=self.iv['m_scale'], width=6).pack(side='left')
        b = ttk.Frame(m)
        b.pack(fill='x')
        ttk.Button(b, text='Add motion', command=self._i_add_motion).pack(side='right')
        ttk.Button(b, text='Check file', command=self._i_check_anim).pack(side='right', padx=4)
        e = ttk.LabelFrame(left, text='Effects: emitter sets from another bank')
        e.pack(fill='x', pady=3)
        r = ttk.Frame(e)
        r.pack(fill='x')
        ttk.Label(r, text='Source fighter', width=22).pack(side='left')
        self.i_esrc = ttk.Combobox(r, textvariable=self.iv['e_source'], width=20)
        self.i_esrc.pack(side='left')
        ttk.Button(r, text='List', command=self._i_list_effects).pack(side='left')
        row(e, 'or a .efc file', 'e_efc', [('EFC', '*.efc')])
        row(e, 'New set name (optional)', 'e_name')
        self.i_elist = tk.Listbox(e, height=6, width=60, selectmode='extended')
        self.i_elist.pack(fill='x')
        ttk.Button(e, text='Add selected effects', command=self._i_add_effects).pack(anchor='e')
        so = ttk.LabelFrame(left, text='Sounds: WAV / IDSP as new tones (Sm4shCommand\'s Sound Adder rules)')
        so.pack(fill='x', pady=3)
        row(so, 'File (WAV / IDSP)', 's_file', [('WAV / IDSP', '*.wav *.idsp'), ('all', '*.*')])
        row(so, 'Bank (se / vc / a file)', 's_bank', width=12)
        row(so, 'Tone name (optional)', 's_name')
        row(so, 'Alias (Sm4shCommand)', 's_alias')
        row(so, 'Volume (dB)', 's_volume', width=8)
        ttk.Checkbutton(so, text='Loops', variable=self.i_sloop).pack(anchor='w')
        ttk.Button(so, text='Add sound', command=self._i_add_sound).pack(anchor='e')
        right = ttk.Frame(body)
        right.pack(side='left', fill='both', expand=True, padx=8)
        a = ttk.LabelFrame(right, text='Article: a copy of any fighter\'s article, its own weapon kind')
        a.pack(fill='x', pady=3)
        row(a, 'New article name', 'a_name')
        r = ttk.Frame(a)
        r.pack(fill='x')
        ttk.Label(r, text='Copy of: fighter', width=22).pack(side='left')
        self.i_asrc = ttk.Combobox(r, textvariable=self.iv['a_source_owner'], width=16)
        self.i_asrc.pack(side='left')
        self.i_asrc.bind('<<ComboboxSelected>>', lambda e: self._i_articles())
        self.i_aart = ttk.Combobox(r, textvariable=self.iv['a_source'], width=16)
        self.i_aart.pack(side='left')
        row(a, 'Max instances', 'a_max', width=6)
        ttk.Button(a, text='Add article', command=self._i_add_article).pack(anchor='e')
        ttk.Label(right, text='To import (built with Check / Build below):').pack(anchor='w')
        self.i_pending = tk.Listbox(right, height=7)
        self.i_pending.pack(fill='x')
        ttk.Button(right, text='Remove selected', command=self._i_remove).pack(anchor='w')
        ttk.Label(right, text='Imported into this fighter so far (the registry):').pack(anchor='w', pady=(8, 0))
        self.i_done = ttk.Treeview(right, columns=('name', 'id'), height=18)
        for c, w, h in (('#0', 90, 'what'), ('name', 380, 'name'), ('id', 260, 'id')):
            self.i_done.heading(c, text=h)
            self.i_done.column(c, width=w)
        self.i_done.pack(fill='both', expand=True)

    def _i_browse(self, key, types, initialdir=None):
        p = filedialog.askopenfilename(filetypes=types, **({'initialdir': initialdir} if initialdir else {}))
        if p:
            self.iv[key].set(p)

    def _i_motion_opts(self, it):
        v = self.iv
        for k in ('take', 'frames'):
            if v['m_' + k].get().strip():
                it[k] = v['m_' + k].get().strip()
        if v['m_scale'].get().strip():
            try:
                it['scale'] = float(v['m_scale'].get())
            except ValueError:
                messagebox.showinfo(TITLE, 'Scale: a number (blank: fitted from the rest pose).')
                return None
        return it

    def _i_check_anim(self):
        """(2.1) what the conversion of the chosen FBX / COLLADA file finds for the fighter (its convention, frames,
        bones and parts), without building"""
        from sm4shclonetool import importer as I
        path = self.iv['m_omo'].get()
        if not self.session or not path:
            return messagebox.showinfo(TITLE, 'Choose the folders, a fighter and an animation file first.')
        it = self._i_motion_opts({'what': 'motion', 'name': 'Check', 'omo': path, 'parts': {}})
        if it is None:
            return
        if self.iv['m_part'].get() and self.iv['m_part_omo'].get():
            it['parts'][self.iv['m_part'].get()] = self.iv['m_part_omo'].get()
        try:
            tgt = I.Target(self.session.reg, self.i_target.get(), self.session.pkg_data, self.session.data)
            _m, parts, notes = I.motion_data(tgt, it)
            text = '\n\n'.join(notes) or '%s: an .omo, imported as it is' % os.path.basename(path)
        except Exception as e:                  # noqa: BLE001
            text = 'refused: %s' % e
        self.say('animation check: ' + text)
        messagebox.showinfo(TITLE, text[:3000])

    def _i_targets(self):
        if not self.session:
            return
        names = [f['name'] for f in self.session.reg['fighters']] + [n for n in R.KINDS[3:0x3A]]
        self.i_target.configure(values=names)
        self.i_esrc.configure(values=names)
        self.i_asrc.configure(values=names)
        if not self.i_target.get() and names:
            self.i_target.set(names[0])
        self._fill_imported()

    def _i_articles(self):
        if self.session:
            self.i_aart.configure(values=self.session.articles(self.iv['a_source_owner'].get()))

    def _i_push(self, item, text):
        item['target'] = item.get('target') or self.i_target.get()
        self.pending_i.append(item)
        self.i_pending.insert('end', '%s -> %s: %s' % (item['what'], item['target'], text))

    def _i_add_motion(self):
        v = self.iv
        if not v['m_name'].get() or not v['m_omo'].get():
            return messagebox.showinfo(TITLE, 'A motion needs a name and an animation file (.omo, .fbx or .dae).')
        it = {'what': 'motion', 'name': v['m_name'].get(), 'omo': v['m_omo'].get(), 'loop': self.i_loop.get() or None,
              'parts': {}}
        if self._i_motion_opts(it) is None:
            return
        c = v['m_copy'].get().strip()
        if c:
            it['copy'] = int(c, 0) if c[:1].isdigit() else c
        if v['m_part'].get() and v['m_part_omo'].get():
            it['parts'][v['m_part'].get()] = v['m_part_omo'].get()
        self._i_push(it, '%s (%s)' % (it['name'], os.path.basename(it['omo'])))

    def _i_list_effects(self):
        from sm4shclonetool import importer as I
        self.i_elist.delete(0, 'end')
        self.i_effects = []
        try:
            item = {'efc': self.iv['e_efc'].get()} if self.iv['e_efc'].get() else {'source': self.iv['e_source'].get()}
            efc, ptcl = I.effect_source(item, self.session.pkg_data, self.session.data)
            for i, st, model, fl in I.list_effects(efc, ptcl):
                self.i_effects.append((efc, ptcl, i))
                self.i_elist.insert('end', '%3d  %s%s' % (i, st or '-', ('  (model %s)' % model) if model else ''))
        except Exception as e:
            self.say('effects: %s' % e)

    def _i_add_effects(self):
        for i in self.i_elist.curselection():
            efc, ptcl, entry = self.i_effects[i]
            it = {'what': 'effect', 'efc': efc, 'ptcl': ptcl, 'entry': entry}
            if self.iv['e_name'].get() and len(self.i_elist.curselection()) == 1:
                it['name'] = self.iv['e_name'].get()
            self._i_push(it, 'entry %d of %s' % (entry, os.path.basename(efc)))

    def _i_add_sound(self):
        v = self.iv
        if not v['s_file'].get():
            return
        it = {'what': 'sound', 'file': v['s_file'].get(), 'bank': v['s_bank'].get() or 'se', 'loop': self.i_sloop.get()}
        for k in ('name', 'alias'):
            if v['s_' + k].get():
                it[k] = v['s_' + k].get()
        try:
            it['volume'] = float(v['s_volume'].get() or 0)
        except ValueError:
            pass
        self._i_push(it, os.path.basename(it['file']))

    def _i_add_article(self):
        v = self.iv
        if not (v['a_name'].get() and v['a_source_owner'].get() and v['a_source'].get()):
            return messagebox.showinfo(TITLE, 'An article needs a name and the article it copies.')
        it = {'what': 'article', 'owner': self.i_target.get(), 'name': v['a_name'].get(),
              'source_owner': v['a_source_owner'].get(), 'source': v['a_source'].get(),
              'max': int(v['a_max'].get() or 1)}
        self._i_push(it, '%s (a copy of %s/%s)' % (it['name'], it['source_owner'], it['source']))

    def _i_remove(self):
        for i in reversed(self.i_pending.curselection()):
            self.i_pending.delete(i)
            del self.pending_i[i]

    def _fill_imported(self):
        self.i_done.delete(*self.i_done.get_children())
        if not self.session:
            return
        t = self.i_target.get()
        imp = self.session.reg.get('imports') or {}
        for r in (imp.get('motions') or {}).get(t, []):
            self.i_done.insert('', 'end', text='motion', values=(r['name'], 'motion kind 0x%X (%d)' % (r['index'], r['index'])))
        for r in (imp.get('effects') or {}).get(t, []):
            self.i_done.insert('', 'end', text='effect', values=(r['name'], 'effect id 0x%08X' % r['id']))
        for r in (imp.get('sounds') or {}).get(t, []):
            self.i_done.insert('', 'end', text='sound', values=(r['name'], 'sound id 0x%08X' % r['id']))
        for a in imp.get('articles') or []:
            if a['owner'] == t:
                self.i_done.insert('', 'end', text='article', values=(
                    '%s (%s/%s)' % (a['name'], a['source_owner'], a['source']), 'article id %s' % a.get('article_id')))

    def _stage_tab(self):
        t = self.stab
        lf, self.s_grid = self._roster_panel(t, 'Base stage (click one)')
        lf.pack(side='left', fill='y', padx=4, pady=4)
        mid = ttk.Frame(t)
        mid.pack(side='left', fill='y', padx=4)
        form = ttk.LabelFrame(mid, text='Stage clone')
        form.pack(fill='x')
        self.sv = {}
        for i, (k, label) in enumerate([('source', 'Base stage'), ('name', 'Folder name (e.g. CloneField)'),
                                        ('title', 'Title (shown name)'), ('series', 'Series line'),
                                        ('page', 'Stage select page (1 / 2)'), ('cosmetic', 'Cosmetic id (auto)')]):
            ttk.Label(form, text=label).grid(row=i, column=0, sticky='w', padx=3, pady=1)
            v = tk.StringVar(value='1' if k == 'page' else '')
            self.sv[k] = v
            ttk.Entry(form, textvariable=v, width=26).grid(row=i, column=1, padx=3, pady=1)
            v.trace_add('write', lambda *_: self._schedule_preview())
        self.s_random = tk.BooleanVar(value=True)
        ttk.Checkbutton(form, text='In the random stage select', variable=self.s_random).grid(row=6, column=0,
                                                                                         columnspan=2, sticky='w')
        pf = ttk.LabelFrame(mid, text='Stage icons (default: the base\'s, new texture ids)')
        pf.pack(fill='x', pady=4)
        self.i_set = ttk.Combobox(pf, values=['stage_00', 'stage_10', 'stage_11', 'stage_12', 'stage_13', 'stage_30',
                                              'stage_31', 'stage_32', 'stage_40', 'stage_41'], width=10, state='readonly')
        self.i_set.set('stage_10')
        self.i_set.grid(row=0, column=0)
        ttk.Button(pf, text='Import PNG...', command=self._import_icon).grid(row=0, column=1)
        self.i_list = tk.Listbox(pf, height=4, width=46)
        self.i_list.grid(row=1, column=0, columnspan=3)
        bf = ttk.Frame(mid)
        bf.pack(fill='x', pady=4)
        ttk.Button(bf, text='Add to plan', command=self._add_stage).pack(side='left')
        right = ttk.LabelFrame(t, text='Stage select preview (the clone highlighted)')
        right.pack(side='left', fill='both', expand=True, padx=4, pady=4)
        self.sss_label = tk.Label(right, background='#203028')
        self.sss_label.pack(fill='both', expand=True)

    def _bottom(self):
        self.limits_label = ttk.Label(self.root, text='', foreground='#205080')
        self.limits_label.pack(fill='x', padx=8)
        f = ttk.Frame(self.root)
        f.pack(fill='both', padx=6, pady=4)
        left = ttk.Frame(f)
        left.pack(side='left', fill='y')
        ttk.Label(left, text='Plan (built together):').pack(anchor='w')
        self.plan_list = tk.Listbox(left, height=4, width=48)
        self.plan_list.pack()
        btn = ttk.Frame(left)
        btn.pack(fill='x', pady=4)
        ttk.Button(btn, text='Check', command=self.check).pack(side='left')
        ttk.Button(btn, text='Build', command=self.build).pack(side='left', padx=4)
        ttk.Button(btn, text='Open output', command=self.open_output).pack(side='left')
        ttk.Button(btn, text='Repair package', command=self.repair).pack(side='left', padx=4)
        self.log = tk.Text(f, height=8, wrap='word', background='#10141c', foreground='#d8e0f0')
        self.log.pack(side='left', fill='both', expand=True, padx=6)

    # ------------------------------------------------------------ (2.2) master executable and patch packs
    def _master_tab(self):
        t = self.mtab
        st = load_settings()
        self.mv = {k: tk.StringVar(value=st.get('master_' + k, '')) for k in ('exe', 'patch', 'vanilla', 'title',
                                                                             'creator')}
        top = ttk.LabelFrame(t, text='Master scan: what an executable already uses (read only)')
        top.pack(fill='x', padx=6, pady=4)
        rows = [('exe', 'Master cross_f.rpx (any: vanilla, this tool\'s, another tool\'s)', 'file'),
                ('patch', 'Applied over it (optional): an Aroma .patch, an SD folder or a Cemu pack folder', 'any'),
                ('vanilla', 'The game\'s v288 cross_f.rpx (needed for another tool\'s executable)', 'file')]
        for i, (k, label, kind) in enumerate(rows):
            ttk.Label(top, text=label).grid(row=i, column=0, sticky='w', padx=4)
            ttk.Entry(top, textvariable=self.mv[k], width=70).grid(row=i, column=1, sticky='we', padx=4)
            ttk.Button(top, text='Browse...', command=lambda k=k, kind=kind: self._m_browse(k, kind)).grid(
                row=i, column=2)
            if kind == 'any':
                ttk.Button(top, text='Folder...', command=lambda k=k: self._m_browse(k, 'dir')).grid(row=i, column=3)
        b = ttk.Frame(top)
        b.grid(row=3, column=0, columnspan=4, sticky='w', pady=4)
        ttk.Button(b, text='Scan', command=self.master_scan).pack(side='left', padx=4)
        ttk.Button(b, text='Use the Executable field', command=lambda: self.mv['exe'].set(self.vars['exe'].get())
                   ).pack(side='left', padx=4)
        self.m_summary = ttk.Label(b, text='', foreground='#205080')
        self.m_summary.pack(side='left', padx=8)
        top.columnconfigure(1, weight=1)
        mid = ttk.Frame(t)
        mid.pack(fill='both', expand=True, padx=6)
        ex = ttk.LabelFrame(mid, text='Export this project as a patch pack (.s4pack)')
        ex.pack(side='left', fill='y', padx=(0, 6), pady=4)
        for i, (k, label) in enumerate((('title', 'Title'), ('creator', 'Creator'))):
            ttk.Label(ex, text=label).grid(row=i, column=0, sticky='w', padx=4)
            ttk.Entry(ex, textvariable=self.mv[k], width=28).grid(row=i, column=1, sticky='we', padx=4)
        ttk.Button(ex, text='Export pack...', command=self.export_pack).grid(row=2, column=0, columnspan=2, pady=6)
        ttk.Label(ex, text='Its clones, imports, own files and your\nedits to the shared files; another project\n'
                  'merges it with its ids moved to the next\nfree ones.', foreground='#405060').grid(
            row=3, column=0, columnspan=2, padx=4)
        mg = ttk.LabelFrame(mid, text='Merge patch packs into this project (highest priority first; the project\'s own '
                            'clones keep their ids)')
        mg.pack(side='left', fill='both', expand=True, pady=4)
        self.m_packs = tk.Listbox(mg, height=6, width=70)
        self.m_packs.pack(side='left', fill='both', expand=True, padx=4, pady=4)
        for p in st.get('master_packs', []):
            self.m_packs.insert('end', p)
        bb = ttk.Frame(mg)
        bb.pack(side='left', fill='y', padx=4)
        for label, cmd in (('Add pack...', self._m_add), ('Up', lambda: self._m_move(-1)), ('Down', lambda: self._m_move(1)),
                           ('Remove', self._m_remove), ('Check merge', self.merge_check), ('Merge', self.merge_packs)):
            ttk.Button(bb, text=label, command=cmd).pack(fill='x', pady=1)
        self.m_prefer = tk.BooleanVar(value=False)
        ttk.Checkbutton(bb, text='Higher pack wins\non an edit clash', variable=self.m_prefer).pack(anchor='w')
        self.m_text = tk.Text(t, height=18, wrap='none', background='#10141c', foreground='#d8e0f0')
        self.m_text.pack(fill='both', expand=True, padx=6, pady=4)

    def _m_save(self):
        st = load_settings()
        for k, v in self.mv.items():
            st['master_' + k] = v.get()
        st['master_packs'] = list(self.m_packs.get(0, 'end'))
        save_settings(st)

    def _m_browse(self, k, kind):
        if kind == 'dir':
            p = filedialog.askdirectory()
        else:
            p = filedialog.askopenfilename(filetypes=[('cross_f.rpx', '*.rpx'), ('Aroma patch', '*.patch'),
                                                      ('all', '*.*')])
        if p:
            self.mv[k].set(p)
            self._m_save()

    def _m_add(self):
        for p in filedialog.askopenfilenames(filetypes=[('patch pack', '*.s4pack'), ('all', '*.*')]) or ():
            self.m_packs.insert('end', p)
        self._m_save()

    def _m_move(self, d):
        sel = self.m_packs.curselection()
        if not sel:
            return
        i = sel[0]
        j = i + d
        if not 0 <= j < self.m_packs.size():
            return
        v = self.m_packs.get(i)
        self.m_packs.delete(i)
        self.m_packs.insert(j, v)
        self.m_packs.selection_set(j)
        self._m_save()

    def _m_remove(self):
        for i in reversed(self.m_packs.curselection()):
            self.m_packs.delete(i)
        self._m_save()

    def _m_show(self, text):
        def put():
            self.m_text.delete('1.0', 'end')
            self.m_text.insert('end', text)
        self.root.after(0, put)

    def master_scan(self, wait=False):
        from sm4shclonetool import masterscan as MS
        self._m_save()
        exe = self.mv['exe'].get() or self.vars['exe'].get()
        if not exe:
            self.say('Master scan: choose the master cross_f.rpx')
            return
        patches = [self.mv['patch'].get()] if self.mv['patch'].get() else []

        def run():
            try:
                rep = MS.scan(exe, patches, self.mv['vanilla'].get() or None)
                self.m_report = rep
                self._m_show(MS.text(rep))
                self.root.after(0, lambda: self.m_summary.config(text=MS.summary(rep)))
                self.say('=== Master scan: %s' % MS.summary(rep))
            except Exception as e:
                self.say('MASTER SCAN FAILED: %s' % e)
                self._m_show('Master scan failed: %s' % e)
        if wait:
            run()
        else:
            threading.Thread(target=run, daemon=True).start()

    def export_pack(self):
        from sm4shclonetool import pack as PK
        if not self.session:
            return
        p = filedialog.asksaveasfilename(defaultextension=PK.EXT, filetypes=[('patch pack', '*' + PK.EXT)],
                                         initialfile=(self.mv['title'].get() or os.path.basename(self.session.out) or
                                                      'pack') + PK.EXT)
        if not p:
            return
        self._m_save()

        def run():
            try:
                meta = PK.export(self.session, p, self.mv['title'].get() or None, self.mv['creator'].get() or None,
                                 self.say)
                self._m_show(PK.text(meta))
                self.say('=== Pack written: %s' % p)
            except Exception as e:
                self.say('EXPORT FAILED: %s' % e)
        threading.Thread(target=run, daemon=True).start()

    def merge_check(self):
        from sm4shclonetool import merge as MG
        from sm4shclonetool import pack as PK
        if not self.session:
            return
        packs = list(self.m_packs.get(0, 'end'))
        try:
            metas = [PK.read(p) for p in packs]
            _reg, _imp, plans, errors, notes = MG.plan(self.session, metas)
        except Exception as e:
            self._m_show('Check merge: %s' % e)
            return
        lines = ['Merge plan (the project\'s %d fighter / %d stage clone(s) first):' % (
            len(self.session.reg['fighters']), len(self.session.reg['stages']))]
        for p in plans:
            lines.append('  %s: kinds %s; character ids %s; cosmetic ids %s' % (
                p['name'], ', '.join('0x%X -> 0x%X' % kv for kv in p['maps']['kind'].items()) or '-',
                ', '.join('%d -> %d' % kv for kv in p['maps']['ui_id'].items()) or '-',
                ', '.join('0x%X -> 0x%X' % kv for kv in p['maps']['cosmetic'].items()) or '-'))
        lines += ['note: ' + n for n in notes] + ['ERROR: ' + e for e in errors]
        lines.append('ready to merge' if not errors else 'refused: fix the errors above')
        self._m_show('\n'.join(lines) + '\n')

    def merge_packs(self):
        from sm4shclonetool import merge as MG
        if not self.session:
            return
        packs = list(self.m_packs.get(0, 'end'))
        if not packs:
            self.say('Merge: add a pack first')
            return
        if not messagebox.askyesno('Merge packs', 'Merge %d pack(s) into %s?\n\nThe package and the executable '
                                   'outputs are made again with every clone; if it fails, the project is left as it '
                                   'is now.' % (len(packs), self.session.out)):
            return

        def run():
            try:
                MG.merge(self.session, packs, self.say, prefer_higher=self.m_prefer.get())
                self._m_show(open(os.path.join(self.session.out, 'merge_report.txt')).read())
                self.say('=== Merged %d pack(s): merge_report.txt' % len(packs))
                self.root.after(0, self.reload)
            except Exception as e:
                self.say('MERGE REFUSED (the project is as it was): %s' % e)
                self._m_show('Merge refused (nothing written):\n%s' % e)
        threading.Thread(target=run, daemon=True).start()

    # ------------------------------------------------------------ data
    def say(self, text):
        self.q.put(text)

    def _poll(self):
        try:
            while True:
                line = self.q.get_nowait()
                self.log.insert('end', line + '\n')
                self.log.see('end')
        except queue.Empty:
            pass
        self.root.after(100, self._poll)

    def reload(self):
        s = {k: v.get() for k, v in self.vars.items()}
        s['exe_output'] = self.exe_output_key()
        save_settings(s)
        if not s['data'] or not s['out']:
            messagebox.showinfo(TITLE, 'Choose the game data folder and an output folder first.')
            return
        try:
            self.session = Session(s['data'], s['out'], s['exe'] or None, s['ui'] or None, self.force.get(), self.say,
                                   exe_output=s['exe_output'])
        except Exception as e:
            self.say('ERROR: %s' % e)
            return
        info = self.session.exe_info
        if info:
            txt = {'vanilla': 'Executable: vanilla (ready to patch)',
                   'patched': 'Executable: patched by Sm4shCloneTool (%d fighter / %d stage clones)' % (
                       len(info['registry']['fighters']), len(info['registry']['stages'])),
                   'modified': 'Executable: NOT vanilla - ' + '; '.join(info.get('problems', []))}[info['state']]
        else:
            txt = 'No executable: data files only'
        self.exe_state.configure(text=txt)
        self.say(txt)
        self._show_outputs()
        self._fill_fighters()
        self._fill_stages()
        self._fill_languages()
        self._fill_voices()
        self._i_targets()
        self._schedule_preview()
        self._schedule_plate()

    def _fill_fighters(self):
        for w in self.f_grid.winfo_children():
            w.destroy()
        s = self.session
        fs = R.base_choices(s.param_dirs(), s.reg)
        self.f_icons = []
        for i, f in enumerate(fs):
            p = T.find_icon(s.ui_dirs(), ICON_SETS, f['ui_name'])
            img = T.decode(p) if p else None
            kw = {}
            if img is not None:
                ph = photo(img, (ICON, ICON))
                self.f_icons.append(ph)
                kw['image'] = ph
                kw['compound'] = 'top'
            b = tk.Button(self.f_grid, text=f['ui_name'] + (' *' if f['clone'] else ''), width=ICON + 8 if kw else 9,
                          height=ICON + 18 if kw else 3, font=('TkDefaultFont', 7), background='#2c3550',
                          foreground='white', relief='flat', command=lambda f=f: self._pick_fighter(f), **kw)
            b.grid(row=i // 4, column=i % 4, padx=2, pady=2)
        self.f_count = len(fs)
        self.f_icon_count = len(self.f_icons)
        self.say('roster: %d fighters (%d with an icon from your UI), %d clone(s) so far'
                 % (len(fs), len(self.f_icons), len(s.reg['fighters'])))

    def _fill_stages(self):
        for w in self.s_grid.winfo_children():
            w.destroy()
        s = self.session
        try:
            ss = R.stages(s.param_dirs(), s.reg)
        except Exception as e:
            self.say('stages: %s' % e)
            return
        self.s_icons = []
        
        for i, x in enumerate(ss):
            p = T.find_icon(s.ui_dirs(), ['stage_10', 'stage_00'], x['name'])
            img = T.decode(p) if p else None
            kw = {}
            if img is not None:
                ph = photo(img, (ICON * 2, ICON))
                self.s_icons.append(ph)
                kw = {'image': ph, 'compound': 'top'}
            b = tk.Button(self.s_grid, text=x['name'], font=('TkDefaultFont', 7), background='#2c4a40',
                          foreground='white', relief='flat', width=ICON * 2 if kw else 14, height=ICON + 16 if kw else 2,
                          command=lambda x=x: self._pick_stage(x), **kw)
            b.grid(row=i // 2, column=i % 2, padx=2, pady=2)

    def _pick_fighter(self, f):
        self.fv['source'].set(f['name'])
        s = self.session
        kind, cid = 0x41 + len(s.reg['fighters']) + len(self.pending_f), 59 + len(s.reg['fighters']) + len(self.pending_f)
        self.fv['kind'].set('0x%X' % kind)
        self.fv['ui_id'].set(str(cid))
        self.fv['costumes'].set(str(f['costumes']))
        self.fv['series'].set(str(f['series']))
        self.fv['after'].set(f['ui_name'])
        # the names follow the base picked (1.5.2: reselecting a base no longer keeps the first base's names)
        name = self._free_name(f['name'])
        self.fv['name'].set(name)
        for k in ('cap', 'ui_name', 'title'):
            self.fv[k].set(name.capitalize())
        self._last_auto = name.capitalize()
        self.weapons.delete(0, 'end')
        for a in s.articles(f['name']):
            self.weapons.insert('end', a)
        if self.independent.get():
            self.weapons.select_set(0, 'end')

    def _free_name(self, base):
        """<base>clone (<base>clone2, 3, ... if taken), at most 16 characters"""
        taken = {f['name'] for f in self.session.reg['fighters']} | {f['name'] for f in self.pending_f}
        taken |= {c.lower() for f in self.session.reg['fighters'] for c in (f['cap'], f['ui_name'])}
        taken |= {c.lower() for f in self.pending_f for c in (f.get('cap', ''), f.get('ui_name', ''))}
        for n in range(1, 100):
            suffix = 'clone' + (str(n) if n > 1 else '')
            name = base[:16 - len(suffix)] + suffix
            if name not in taken:
                return name
        return base[:11] + 'clone'

    def _preset(self):
        on = self.independent.get()
        self.own_sound.set(on)
        self.own_effects.set(on)
        if on:
            self.weapons.select_set(0, 'end')
        else:
            self.weapons.select_clear(0, 'end')

    def _auto_names(self, *_):
        n = self.fv['name'].get()
        if n:
            last = getattr(self, '_last_auto', '')
            for k in ('cap', 'ui_name', 'title'):
                if not self.fv[k].get() or self.fv[k].get() == last:
                    self.fv[k].set(n.capitalize())
            self._last_auto = n.capitalize()

    def _pick_stage(self, x):
        self.sv['source'].set(x['name'])
        if not self.sv['name'].get():
            self.sv['name'].set('Clone' + x['name'].split('_')[0])
        self.sv['cosmetic'].set('0x%X' % (0x38 + len(self.session.reg['stages']) + len(self.pending_s)))

    def _import_portrait(self):
        p = filedialog.askopenfilename(filetypes=[('PNG', '*.png')])
        if p:
            name = self.fv['name'].get() or 'clone'
            nn = self.p_nn.get()
            try:
                n = int(self.fv['costumes'].get() or 8)
            except ValueError:
                n = 8
            for k in (['%02d' % i for i in range(1, n + 1)] if nn == 'all' else [nn]):   # one PNG for every costume
                self.portraits.setdefault(name, {})[(self.p_set.get(), k)] = p
            self._list_portraits()

    def _clear_portraits(self):
        self.portraits.pop(self.fv['name'].get(), None)
        self._list_portraits()

    def _list_portraits(self):
        self.p_list.delete(0, 'end')
        for (st, nn), p in sorted(self.portraits.get(self.fv['name'].get(), {}).items()):
            self.p_list.insert('end', '%s %s <- %s' % (st, nn or '-', os.path.basename(p)))

    def _import_icon(self):
        p = filedialog.askopenfilename(filetypes=[('PNG', '*.png')])
        if p:
            self.icons.setdefault(self.sv['name'].get(), {})[self.i_set.get()] = p
            self.i_list.delete(0, 'end')
            for st, q in sorted(self.icons.get(self.sv['name'].get(), {}).items()):
                self.i_list.insert('end', '%s <- %s' % (st, os.path.basename(q)))

    # ------------------------------------------------------------ specs
    def fighter_spec(self):
        v = {k: x.get().strip() for k, x in self.fv.items()}
        if not (v['source'] and v['name']):
            return None
        opt = {'cap': v['cap'] or None, 'ui_name': v['ui_name'] or None, 'title': v['title'] or None,
               'customs': self.customs.get(), 'fanfare': self.fanfare.get(), 'random': self.random.get(),
               'own_sound': self.own_sound.get(), 'own_effects': self.own_effects.get(),
               'weapons': [self.weapons.get(i) for i in self.weapons.curselection()]}
        opt.update(self.extras_opts())
        if v['subtitle']:
            opt['subtitle'] = v['subtitle']
        for k in ('series', 'costumes', 'sort_key', 'kind', 'ui_id'):
            if v[k]:
                try:
                    opt[k] = int(v[k], 0)
                except ValueError:
                    pass
        if v['after'] and 'sort_key' not in opt:
            opt['after'] = int(v['after']) if v['after'].isdigit() else v['after']
        return self.session.fighter_spec(v['source'], v['name'], **opt)

    def stage_spec(self):
        v = {k: x.get().strip() for k, x in self.sv.items()}
        if not (v['source'] and v['name']):
            return None
        opt = {'title': v['title'] or None, 'page': int(v['page'] or 1), 'random': self.s_random.get()}
        if v['series']:
            opt['series'] = v['series']
        if v['cosmetic']:
            try:
                opt['cosmetic'] = int(v['cosmetic'], 0)
            except ValueError:
                pass
        return self.session.stage_spec(v['source'], v['name'], **opt)

    def _all(self):
        fs = list(self.pending_f)
        ss = list(self.pending_s)
        if self.session:
            f = self.fighter_spec()
            if f and not any(x['name'] == f['name'] for x in fs):
                fs.append(f)
            s = self.stage_spec()
            if s and not any(x['name'] == s['name'] for x in ss):
                ss.append(s)
        return fs, ss

    def _add_fighter(self):
        f = self.fighter_spec()
        if f:
            self.pending_f.append(f)
            self.plan_list.insert('end', 'fighter %s (from %s) kind 0x%X id %d' % (f['name'], f['source'], f['kind'],
                                                                                f['ui_id']))
            for k in ('name', 'cap', 'ui_name', 'title', 'subtitle'):
                self.fv[k].set('')

    def _add_stage(self):
        s = self.stage_spec()
        if s:
            self.pending_s.append(s)
            self.plan_list.insert('end', 'stage %s (from %s) cosmetic 0x%X' % (s['name'], s['source'], s['cosmetic']))
            self.sv['name'].set('')

    def _remove_pending(self):
        sel = self.plan_list.curselection()
        if not sel:
            return
        i = sel[0]
        text = self.plan_list.get(i)
        self.plan_list.delete(i)
        name = text.split()[1]
        self.pending_f = [f for f in self.pending_f if f['name'] != name]
        self.pending_s = [s for s in self.pending_s if s['name'] != name]

    # ------------------------------------------------------------ previews
    def _schedule_preview(self):
        if getattr(self, '_pv', None):
            self.root.after_cancel(self._pv)
        self._pv = self.root.after(400, self.preview)

    def preview(self):
        if not self.session:
            return
        fs, ss = self._all()
        try:
            reg = self.session.plan(fs, ss)[0]
        except Exception as e:
            self.css_info.configure(text='preview: %s' % e)
            return
        new_f = [f['ui_id'] for f in reg['fighters'] if f['name'] in {x['name'] for x in fs}]
        new_s = [s['cosmetic'] for s in reg['stages'] if s['name'] in {x['name'] for x in ss}]
        try:
            self.limits_label.configure(text=self.session.limits_text(reg))
        except Exception as e:
            self.limits_label.configure(text='limits: %s' % e)
        try:
            img, info = self.session.css(reg, new_f)
            self.css_img = photo(img, (640, 360))
            self.css_label.configure(image=self.css_img)
            slots = ', '.join('%s: slot %d of %d' % (f['ui_name'], info['slot'].get(f['ui_id'], 0), info['count'])
                              for f in reg['fighters'] if f['ui_id'] in new_f)
            self.css_info.configure(text='%s. %s%s' % (slots or 'no clone planned', info['note'],
                                                       ('; PROBLEM: ' + '; '.join(info['problems'])) if info['problems'] else ''))
            self.css_slots = info
        except Exception as e:
            self.css_info.configure(text='CSS preview: %s' % e)
        try:
            img, _info = self.session.sss(reg, new_s)
            self.sss_img = photo(img, (640, 360))
            self.sss_label.configure(image=self.sss_img)
        except Exception as e:
            self.say('SSS preview: %s' % e)

    # ------------------------------------------------------------ actions
    def check(self):
        if not self.session:
            return self.reload()
        fs, ss = self._all()
        reg, recs, errors, notes, files, items = self.session.plan(fs, ss, self.pending_i)
        self.say('=== Check: %d fighter / %d stage clone(s), %d import(s)' % (len(fs), len(ss), len(self.pending_i)))
        for n in notes:
            self.say('note: ' + n)
        for e in errors:
            self.say('ERROR: ' + e)
        self.say('files:')
        for f in files:
            self.say('  ' + f)
        self.say('executable:')
        for i in items:
            self.say('  ' + i)
        self.say('OK: ready to build' if not errors else '%d problem(s): fix them before Build' % len(errors))
        return not errors

    def build(self):
        if not self.session or not self.check():
            return
        fs, ss = self._all()
        portraits = {f['name']: self.portraits.get(f['name'], {}) for f in fs}
        icons = {s['name']: self.icons.get(s['name'], {}) for s in ss}

        imports = list(self.pending_i)

        def run():
            try:
                summary = self.session.build(fs, ss, portraits, icons, imports)
                self.say('=== Built into %s' % self.session.out)
                imp = summary.get('imported') or {}
                for t_, n, i in imp.get('motions', []):
                    self.say('imported motion %s %s: motion kind 0x%X (%d)' % (t_, n, i, i))
                for t_, n, i in imp.get('effects', []):
                    self.say('imported effect %s %s: effect id 0x%08X' % (t_, n, i))
                for t_, n, i in imp.get('sounds', []):
                    self.say('imported sound %s %s: sound id 0x%08X' % (t_, n, i))
                for x in imp.get('articles', []):
                    self.say('new article %s %s: article id %s, weapon kind 0x%X' % (x['owner'], x['name'],
                                                                                    x['article_id'], x['kind']))
                self.pending_f, self.pending_s, self.pending_i = [], [], []
                self.root.after(0, lambda: (self.plan_list.delete(0, 'end'), self.i_pending.delete(0, 'end'),
                                            self.reload()))
            except Exception as e:
                self.say('BUILD FAILED (the package was put back as it was before this build): %s' % e)
                self.say(traceback.format_exc())
        threading.Thread(target=run, daemon=True).start()

    def repair(self):
        """rebuilds the package from the project (a package a stopped build left with a clone it doesn't list)"""
        if not self.session:
            return
        problems = self.session.repair_problems()
        if problems:
            for p in problems:
                self.say('ERROR: ' + p)
            return
        if not messagebox.askyesno('Repair package', 'Rebuild the package from the project\'s %d clone(s)?\n\n'
                                   'The shared files are made again from the data folder; each clone\'s own files '
                                   '(portraits, sounds, its folders, your edits to them) are kept; anything that '
                                   'belongs to no clone of the project is dropped. If it fails, the package is left as '
                                   'it is now.' % (len(self.session.reg['fighters']) + len(self.session.reg['stages']))):
            return

        def run():
            try:
                self.session.repair()
                self.say('=== Repaired %s: you can build new clones again' % self.session.out)
                self.root.after(0, self.reload)
            except Exception as e:
                self.say('REPAIR FAILED (the package is as it was): %s' % e)
                self.say(traceback.format_exc())
        threading.Thread(target=run, daemon=True).start()

    def open_output(self):
        p = self.vars['out'].get()
        if not p:
            return
        os.makedirs(p, exist_ok=True)
        if sys.platform.startswith('win'):
            os.startfile(p)  # noqa
        elif sys.platform == 'darwin':
            subprocess.Popen(['open', p])
        else:
            subprocess.Popen(['xdg-open', p])


def main():
    ap = argparse.ArgumentParser()
    for k in ('data', 'ui', 'exe', 'out'):
        ap.add_argument('--' + k)
    ap.add_argument('--exe-output', dest='exe_output', help='rpx (default), aroma, cemu or all')
    ap.add_argument('--screenshot')
    ap.add_argument('--tab', default='fighters', help='fighters, extras, voices, stages, import or master')
    ap.add_argument('--master', help='with --screenshot --tab master: the executable to scan')
    ap.add_argument('--master-patch', help='with --screenshot --tab master: a patch applied over it')
    ap.add_argument('--pack', action='append', help='with --screenshot --tab master: packs listed for a merge')
    ap.add_argument('--import-target', help='with --screenshot --tab import: the fighter to show')
    ap.add_argument('--browse', help='with --screenshot --tab import: open the animation file picker on this folder and '
                    'save a screenshot of it too (FILE_picker.png)')
    ap.add_argument('--fighter', help='with --screenshot: SOURCE:NAME to fill in')
    ap.add_argument('--stage', help='with --screenshot: SOURCE:NAME to fill in')
    ap.add_argument('--repick', action='append', help='with --screenshot: base fighters to pick after --fighter, in order '
                    '(the names each pick leaves are printed)')
    a = ap.parse_args()
    root = tk.Tk()
    app = App(root, a)
    if a.screenshot:
        def shoot():
            app.reload()
            if a.fighter:
                src, name = a.fighter.split(':')
                f = next(x for x in R.base_choices(app.session.param_dirs(), app.session.reg) if x['name'] == src)
                app._pick_fighter(f)
                app.fv['name'].set(name)
            app.repicks = []
            for src in a.repick or []:
                f = next(x for x in R.base_choices(app.session.param_dirs(), app.session.reg) if x['name'] == src)
                app._pick_fighter(f)
                app.repicks.append({k: app.fv[k].get() for k in ('source', 'name', 'cap', 'ui_name', 'title')})
            if a.stage:
                src, name, *pg = a.stage.split(':')
                app.sv['source'].set(src)
                app.sv['name'].set(name)
                app.sv['page'].set(pg[0] if pg else '1')
                app.sv['cosmetic'].set('0x%X' % (0x38 + len(app.session.reg['stages'])))
            tabs = {'fighters': 0, 'extras': 1, 'voices': 2, 'stages': 3, 'import': 4, 'master': 5}
            if a.tab == 'master':
                if a.master:
                    app.mv['exe'].set(a.master)
                if a.master_patch:
                    app.mv['patch'].set(a.master_patch)
                for p in a.pack or []:
                    app.m_packs.insert('end', p)
                app.master_scan(wait=True)
                if a.pack:
                    app.merge_check()
            if a.tab == 'import' and app.session:
                if a.import_target:
                    app.i_target.set(a.import_target)
                app._fill_imported()
                app.iv['e_source'].set('szerosuit')
                app._i_list_effects()
            app.nb.select(tabs.get(a.tab, 0))
            if a.tab == 'voices' and app.session:
                for f in reversed(app.session.reg['fighters']):      # the last clone that has sound banks
                    app.v_clone.set(f['name'])
                    app._fill_voices()
                    if app.v_lines:
                        break
            app.preview()
            app.plate_preview()
            app.check()
            root.after(1500, browse if a.browse else grab)

        def browse():
            root.update()
            root.after(1500, grab_picker)
            app._i_browse('m_omo', ANIM_TYPES, a.browse)        # (the dialog: shot and cancelled by grab_picker)
            grab()

        def grab_picker():
            from PIL import ImageGrab
            w = '.__tk_filedialog'
            try:
                root.update()
                x, y = int(root.tk.call('winfo', 'rootx', w)), int(root.tk.call('winfo', 'rooty', w))
                wd, ht = int(root.tk.call('winfo', 'width', w)), int(root.tk.call('winfo', 'height', w))
                png = os.path.splitext(a.screenshot)[0] + '_picker.png'
                ImageGrab.grab(bbox=(x, y, x + wd, y + ht), xdisplay=os.environ.get('DISPLAY')).save(png)
                picker['png'] = png
                picker['types'] = [t[0] for t in ANIM_TYPES]
            except tk.TclError as e:
                picker['error'] = str(e)
            root.tk.call('::tk::dialog::file::CancelCmd', w)

        picker = {}

        def grab():
            root.update()
            from PIL import ImageGrab
            x, y = root.winfo_rootx(), root.winfo_rooty()
            w, h = root.winfo_width(), root.winfo_height()
            ImageGrab.grab(bbox=(x, y, x + w, y + h), xdisplay=os.environ.get('DISPLAY')).save(a.screenshot)
            info = {'title': root.title(), 'fighters': app.f_count, 'fighter_icons': app.f_icon_count,
                    'exe_output': list(app.session.exe_output) if app.session else None,
                    'css': {k: v for k, v in getattr(app, 'css_slots', {}).items() if k != 'slot'},
                    'limits': app.limits_label.cget('text'), 'plate': app.plate_info.cget('text'),
                    'voices': len(app.v_lines), 'languages': len(app.lang_tree.get_children()),
                    'imported': len(app.i_done.get_children()), 'effect_entries': app.i_elist.size(),
                    'repicks': getattr(app, 'repicks', []), 'outputs': app.outputs_state.cget('text'),
                    'picker': picker, 'master': app.m_summary.cget('text'),
                    'master_lines': int(app.m_text.index('end-1c').split('.')[0])}
            print(json.dumps(info))
            root.destroy()
        root.after(500, shoot)
    root.mainloop()


if __name__ == '__main__':
    main()
