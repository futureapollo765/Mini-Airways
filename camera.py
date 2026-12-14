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
    panMode = 0
    orbitKey = 0
    sortedAt = -1
    clear(Depth)
    clear(Order)
    for _ in range(16):
        append(Depth, 0)
        append(Order, 0)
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
            move_view()
            oldX = mx
            oldY = my


def pan():
    camX += (sx * east + sy * north / foreshorten) / magnify
    camY += (-sx * north + sy * east / foreshorten) / magnify


def move_view():
    if view == 1 and panMode == 0:
        orbit = (orbit - sx * 0.48) % 360
        pitch += sy * 0.26
    else:
        pan()


def flip_view():
    view = 1 - view
    panMode = 0
    if view == 1:
        message = 18
        messageTime = 5
    driftX = 0
    driftY = 0
    chosen = 0
    reroute = 0
    project()


def camera():
    if held == 0 and reduced == 0:
        driftX = driftX * 0.74
        driftY = driftY * 0.74
        if abs(driftX) + abs(driftY) > 0.2:
            sx = driftX
            sy = driftY
            move_view()
    if key("v"):
        if orbitKey == 0:
            flip_view()
        orbitKey = 1
    else:
        orbitKey = 0
    if view == 1:
        if key("a"):
            orbit = (orbit - realTime * 85) % 360
        if key("d"):
            orbit = (orbit + realTime * 85) % 360
        if key("w"):
            pitch += realTime * 42
        if key("s"):
            pitch = pitch - realTime * 42
    if pitch < 22:
        pitch = 22
    if pitch > 76:
        pitch = 76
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
    orbit = 0
    pitch = 45
    camX = 0
    camY = 0
    magnify = 1
    if ports > 8:
        # Leave the alert row below the southernmost compact marker.
        magnify = 0.52
        camY = -27
    driftX = 0
    driftY = 0


def project():
    # Rotate about the vertical world axis, then pitch the camera around
    # its horizontal axis. Orthographic scale keeps labels a constant size.
    compact = 0
    if magnify < 0.77 or (view == 1 and pitch < 38):
        compact = 1
    east = 1
    north = 0
    foreshorten = 1
    rise = 0
    if view == 1:
        east = cos(orbit)
        north = sin(orbit)
        foreshorten = sin(pitch)
        rise = cos(pitch)
    i = 0
    for _ in range(16):
        i += 1
        ux = WorldX[i] - camX
        uy = WorldY[i] - camY
        Depth[i] = ux * north + uy * east
        X[i] = (ux * east - uy * north) * magnify
        Y[i] = Depth[i] * magnify * foreshorten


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
    if focus == 0:
        focus = ports
    if focus > 0:
        center_airport()


def center_airport():
    camX = WorldX[focus]
    camY = WorldY[focus]
    driftX = 0
    driftY = 0


def draw_route():
    amount = 1 - (1 - Growth[r]) * (1 - Growth[r]) * (1 - Growth[r])
    style = 0
    if not Change[r] == 0 or (Partner[r] > 0 and not Change[Partner[r]] == 0):
        style = 1
    arc_height()
    segment_count()
    legX = X[a]
    legY = Y[a]
    seg = 0
    for _ in range(segments):
        seg += 1
        t = amount * seg / segments
        x1 = legX
        y1 = legY
        legX = X[a] + (X[b] - X[a]) * t
        legY = Y[a] + (Y[b] - Y[a]) * t + 4 * apex * t * (1 - t)
        x2 = legX
        y2 = legY
        if abs(x1) < 241 or abs(x2) < 241 or x1 * x2 < 0:
            line()
    dotX = (X[a] + X[b]) / 2
    dotY = (Y[a] + Y[b]) / 2 + apex
    if abs(dotX) < 233 and abs(dotY) < 134:
        goto(dotX, dotY)
        wear("flight")
        stamp()


def pick_line():
    # Prefer the labeled endpoints and midpoint. A tap elsewhere on the
    # visible path also opens the service, even on a tilted projection.
    near = 8 * 8
    r = 0
    for _ in range(active):
        r += 1
        if From[r] > 0 and (Partner[r] == 0 or Partner[r] > r):
            a = From[r]
            b = To[r]
            arc_height()
            segment_count()
            legX = X[a]
            legY = Y[a]
            seg = 0
            for _ in range(segments):
                seg += 1
                t = seg / segments
                x1 = legX
                y1 = legY
                legX = X[a] + (X[b] - X[a]) * t
                legY = Y[a] + (Y[b] - Y[a]) * t + 4 * apex * t * (1 - t)
                dx = legX - x1
                dy = legY - y1
                lengthSquared = dx * dx + dy * dy
                if lengthSquared > 0:
                    along = ((mx - x1) * dx + (my - y1) * dy) / lengthSquared
                    if along < 0:
                        along = 0
                    if along > 1:
                        along = 1
                    gapX = x1 + along * dx - mx
                    gapY = y1 + along * dy - my
                    if gapX * gapX + gapY * gapY < near:
                        near = gapX * gapX + gapY * gapY
                        service = r
                        mode = 3


