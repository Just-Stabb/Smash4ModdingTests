"""(1.7) The game view in the window: View > Game view (V), its setting, and the viewport's game renderer (glgame.py:
the stage lit, fogged, shaded and with its always-on effects as Smash 4 draws it; off: the simple view)."""
from .. import settings as SET

TIP = ('Draw the stage as the game does: its shaders\' lighting and fog per vertex, the material layers and gains, '
       'the light sets and their fog colours over the day, the always-on effects, the glare (off: the simple view, '
       'one light per part, no fog)')


def install(win):
    """the action (View menu, V) and the viewport's state from the settings"""
    win._act('game_view', '&Game view', lambda on: set_game_view(win, on), 'V', None, TIP, checkable=True)
    on = bool(SET.get(win.settings, 'game_view'))
    win.act_game_view.setChecked(on)
    win.view.game_view = on
    view_menu = next((a.menu() for a in win.menuBar().actions() if a.text().replace('&', '') == 'View'), None)
    if view_menu is not None:
        first = next((a for a in view_menu.actions() if a.isSeparator()), None)
        view_menu.insertAction(first, win.act_game_view) if first else view_menu.addAction(win.act_game_view)


def set_game_view(win, on):
    on = bool(on)
    win.view.game_view = on
    if getattr(win, 'act_game_view', None) is not None and win.act_game_view.isChecked() != on:
        win.act_game_view.setChecked(on)
    if win.settings.get('game_view') != on:
        win.set_setting('game_view', on)
    page = getattr(win, 'settings_page', None)
    if page is not None and 'game_view' in getattr(page, 'controls', {}):
        c = page.controls['game_view']
        if c.isChecked() != on:
            c.blockSignals(True)
            c.setChecked(on)
            c.blockSignals(False)
    win.view.update()


def shots(w, shot, pump):
    """(tests) the screenshot run's game-view pictures: Battlefield at midday and at night in the 3D view, the simple
    view beside it, the side view with the collision over the game view"""
    if w.ed is None or w.ed.doc is None:
        return
    was = w.view.game_view
    w.ed.select(None)
    w.refresh_selection()
    if w.view.cam.side:
        w.toggle_view()
    w.view.frame_all()
    set_game_view(w, True)
    w.view.seek(2835)
    pump(300)
    shot('40_game_view_day')
    w.view.seek(0)
    pump(300)
    shot('41_game_view_night')
    set_game_view(w, False)
    w.view.seek(2835)
    pump(300)
    shot('42_simple_view_day')
    set_game_view(w, True)
    w.toggle_view()
    w.view.frame_all()
    pump(300)
    shot('43_game_view_side_collision')
    w.toggle_view()
    w.view.seek(0)
    set_game_view(w, was)


def effects_line(doc):
    """the log's line about the stage's effects"""
    from .. import stagefx
    return 'effects: %s' % stagefx.StageEffects(doc.files).describe()
