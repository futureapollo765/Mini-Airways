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
    cachedYaw = -1
    cachedPitch = -1
    cachedZoom = -1
    tilt = 0
    tiltVelocity = 0
    turnArc = 0
    travel = 0
    toolDown = 0
    toolHit = 0
    reset_motion()
    clear(Depth)
    clear(Order)
    clear(OnMap)
    for _ in range(16):
        append(Depth, 0)
        append(Order, 0)
        append(OnMap, 0)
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
    toolDown = toolHit
    if abs(my) < 137 and hit == 0 and toolDown == 0:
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
            travel = 0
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
    if tilt == 0:
        panMode = 0
    if view == 1:
        message = 18
        messageTime = 5
    driftX = 0
    driftY = 0
    chosen = 0
    reroute = 0
    if view == 0 and message == 18:
        messageTime = 0
    still = 0


def tilt_camera():
    # View is the destination. Projection always uses the same moving camera.
    if not tilt == view or not tiltVelocity == 0:
        still = 0
        rate = 14
        tolerance = 0.0005
        spring_rate()
        springPos = tilt
        springGoal = view
        springSpeed = tiltVelocity
        spring_step()
        tilt = springPos
        tiltVelocity = springSpeed


def prepare_move():
    # Button taps may arrive during an existing animation. Accumulate new
    # destinations from the last request while keeping velocity continuous.
    if travel == 0:
        goalX = camX
        goalY = camY
        goalZoom = magnify
        goalOrbit = orbit % 360
        goalPitch = pitch
        speedX = 0
        speedY = 0
        speedZoom = 0
        speedOrbit = 0
        speedPitch = 0
    driftX = 0
    driftY = 0
    travel = 1


def camera_move():
    if travel == 1:
        still = 0
        rate = 17
        tolerance = 0.02
        spring_rate()
        springPos = camX
        springGoal = goalX
        springSpeed = speedX
        spring_step()
        camX = springPos
        speedX = springSpeed
        springPos = camY
        springGoal = goalY
        springSpeed = speedY
        spring_step()
        camY = springPos
        speedY = springSpeed
        springPos = pitch
        springGoal = goalPitch
        springSpeed = speedPitch
        spring_step()
        pitch = springPos
        speedPitch = springSpeed
        # Wrap the displacement, never the animated path. A 355 degree
        # heading returns to north in five degrees.
        springGoal = goalOrbit
        springPos = goalOrbit + ((orbit - goalOrbit + 180) % 360 - 180)
        springSpeed = speedOrbit
        spring_step()
        orbit = springPos % 360
        speedOrbit = springSpeed
        tolerance = 0.0002
        springPos = magnify
        springGoal = goalZoom
        springSpeed = speedZoom
        spring_step()
        magnify = springPos
        speedZoom = springSpeed
        if (
            camX == goalX
            and camY == goalY
            and magnify == goalZoom
            and pitch == goalPitch
            and orbit == goalOrbit
        ):
            travel = 0


def change_zoom():
    prepare_move()
    goalZoom = goalZoom * factor
    if goalZoom < 0.52:
        goalZoom = 0.52
    if goalZoom > 1.8:
        goalZoom = 1.8


def fit():
    prepare_move()
    goalOrbit = 0
    goalPitch = 45
    goalX = 0
    goalY = 0
    goalZoom = 1
    if ports > 8:
        # Leave the alert row below the southernmost compact marker.
        goalZoom = 0.52
        goalY = -27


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
            travel = 0
            orbit = (orbit - realTime * 85) % 360
        if key("d"):
            travel = 0
            orbit = (orbit + realTime * 85) % 360
        if key("w"):
            travel = 0
            pitch += realTime * 42
        if key("s"):
            travel = 0
            pitch = pitch - realTime * 42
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
        travel = 0
        magnify = magnify - realTime
    if key("x"):
        travel = 0
        magnify += realTime
    if abs(sx) + abs(sy) > 0:
        travel = 0
        pan()
    if key("f"):
        fit()
    camera_move()
    if pitch < 22:
        pitch = 22
    if pitch > 76:
        pitch = 76
    if magnify < 0.52:
        magnify = 0.52
    if magnify > 1.8:
        magnify = 1.8
    if abs(camX) > 370:
        camX = 370 * camX / abs(camX)
        driftX = 0
    if abs(camY) > 222:
        camY = 222 * camY / abs(camY)
        driftY = 0
    tilt_camera()
    project()


def find_tool():
    # Match the projected button centers, including during the transition.
    toolHit = 0
    toolX = 218 + 12 * (1 - tilt)
    if view == 1 and tilt > 0 and abs(mx - toolX) < 18:
        tool = 0
        for _ in range(3):
            toolY = 116 - tool * 38
            tool += 1
            if (mx - toolX) * (mx - toolX) + (my - toolY) * (my - toolY) < 18 * 18:
                toolHit = tool


