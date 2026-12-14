# World positions, camera and screen positions are distinct. Flights always use
# the fixed world distance, even when the player pans a zoomed-in map.
def reset_camera():
    camX = 0
    camY = 0
    magnify = 1
    driftX = 0
    driftY = 0
    dragMap = 0
    moving = 0
    orbit = 0
    pitch = 45
    view = 0
    clear(WorldX)
    clear(WorldY)
    i = 0
    for _ in range(16):
        i += 1
        append(WorldX, X[i])
        append(WorldY, Y[i])
    project()


def start_drag():
    moving = 0
    dragMap = 0
    driftX = 0
    driftY = 0
    if abs(my) < 137 and hit == 0:
        dragMap = 1
        anchorX = mx
        anchorY = my
        oldX = mx
        oldY = my


def drag_camera():
    if dragMap == 1 and captured == 0:
        if abs(anchorX - mx) + abs(anchorY - my) > 7:
            moving = 1
        if moving == 1:
            sx = oldX - mx
            sy = oldY - my
            driftX = driftX * 0.48 + sx * 0.52
            driftY = driftY * 0.48 + sy * 0.52
            pan()
            oldX = mx
            oldY = my


def pan():
    camX += sx / magnify
    camY += sy / magnify


def camera():
    if held == 0 and reduced == 0:
        driftX = driftX * 0.74
        driftY = driftY * 0.74
        if abs(driftX) + abs(driftY) > 0.2:
            sx = driftX
            sy = driftY
            pan()
    sx = 0
    sy = 0
    if key("left arrow"):
        sx = -realTime * 160
    if key("right arrow"):
        sx = realTime * 160
    if key("up arrow"):
        sy = realTime * 160
    if key("down arrow"):
        sy = -realTime * 160
    if key("z"):
        magnify = magnify - realTime
    if key("x"):
        magnify += realTime
    if key("f"):
        fit()
    if magnify < 0.52:
        magnify = 0.52
    if magnify > 1.8:
        magnify = 1.8
    pan()
    if abs(camX) > 370:
        camX = 370 * camX / abs(camX)
        driftX = 0
    if abs(camY) > 222:
        camY = 222 * camY / abs(camY)
        driftY = 0
    project()


def fit():
    camX = 0
    camY = 0
    magnify = 1
    if ports > 8:
        magnify = 0.52
    driftX = 0
    driftY = 0


def project():
    i = 0
    for _ in range(16):
        i += 1
        X[i] = (WorldX[i] - camX) * magnify
        Y[i] = (WorldY[i] - camY) * magnify


def chart_land():
    goto(0, 0)
    wear("sea")
    stamp()
    island = 0
    scale = magnify * 100
    for _ in range(16):
        island += 1
        if abs(X[island]) < 240 + 75 * magnify and abs(Y[island]) < 140 + 64 * magnify:
            goto(X[island], Y[island])
            wear(join("isle", (island + region) % 6))
            stamp()
    scale = 100


def focus_alert():
    focus = opening
    if warning > 0:
        focus = danger
    if focus > 0:
        camX = WorldX[focus]
        camY = WorldY[focus]
        driftX = 0
        driftY = 0


def draw_route():
    amount = 1 - (1 - Growth[r]) * (1 - Growth[r]) * (1 - Growth[r])
    x1 = X[a]
    y1 = Y[a]
    x2 = x1 + (X[b] - x1) * amount
    y2 = y1 + (Y[b] - y1) * amount
    style = 0
    if not Change[r] == 0:
        style = 1
    line()
    dotX = (X[a] + X[b]) / 2
    dotY = (Y[a] + Y[b]) / 2
    if abs(dotX) < 233 and abs(dotY) < 134:
        goto(dotX, dotY)
        wear("flight")
        stamp()


def draw_flight():
    fraction = Progress[r] / Duration[r]
    dx = X[b] - X[a]
    dy = Y[b] - Y[a]
    fx = X[a] + dx * fraction
    fy = Y[a] + dy * fraction
    if abs(fx) < 237 and abs(fy) < 136:
        angle = 90 - atan(dy / dx)
        if dx < 0:
            angle += 180
        wear("plane")
        turn(angle)
        goto(fx, fy)
        stamp()


def edge():
    # An off-screen terminal gets a small dot, amber when disconnected.
    ratio = abs(X[i]) / 227
    if abs(Y[i]) / 126 > ratio:
        ratio = abs(Y[i]) / 126
    if ratio > 1:
        goto(X[i] / ratio, Y[i] / ratio)
        wear("edge0")
        if Gates[i] == 0 or Waiting[i] > Capacity[i] * 0.7:
            wear("edge1")
        if Alarm[i] > 0:
            wear("edge2")
        stamp()
