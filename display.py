"""Lower chart commands to standard Pen blocks and attach input targets."""

import ast

pen = """
def place():
    if not artwork==lastArt:
        native_wear(artwork)
        lastArt = artwork
    if not heading==lastHeading:
        native_turn(heading)
        lastHeading = heading
    if not zoom*scale==lastSize:
        native_size(zoom*scale/100)
        lastSize = zoom*scale
    if not alpha==lastAlpha:
        native_ghost(alpha)
        lastAlpha = alpha
    native_goto(drawX*zoom/100+offsetX,drawY*zoom/100+offsetY)
    native_stamp()

def line():
    paint("#59ceb9")
    if style==1:
        paint("#ffbe71")
    if style==2:
        paint("#ebf7ff")
    # Clip each segment before Scratch fences the sprite to the stage.
    visibleLine = 1
    if x1>x2:
        temp = x1
        x1 = x2
        x2 = temp
        temp = y1
        y1 = y2
        y2 = temp
    if x2 < -240 or x1>240:
        visibleLine = 0
    else:
        if x1 < -240:
            y1 += (y2-y1)*(-240-x1)/(x2-x1)
            x1 = -240
        if x2 > 240:
            y2 = y1+(y2-y1)*(240-x1)/(x2-x1)
            x2 = 240
    if y1>y2:
        temp = y1
        y1 = y2
        y2 = temp
        temp = x1
        x1 = x2
        x2 = temp
    if y2 < -140 or y1>140:
        visibleLine = 0
    else:
        if y1 < -140:
            x1 += (x2-x1)*(-140-y1)/(y2-y1)
            y1 = -140
        if y2 > 140:
            x2 = x1+(x2-x1)*(140-y1)/(y2-y1)
            y2 = 140
    if visibleLine==1:
        native_goto(x1,y1)
        lower()
        native_goto(x2,y2)
        lift()
"""


class Lower(ast.NodeTransformer):
    def visit_Expr(self, node):
        call = node.value
        name = call.func.id
        if name in ("wear", "goto", "turn"):
            keys = {
                "wear": ["artwork"],
                "goto": ["drawX", "drawY"],
                "turn": ["heading"],
            }[name]
            return [
                ast.Assign([ast.Name(key, ast.Store())], value)
                for key, value in zip(keys, call.args)
            ]
        if name == "stamp":
            return ast.parse("place()").body
        return node


def lower(tree):
    Lower().visit(tree)
    tree.body.extend(ast.parse(pen).body)
    return tree


# Scratch emits sprite click hats on pointer-down. Remember that identity
# even if the pointer has crossed the entire map before the next tick.
sensors = """
def start():
    hide()
    native_ghost(99)
    spawn_targets()

def spawn_targets():
    port = 0
    for _ in range(24):
        port += 1
        clone()
    port = 0

def born():
    while True:
        align_target()

def align_target():
    if mode==1 and not port>ports and OnMap[port]==1:
        if not small == compact + overview:
            small = compact + overview
            native_size(100-compact*28-overview*23)
        native_goto(X[port],Y[port])
        if shown==0:
            show()
            shown = 1
    else:
        if shown==1:
            hide()
            shown = 0

def clicked():
    captured = port
"""
