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
    clear(EdgePosX)
    clear(EdgePosY)
    clear(EdgeAim)
    clear(Clockwise)
    clear(Counterclockwise)
    for _ in range(24):
        append(EdgePosX, 0)
        append(EdgePosY, 0)
        append(EdgeAim, 0)
        append(Clockwise, 0)
        append(Counterclockwise, 0)
        append(Depth, 0)
        append(Order, 0)
        append(OnMap, 0)
    map_sites()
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
    if goalZoom < minZoom:
        goalZoom = minZoom
    if goalZoom > 1.8:
        goalZoom = 1.8


def home_view():
    prepare_move()
    goalOrbit = 0
    goalPitch = 45
    goalX = 0
    goalY = 0
    goalZoom = 1
    if ports - sectors > 8:
        # Leave the alert row below the southernmost compact marker.
        goalZoom = 0.52
        goalY = -27


def start_bounds():
    boundsCount = 1
    minX = WorldX[boundsIndex]
    maxX = minX
    minY = WorldY[boundsIndex]
    maxY = minY


def extend_bounds():
    boundsCount += 1
    if minX > WorldX[boundsIndex]:
        minX = WorldX[boundsIndex]
    if maxX < WorldX[boundsIndex]:
        maxX = WorldX[boundsIndex]
    if minY > WorldY[boundsIndex]:
        minY = WorldY[boundsIndex]
    if maxY < WorldY[boundsIndex]:
        maxY = WorldY[boundsIndex]


def frame_bounds():
    # Reserve space for the inspector tools and the bottom tip at any tilt.
    prepare_move()
    goalOrbit = 0
    goalPitch = 52
    goalZoom = 0.9
    frameWidth = 368
    frameHeight = 202
    if boundsCount == 2:
        # A close-up of a new connection also needs the edge lane.
        frameWidth = 350
        frameHeight = 158
    if (maxX - minX) * goalZoom > frameWidth:
        goalZoom = frameWidth / (maxX - minX)
    if (maxY - minY) * goalZoom > frameHeight:
        goalZoom = frameHeight / (maxY - minY)
    if goalZoom < minZoom:
        goalZoom = minZoom
    goalX = (minX + maxX) / 2 + 13 / goalZoom
    goalY = (minY + maxY) / 2 - 9 / goalZoom
    if goalX > rightLimit:
        goalX = rightLimit
    if goalY < lowerLimit:
        goalY = lowerLimit


def fit():
    if sectors == 0:
        home_view()
    else:
        boundsIndex = 1
        start_bounds()
        for _ in range(ports - 1):
            boundsIndex += 1
            extend_bounds()
        frame_bounds()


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
    if magnify < minZoom:
        magnify = minZoom
    if magnify > 1.8:
        magnify = 1.8
    if camX > rightLimit:
        camX = rightLimit
        driftX = 0
    if camX < leftLimit:
        camX = leftLimit
        driftX = 0
    if camY > upperLimit:
        camY = upperLimit
        driftY = 0
    if camY < lowerLimit:
        camY = lowerLimit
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
    overview = 0
    if magnify < 0.46:
        overview = 1
    if magnify < 0.77 or elevation < 38:
        compact = 1
    east = cos(yaw)
    north = sin(yaw)
    foreshorten = sin(elevation)
    rise = cos(elevation)
    if tilt == 0:
        rise = 0
    i = 0
    clipped = 0
    for _ in range(16 + sectors):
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
        if not i > ports and OnMap[i] == 0:
            clipped = 1
    if sectors > 0 and clipped == 1:
        # Traffic updates do not change the order of airports on the rim.
        if (
            not edgePorts == ports
            or not edgeCamX == camX
            or not edgeCamY == camY
            or not edgeZoom == magnify
            or not edgeTilt == tilt
            or not edgeYaw == yaw
            or not edgePitch == elevation
            or not edgeNotice == Motion[47]
        ):
            arrange_edges()
        else:
            i = 0
            for _ in range(countof(Offscreen)):
                i += 1
                OnMap[Offscreen[i]] = 0
    else:
        edgePorts = 0
        clear(Offscreen)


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
    if goalZoom < 0.52:
        goalZoom = 0.8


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
        scale = 100 - 53 * distant
        stamp()
        scale = 100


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
        scale = 100 - 36 * distant
        stamp()
        scale = 100