def draw_flight():
    previewStep = substep
    if From[r] == storm or To[r] == storm:
        previewStep = substep * 0.55
    fraction = (Progress[r] + previewStep) / Duration[r]
    if fraction > 1:
        fraction = 1
    dx = X[b] - X[a]
    dy = Y[b] - Y[a]
    fx = X[a] + dx * fraction
    arc_height()
    fy = Y[a] + dy * fraction + 4 * apex * fraction * (1 - fraction)
    dy += 4 * apex * (1 - 2 * fraction)
    if abs(fx) < 237 and abs(fy) < 136:
        angle = 90 - atan(dy / dx)
        if dx < 0:
            angle += 180
        wear("plane")
        turn(angle)
        goto(fx, fy)
        stamp()


def edge_position():
    ratio = abs(X[i]) / 227
    if abs(Y[i]) / 126 > ratio:
        ratio = abs(Y[i]) / 126
    edgeX = X[i] / ratio
    edgeY = Y[i] / ratio


def edge():
    # An off-screen terminal gets a small dot, amber when disconnected.
    edge_position()
    goto(edgeX, edgeY)
    wear("edge0")
    if Gates[i] == 0 or Waiting[i] > Capacity[i] * 0.7:
        wear("edge1")
    if Alarm[i] > 0:
        wear("edge2")
    stamp()


def pick_edge():
    # Use the drawn dot instead of the projected airport outside the map.
    focus = 0
    if abs(mx) > 214 or abs(my) > 113:
        near = 12 * 12
        i = 0
        for _ in range(ports):
            i += 1
            if not (abs(X[i]) < 226 and abs(Y[i]) < 124):
                edge_position()
                gap = (mx - edgeX) * (mx - edgeX) + (my - edgeY) * (my - edgeY)
                if gap < near:
                    near = gap
                    focus = i
    if focus > 0:
        center_airport()


def arc_height():
    apex = (29 + Duration[r] * 1.5) * magnify * rise


def segment_count():
    segments = 1
    if view == 1:
        segments = 12
        if apex < 36:
            segments = 8
        if apex < 18:
            segments = 6


def sort_islands():
    # Panning translates every depth by the same amount. Only yaw and
    # the region change the relative order of the sixteen islands.
    sortedAt = orbit
    candidate = 0
    for _ in range(16):
        candidate += 1
        rank = 1
        other = 0
        for _ in range(16):
            other += 1
            if Depth[other] > Depth[candidate] or (
                Depth[other] == Depth[candidate] and other < candidate
            ):
                rank += 1
        Order[rank] = candidate


def relief():
    wear("deep")
    goto(0, 0)
    stamp()
    if not sortedAt == orbit:
        sort_islands()
    band = round((pitch - 22) / 6)
    k = 0
    for _ in range(16):
        k += 1
        island = Order[k]
        if abs(X[island]) < 240 + 85 * magnify and abs(Y[island]) < 150 + 90 * magnify:
            terrain()
    scale = 100


def terrain():
    # Circular horizontal sections sample different heights of the island.
    # Their projected centers and the two offset peaks use the same basis
    # as the runway and the plane's flight path.
    baseX = X[island]
    baseY = Y[island]
    bearing = (island * 137 + region * 51 + orbit) % 360
    along = cos(bearing) * magnify
    away = sin(bearing) * magnify * foreshorten
    radius = 31 + (island * 11 + region * 13) % 15
    layer = 0
    # When the four shore contours are only a pixel apart, combine them
    # into a single section for each lobe. Peaks keep their own heights.
    layers = 4
    if magnify < 0.8:
        layers = 1
    for _ in range(layers):
        if layers == 1:
            wear(join("shore", band))
            z = 0
        else:
            wear(join(join(join("stratum", band), "_"), layer))
            z = (layer * 3 - 9) * rise * magnify
        goto(baseX, baseY + z)
        scale = (radius + 10 - layer * 5) * magnify * 2
        stamp()
        offset = radius * 0.86
        goto(baseX + offset * along, baseY + offset * away + z)
        scale = (radius * 0.72 + 8 - layer * 4) * magnify * 2
        stamp()
        if island % 3 > 0:
            offset = 0 - radius * 0.82
            goto(
                baseX + offset * along - 10 * away / foreshorten,
                baseY + offset * away + 10 * along * foreshorten + z,
            )
            scale = (radius * 0.66 + 8 - layer * 4) * magnify * 2
            stamp()
        layer += 1
    side = -1
    if away > 0:
        side = 1
    for _ in range(2):
        height = 12 + (island * 19 + side * 23) % 23
        level = 0
        if side > 0 or island % 3 > 0:
            for _ in range(4):
                offset = side * (radius * 0.69 + level * 1.3)
                z = 2 + level * height / 3
                goto(baseX + offset * along, baseY + offset * away + z * rise * magnify)
                scale = (radius * 0.43 + 5 - level * 4.5) * magnify * 2
                wear(join(join(join("stratum", band), "_"), level + 4))
                stamp()
                level += 1
        side = 0 - side