def project():
    # Rotate about the vertical world axis, then pitch the camera around
    # its horizontal axis. Orthographic scale keeps labels a constant size.
    # Keep one continuous angular branch through north and across 180°.
    # At rest either endpoint can pick the shortest turn for the next trip.
    if tilt == 0 or tilt == 1:
        turnArc = (orbit + 180) % 360 - 180
    else:
        turnArc += (orbit - turnArc + 180) % 360 - 180
    yaw = (turnArc * tilt) % 360
    elevation = 90 - (90 - pitch) * tilt
    compact = 0
    if magnify < 0.77 or elevation < 38:
        compact = 1
    east = cos(yaw)
    north = sin(yaw)
    foreshorten = sin(elevation)
    rise = cos(elevation)
    if tilt == 0:
        rise = 0
    i = 0
    for _ in range(16):
        i += 1
        ux = WorldX[i] - camX
        uy = WorldY[i] - camY
        Depth[i] = ux * north + uy * east
        X[i] = (ux * east - uy * north) * magnify
        Y[i] = Depth[i] * magnify * foreshorten
        # A clipped airport gets one selectable edge dot. The same flag
        # controls its drawing, hit testing and quick-tap input target.
        OnMap[i] = 0
        if abs(X[i]) < 226 and abs(Y[i]) < 124:
            if X[i] < 226 - 40 * tilt or Y[i] < 8:
                OnMap[i] = 1


def focus_alert():
    focus = opening
    if warning > 0:
        focus = danger
    if focus == 0:
        focus = ports
    if focus > 0:
        center_airport()


def center_airport():
    prepare_move()
    goalX = WorldX[focus]
    goalY = WorldY[focus]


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
    # Leave the floating tools clear without losing access to edge dots.
    if tilt > 0 and edgeX > 193 and edgeY > 8:
        edgeX = edgeX - (edgeX - 193) * tilt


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
    if abs(mx) > 180 or abs(my) > 113:
        near = 12 * 12
        i = 0
        for _ in range(ports):
            i += 1
            if OnMap[i] == 0:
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
    if apex > 0.25:
        segments = 12
        if apex < 36:
            segments = 8
        if apex < 18:
            segments = 6


def sort_islands():
    # Panning translates every depth by the same amount. Only yaw and
    # the region change the relative order of the sixteen islands.
    sortedAt = yaw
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


def project_land():
    # All islands stay in world space. The six sets of contour offsets can be
    # shared and cached across frames, even when the view is being panned.
    cachedYaw = yaw
    cachedPitch = elevation
    cachedZoom = magnify
    clear(MapDX)
    clear(MapDY)
    p = 0
    for _ in range(countof(LandX)):
        p += 1
        append(MapDX, (LandX[p] * east - LandY[p] * north) * magnify)
        append(
            MapDY,
            ((LandX[p] * north + LandY[p] * east) * foreshorten + LandZ[p] * rise)
            * magnify,
        )
    brush = (
        4
        * magnify
        * foreshorten
        / sqrt(east * east + north * north * foreshorten * foreshorten)
        + 1
    )


def relief():
    wear("sea")
    goto(0, 0)
    stamp()
    if not sortedAt == yaw:
        sort_islands()
    if (
        not cachedYaw == yaw
        or not cachedPitch == elevation
        or not cachedZoom == magnify
    ):
        project_land()
    k = 0
    for _ in range(16):
        k += 1
        island = Order[k]
        baseX = X[island]
        baseY = Y[island]
        if abs(baseX) < 240 + 99 * magnify and abs(baseY) < 141 + 99 * magnify:
            landform = (island + region) % 6
            p = IslandStart[landform + 1]
            run = landform * 11
            paint("#214359")
            draw_contour()
            paint("#19374c")
            fill_contour()
            paint("#376479")
            draw_contour()
            paint("#1e4356")
            fill_contour()
            paint("#32586a")
            draw_contour()
            paint("#245264")
            fill_contour()
            paint("#386978")
            draw_contour()
            paint("#2d626d")
            fill_contour()
            paint("#427b80")
            draw_contour()
            paint("#417e80")
            fill_contour()
            paint("#579390")
            draw_contour()


def draw_contour():
    run += 1
    width(1)
    p += 1
    native_goto(baseX + MapDX[p], baseY + MapDY[p])
    lower()
    for _ in range(Runs[run]):
        p += 1
        native_goto(baseX + MapDX[p], baseY + MapDY[p])
    lift()


def fill_contour():
    run += 1
    width(brush)
    for _ in range(Runs[run]):
        p += 1
        native_goto(baseX + MapDX[p], baseY + MapDY[p])
        lower()
        p += 1
        native_goto(baseX + MapDX[p], baseY + MapDY[p])
        lift()