# Give the off-screen airports distinct, selectable positions even when the
# entire network is in the same direction. Unwrap the chart boundary into
# one loop. Distribute neighboring dots equally in both directions.
def arrange_edges():
    edgePorts = ports
    edgeCamX = camX
    edgeCamY = camY
    edgeZoom = magnify
    edgeTilt = tilt
    edgeYaw = yaw
    edgePitch = elevation
    edgeNotice = Motion[47]
    edgeBottom = 126 - 25 * Motion[47]
    sideHeight = 126 + edgeBottom
    edgeRight = 227 - 34 * tilt
    topWidth = 227 + edgeRight
    perimeter = topWidth + sideHeight * 2 + 454
    clear(Offscreen)
    clear(EdgeOrder)
    # When dots are needed, separate them from gauges and pointer targets.
    # At Fit the entire network can use the full chart.
    margin = 28
    if compact == 1:
        margin = 25
    if overview == 1:
        margin = 18
    i = 0
    for _ in range(ports):
        i += 1
        if (
            X[i] < margin - 227
            or X[i] > edgeRight - margin
            or Y[i] < margin - edgeBottom
            or Y[i] > 126 - margin
        ):
            OnMap[i] = 0
        if OnMap[i] == 0:
            append(Offscreen, i)
            append(EdgeOrder, 0)
            directionX = abs(X[i]) / 227
            if X[i] > 0 and Y[i] > 0:
                directionX = X[i] / edgeRight
            directionY = abs(Y[i]) / 126
            if Y[i] < 0:
                directionY = abs(Y[i]) / edgeBottom
            if directionY > directionX:
                if Y[i] > 0:
                    EdgeAim[i] = 227 + X[i] / directionY
                else:
                    EdgeAim[i] = topWidth + sideHeight + 227 - X[i] / directionY
            else:
                if X[i] > 0:
                    EdgeAim[i] = topWidth + 126 - Y[i] / directionX
                else:
                    EdgeAim[i] = perimeter - 126 + Y[i] / directionX
    edgeCount = countof(Offscreen)
    edgeIndex = 0
    for _ in range(edgeCount):
        edgeIndex += 1
        i = Offscreen[edgeIndex]
        edgeRank = 1
        edgeOther = 0
        for _ in range(edgeCount):
            edgeOther += 1
            j = Offscreen[edgeOther]
            if EdgeAim[j] < EdgeAim[i] or (EdgeAim[j] == EdgeAim[i] and j < i):
                edgeRank += 1
        EdgeOrder[edgeRank] = i
    # The second lap carries spacing through the top-left corner. Averaging
    # both sweeps keeps isolated dots precisely on their original bearing.
    forward = 0 - perimeter
    backward = 2 * perimeter
    for _ in range(2):
        edgeIndex = 0
        for _ in range(edgeCount):
            edgeIndex += 1
            i = EdgeOrder[edgeIndex]
            j = EdgeOrder[edgeCount + 1 - edgeIndex]
            forward += 18
            backward += -18
            if forward < EdgeAim[i]:
                forward = EdgeAim[i]
            if backward > EdgeAim[j]:
                backward = EdgeAim[j]
            Clockwise[i] = forward
            Counterclockwise[j] = backward
        forward = forward - perimeter
        backward += perimeter
    edgeIndex = 0
    for _ in range(edgeCount):
        edgeIndex += 1
        i = Offscreen[edgeIndex]
        distanceAround = ((Clockwise[i] + Counterclockwise[i]) / 2) % perimeter
        if distanceAround < topWidth:
            EdgePosX[i] = distanceAround - 227
            EdgePosY[i] = 126
        else:
            if distanceAround < topWidth + sideHeight:
                edgeY = 126 - (distanceAround - topWidth)
                edgeX = edgeRight
                if edgeY < 0:
                    edgeX = edgeRight - edgeY * tilt
                    if edgeX > 227:
                        edgeX = 227
                EdgePosX[i] = edgeX
                EdgePosY[i] = edgeY
            else:
                if distanceAround < topWidth + sideHeight + 454:
                    EdgePosX[i] = 227 - (distanceAround - topWidth - sideHeight)
                    EdgePosY[i] = 0 - edgeBottom
                else:
                    EdgePosX[i] = -227
                    EdgePosY[i] = 126 - (perimeter - distanceAround)


