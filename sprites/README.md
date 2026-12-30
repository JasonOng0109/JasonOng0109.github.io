# Pixel Jason sprites

Made by `sprites.py` (in the site sources). Do not edit the images by hand. Change `sprites.py` and run it again.

- `<name>.png`: one strip per action, 40 x 40 pixels per frame, dark outline, for light backgrounds.
- `<name>-dark.png`: the same strip with a light outline, for dark backgrounds.
- `gif/<name>.gif`: the action as a GIF at 4 times the size, transparent background. Use these in slides, chats and READMEs.
- `all-actions.gif` and `preview.png`: every action at a glance.
- `sprites.css`: one class and one animation per action.
- `sprites.json`: frames, speed and intended use of each action.

## Use on a web page

```html
<link rel="stylesheet" href="sprites/sprites.css">
<i class="px" data-a="wave"></i>              <!-- 80 px -->
<i class="px" data-a="run" style="--s:3"></i> <!-- 120 px; keep --s a whole number -->
<i class="px flip" data-a="point"></i>        <!-- faces left -->
```

On the site, `js/actors.js` makes him run to a control and act there:

```html
<a data-actor="search" data-actor-from="left" data-actor-at="before" href="work/">See my work</a>
```

- `data-actor`: the action to play on arrival.
- `data-actor-from`: `left`, `right`, or `under` (he drops down under the navigation bar).
- `data-actor-at`: where he stands on top of the control (`left`, `center`, `right`), or a first choice of `before` or `after` (on the ground beside it).
- He never covers text or pictures. If the top of the control is not free he stands beside it. If there is little room he only peeks over the top edge (`peek`). If there is no room he stays away.
- `data-actor-auto`: he arrives when the control scrolls into view, and stays.

## Actions

idle, run, search, jump, wave, type, read, mail, point, think, sleep, shades, cheer, pulse, card, coffee, hang, hang-shades, hang-sleep, peek.

## Add an action

Write a function in `sprites.py` that returns a list of frames from `jason(...)`, add it to `ACTIONS`, and run `python3 sprites.py`.
