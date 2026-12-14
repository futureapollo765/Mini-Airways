"""Lower the common chart commands to Pen or a retained pool of costume clones."""

import ast

pen = """
def place():
    native_wear(artwork)
    native_turn(heading)
    native_size(zoom*scale/100)
    native_ghost(alpha)
    native_goto(drawX*zoom/100+offsetX,drawY*zoom/100+offsetY)
    native_stamp()

def line():
    paint("#59ceb9")
    if style==1:
        paint("#ffbe71")
    if style==2:
        paint("#ebf7ff")
    native_goto(x1,y1)
    lower()
    native_goto(x2,y2)
    lift()
"""

clones = """
def place():
    used += 1
    Image[used] = artwork
    Left[used] = drawX*zoom/100+offsetX
    Up[used] = drawY*zoom/100+offsetY
    Angle[used] = heading
    Size[used] = zoom*scale/100
    Ghost[used] = alpha

def line():
    vx = x2-x1
    vy = y2-y1
    length = sqrt(vx*vx+vy*vy)
    if length>14:
        segment = 64
        if length>90:
            segment = 128
        if length>180:
            segment = 256
        if length>320:
            segment = 400
        drawX = (x1+x2)/2
        drawY = (y1+y2)/2
        heading = 90-atan(vy/vx)
        scale = length*100/segment
        artwork = join(join(join("line",style),"_"),segment)
        place()
        scale = 100
        heading = 90

def allocate():
    clear(Image)
    clear(Left)
    clear(Up)
    clear(Angle)
    clear(Size)
    clear(Ghost)
    for _ in range(160):
        append(Image,"plane")
        append(Left,0)
        append(Up,0)
        append(Angle,90)
        append(Size,100)
        append(Ghost,0)
"""

worker = """
def start():
    hide()
    pool()

def pool():
    identity = 0
    visible = 0
    previousArt = ""
    for _ in range(160):
        identity += 1
        clone()
    identity = 0

def receive():
    if identity>0:
        update_costume()

def update_costume():
    if identity>used:
        if visible==1:
            hide()
            visible = 0
    else:
        if not previousArt==Image[identity]:
            native_wear(Image[identity])
            previousArt = Image[identity]
        if not previousSize==Size[identity] or visible==0:
            native_size(Size[identity])
            previousSize = Size[identity]
        if not previousAngle==Angle[identity] or visible==0:
            native_turn(Angle[identity])
            previousAngle = Angle[identity]
        if not previousGhost==Ghost[identity] or visible==0:
            native_ghost(Ghost[identity])
            previousGhost = Ghost[identity]
        if not previousX==Left[identity] or not previousY==Up[identity] or visible==0:
            native_goto(Left[identity],Up[identity])
            previousX = Left[identity]
            previousY = Up[identity]
        if visible==0:
            show()
            visible = 1
"""


class Lower(ast.NodeTransformer):
    def __init__(self, retained):
        self.retained = retained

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
        if self.retained:
            if name == "erase":
                return ast.parse("used = 0").body
            if name in ("show", "hide", "width"):
                return []
            if name == "lift":
                return ast.parse("allocate()").body
        return node

    def visit_While(self, node):
        self.generic_visit(node)
        if self.retained:
            node.body.extend(ast.parse("publish()").body)
        return node


def lower(tree, retained):
    Lower(retained).visit(tree)
    tree.body.extend(ast.parse(clones if retained else pen).body)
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
    for _ in range(8):
        port += 1
        clone()
    port = 0

def born():
    while True:
        align_target()

def align_target():
    if mode==1 and not port>ports:
        if shown==0:
            native_goto(X[port],Y[port])
            show()
            shown = 1
    else:
        if shown==1:
            hide()
            shown = 0

def clicked():
    captured = port
"""