def edge_position():
    if sectors > 0:
        edgeX = EdgePosX[i]
        edgeY = EdgePosY[i]
    else:
        ratio = abs(X[i]) / 227
        if abs(Y[i]) / 126 > ratio:
            ratio = abs(Y[i]) / 126
        edgeX = X[i] / ratio
        edgeY = Y[i] / ratio
        if edgeY < -126 + 25 * Motion[47]:
            edgeY = -126 + 25 * Motion[47]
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


def find_edge():
    # Use the drawn dot instead of the projected airport outside the map.
    focus = 0
    if abs(mx) > 180 or abs(my) > 113 or my < -88:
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


def pick_edge():
    find_edge()
    if focus > 0:
        center_airport()


def edge_label():
    find_edge()
    if focus > 0:
        i = focus
        edge_position()
        goto(edgeX * 0.85, edgeY * 0.82)
        wear(join("code", Site[i]))
        stamp()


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
    # the chart change the relative order of the islands.
    sortedAt = yaw
    candidate = 0
    for _ in range(16 + sectors):
        candidate += 1
        rank = 1
        other = 0
        for _ in range(16 + sectors):
            other += 1
            if Depth[other] > Depth[candidate] or (
                Depth[other] == Depth[candidate] and other < candidate
            ):
                rank += 1
        Order[rank] = candidate


def project_land():
    # Cache each contour once for the current orientation and zoom. Skip
    # locked geography so the original chart pays no extra projection cost.
    cachedYaw = yaw
    cachedPitch = elevation
    cachedZoom = magnify
    clear(MapDX)
    clear(MapDY)
    clear(MapStart)
    shape = 0
    for _ in range(countof(IslandStart)):
        shape += 1
        append(MapStart, countof(MapDX))
        if shape < 7 or Owned[shape - 6] > 0:
            p = IslandStart[shape]
            lastPoint = countof(LandX)
            if shape < countof(IslandStart):
                lastPoint = IslandStart[shape + 1]
            for _ in range(lastPoint - p):
                p += 1
                append(MapDX, (LandX[p] * east - LandY[p] * north) * magnify)
                append(
                    MapDY,
                    (
                        (LandX[p] * north + LandY[p] * east) * foreshorten
                        + LandZ[p] * rise
                    )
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
    for _ in range(16 + sectors):
        k += 1
        island = Order[k]
        baseX = X[island]
        baseY = Y[island]
        if abs(baseX) < 240 + 99 * magnify and abs(baseY) < 141 + 99 * magnify:
            landform = (Site[island] + region) % 6
            if Site[island] > 16:
                landform = Site[island] - 11
            p = MapStart[landform + 1]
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
            if landform > 5 and landform < 9:
                paint("#29536e")
            if landform > 10:
                paint("#415c5b")
            fill_contour()
            paint("#386978")
            draw_contour()
            paint("#2d626d")
            if landform > 5 and landform < 9:
                paint("#39738b")
            if landform > 10:
                paint("#706f58")
            fill_contour()
            paint("#427b80")
            draw_contour()
            paint("#417e80")
            if landform > 5 and landform < 9:
                paint("#7dabc1")
            if landform > 10:
                paint("#b69e6c")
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
