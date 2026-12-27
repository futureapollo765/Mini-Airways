# Source for Dispatch. Each function becomes a Scratch custom block.
# Lists are one-based. The green flag starts a local career.
def start():
    hide()
    lift()
    conceal(SaveCode)
    clear(SaveCode)
    start_checkpoints()
    token = ""
    reduced = 0
    previous = -1
    still = 0
    previousRegion = 0
    flyby = 0.44

    pressScale = 100
    pressVelocity = 0
    notice = -1
    pulse = 0
    career = 0
    best = 0
    # Never initialize the cloud from a green flag or a save. Retain this
    # session's high-water mark, but recheck the feed before any new writes.
    earnedBest = 0
    retryRecord = 0
    cloudSample = 0
    cloudSince = clock
    cloudStarted = clock
    lastSubmission = clock - 8
    High = 0
    second = 0
    third = 0
    labels = 1
    sound = 1
    requestedSong = -1
    broadcast("Play music")
    replay = 0
    messageTime = 0
    reset_badges()
    reset_motion()
    toolDown = 0
    region = 1
    mode = 10
    held = 0
    captured = 0
    tap = 0
    keyheld = 0
    last = clock
    while True:
        frame()
        if mode == 14 and answerReady == 1:
            answerReady = 0
            token = reply
            if length(token) == 0:
                mode = 13
            else:
                decode()
                if valid == 1:
                    checkpoint()


def on_read_code():
    # Waiting for text must not stop the flights behind the load card.
    # Hand the answer back to the frame loop to decode between redraws.
    ask("Paste an MA1 or MA2 save code. Leave blank to cancel.")
    answerReady = 1


def frame():
    dt = clock - last
    last = clock
    if dt > 0.15:
        dt = 0.15
    if dt < 0:
        dt = 0
    realTime = dt
    still += dt
    if not nowPlaying == lastSong:
        lastSong = nowPlaying
        still = 0
    if held == 1 or tap == 1 or captured > 0 or down or key("any"):
        still = 0
    if not pointerX == mx or not pointerY == my or abs(driftX) + abs(driftY) > 0.2:
        still = 0
    pointerX = mx
    pointerY = my
    if messageTime > 0 and not messageTime > dt:
        still = 0
    if messageTime > 0:
        messageTime = messageTime - dt
    if space():
        if keyheld == 0 and mode == 1:
            paused = 1 - paused
        keyheld = 1
    else:
        keyheld = 0
    if key("m"):
        if mapKey == 0 and held == 0:
            if mode == 1:
                open_sectors()
            else:
                if mode == 20:
                    mode = 1
        mapKey = 1
    else:
        mapKey = 0
    if down:
        if held == 0:
            aimed = chosen
            held = 1
            if mode == 1:
                hit_test()
                start_drag()
                if chosen == 0:
                    chosen = hit
        if mode == 1:
            drag_camera()
    else:
        # A completed tap can be shorter than the time to draw the world.
        if tap == 1 and held == 0:
            held = 1
            aimed = chosen
            dragMap = 0
            moving = 0
        if captured > 0 and mode == 1 and toolDown == 0:
            # A remembered quick tap must not replace an actual drag source
            # if its invisible input target lagged behind a moving camera.
            if chosen == 0:
                chosen = captured
            held = 1
        captured = 0
        if held == 1:
            if mode == 1 and chosen == 0 and dragMap == 1:
                drag_camera()
            held = 0
            if moving == 0 or not mode == 1 or chosen > 0 and aimed == 0:
                release()
            moving = 0
            dragMap = 0
            toolDown = 0
    tap = 0
    if mode == 1 and paused == 0 and reroute == 0:
        advance_time()
    world_record()
    if mode == 1:
        camera()
        if (paused == 0 and not elapsed < nextAuto) or (
            sectorSave == 1 and travel == 0
        ):
            try_checkpoint()
            sectorSave = 0
    else:
        driftX = 0
        driftY = 0
    if not previous == mode or not previousRegion == region:
        still = 0
    motion()
    # Pen persists without restamping every island or every page of a save.
    # Give the VM a redraw boundary on still frames without changing the ink.
    if still > 0.85 and ((mode == 1 and paused == 1) or (inPanel == 1 and spring == 0)):
        show()
        hide()
    else:
        draw()


def new_game():
    begin()
    checkpoint()


def begin():
    pickup = 0
    dropoff = 0
    camX = 0
    camY = 0
    orbit = 0
    pitch = 45
    view = 0
    magnify = 1
    directoryPage = 0
    clear(Growth)
    clear(Partner)
    clear(Connecting)
    clear(Transit)
    clear(X)
    clear(Y)
    clear(Waiting)
    clear(Capacity)
    clear(Gates)
    clear(Limit)
    clear(Alarm)
    clear(Queue)
    clear(Cargo)
    clear(From)
    clear(To)
    clear(Load)
    clear(Seats)
    clear(Progress)
    clear(Duration)
    clear(Change)
    clear(Cost)
    clear(Next)
    i = 0
    for _ in range(24):
        i += 1
        append(X, 0)
        append(Y, 0)
        append(Waiting, 0)
        append(Capacity, 60)
        append(Gates, 0)
        append(Limit, 3)
        append(Alarm, 0)
    for _ in range(576):
        append(Connecting, 0)
        append(Queue, 0)
        append(Cost, 9999)
        append(Next, 0)
    for _ in range(120):
        append(Partner, 0)
        append(Growth, 1)
        append(From, 0)
        append(To, 0)
        append(Load, 0)
        append(Seats, 24)
        append(Progress, 0)
        append(Duration, 0)
        append(Change, 0)
        for _ in range(24):
            append(Transit, 0)
            append(Cargo, 0)
    mode = 1
    ports = 2
    fleet = 4
    links = 4
    total = 4
    kits = 0
    halls = 0
    permits = 0
    week = 1
    day = 1
    elapsed = 0
    substep = 0
    nextDay = 14
    nextPort = 14
    spawn = 1
    seed = rand(1, 99999)
    if daily == 1:
        seed = floor(today) + 1
    if replay == 1:
        seed = initial
        replay = 0
    initial = seed
    deliveredVia = 0
    charters = 0
    charter = 0
    storm = 0
    curfew = 0
    score = 0
    # begin() also runs before restore. Only new final arrivals count.
    runPax = 0
    speed = 1
    opening = 0
    pulse = 0
    paused = 0
    chosen = 0
    reroute = 0
    message = 0
    messageTime = 10
    warning = 0
    generated = 6
    active = 0
    dirty = 0
    reset_sectors()
    reset_camera()
    Queue[2] = 3
    Queue[25] = 3
    Waiting[1] = 3
    Waiting[2] = 3


def hit_test():
    find_tool()
    hit = 0
    near = 26 * 26
    if compact == 1:
        near = 18 * 18
    if overview == 1:
        near = 12 * 12
    if toolHit > 0:
        near = 0
    h = 0
    for _ in range(ports):
        h += 1
        dx = mx - X[h]
        dy = my - Y[h]
        if OnMap[h] == 1 and dx * dx + dy * dy < near:
            hit = h
            near = dx * dx + dy * dy


def release():
    screen = mode
    if screen == 10 and abs(mx) < 107:
        if abs(my - 3) < 20:
            mode = 13
        if abs(my + 44) < 20:
            mode = 11
        if abs(my + 91) < 20:
            mode = 12
    if screen == 13:
        if abs(mx) < 106 and abs(my - 30) < 18:
            mode = 0
        if abs(mx) < 106 and abs(my + 14) < 18:
            mode = 14
            answerReady = 0
            broadcast("Read code")
        if abs(mx) < 106 and abs(my + 56) < 18:
            open_checkpoints()
        if abs(mx) < 58 and abs(my + 104) < 17:
            mode = 10
    if screen == 15 and abs(mx) < 58 and abs(my + 104) < 17:
        conceal(SaveCode)
        clear(SaveCode)
        token = ""
        mode = 6
    if screen == 15 and abs(mx - 122) < 57 and abs(my + 104) < 17:
        conceal(SaveCode)
        savePage = 1
        pageCount = ceiling(length(token) / 120)
        mode = 17
    if screen == 17 and abs(my + 104) < 17:
        if abs(mx + 120) < 57 and savePage > 1:
            savePage += -1
        if abs(mx - 120) < 57 and savePage < pageCount:
            savePage += 1
        if abs(mx) < 57:
            reveal(SaveCode)
            mode = 15
    if screen == 16 and abs(mx) < 58 and abs(my + 104) < 17:
        mode = 13
    if screen == 6 and abs(mx + 107) < 65 and abs(my - 4) < 15:
        save_game()
    if screen == 6 and abs(mx + 143) < 43 and abs(my - 102) < 14:
        open_checkpoints()
    if screen == 7 and abs(my + 48) < 17:
        if abs(mx + 61) < 101:
            autoSlot = 1
            autoFrom = 7
            resume_checkpoint()
        if abs(mx - 108) < 54:
            open_checkpoints()
    if screen == 20:
        sector_input()
    if screen == 21:
        checkpoint_input()
    if (screen == 11 and abs(mx) < 156 and abs(my - 70) < 16) or (
        screen == 6 and abs(mx - 144) < 35 and abs(my - 102) < 13
    ):
        musicFrom = screen
        mode = 19
    if screen == 19:
        if abs(my + 104) < 17:
            if abs(mx + 120) < 57:
                musicMuted = 1 - musicMuted
                broadcast("Music volume")
            if abs(mx) < 57:
                mode = musicFrom
            if abs(mx - 120) < 57:
                requestedSong = 0
                broadcast("Play music")
        if abs(mx) < 152 and my > -73 and my < 59:
            requestedSong = floor((59 - my) / 22) + 1
            broadcast("Play music")
    if screen == 11 and abs(mx) < 156:
        if abs(my - 31) < 18:
            labels = 1 - labels
        if abs(my + 11) < 18:
            sound = 1 - sound
            chime()
        if abs(my + 53) < 18:
            reduced = 1 - reduced
    if screen == 11 and abs(mx) < 57 and abs(my + 104) < 17:
        mode = 10
    if screen == 12 and abs(mx) < 57 and abs(my + 52) < 17:
        mode = 10
    if screen == 0 and abs(mx + 151) < 33 and abs(my - 125) < 12:
        mode = 10
    if screen == 8 and abs(my + 104) < 17 and abs(mx) < 57:
        mode = 0
    if screen == 9:
        if abs(my + 104) < 17:
            if abs(mx) < 57:
                mode = 6
            if abs(mx - 120) < 57 and total - links > (directoryPage + 1) * 20:
                directoryPage += 1
            if abs(mx + 120) < 57 and directoryPage > 0:
                directoryPage += -1
        else:
            selecting = 1
            directory()
            selecting = 0
    if screen == 0:
        if abs(my + 117) < 12 and abs(mx - 138) < 34:
            mode = 8
        if abs(my + 9) < 37 and abs(mx) > 100 and abs(mx) < 174:
            if mx > 0:
                region = region % 8 + 1
            else:
                region = (region + 6) % 8 + 1
        if abs(my + 77) < 17:
            if abs(mx - 95) < 59:
                daily = 1
                region = floor(today) % 8 + 1
                new_game()
            if abs(mx + 69) < 83:
                if not career < Unlock[region]:
                    daily = 0
                    new_game()
                else:
                    message = 8
                    messageTime = 3
    if screen == 1:
        chart_input()
    if screen == 2:
        terminal_actions()
        if abs(my + 104) < 17 and abs(mx) < 57:
            mode = 1
        if abs(my + 62) < 17:
            if abs(mx + 120) < 57:
                chosen = terminal
                mode = 1
            if abs(mx) < 57 and hallState == 1:
                halls += -1
                Capacity[terminal] = Capacity[terminal] + 30
                upgraded()
            if abs(mx - 120) < 57 and gateState == 1:
                permits += -1
                Limit[terminal] = Limit[terminal] + 1
                upgraded()
    if screen == 6 and abs(my - 4) < 12 and abs(mx - 103) < 64:
        reduced = 1 - reduced
    if screen == 6 and abs(my + 39) < 17:
        if abs(mx + 120) < 57:
            labels = 1 - labels
        if abs(mx) < 57:
            sound = 1 - sound
        if abs(mx - 120) < 57:
            directoryPage = 0
            mode = 9
    if screen == 3:
        service_actions()
        if abs(my + 104) < 17 and abs(mx + 120) < 57:
            if Partner[service] > 0:
                service = Partner[service]
            else:
                if planeState == 1:
                    add_plane()
        if abs(my + 104) < 17 and abs(mx - 120) < 57:
            if Partner[service] > 0:
                if recallState == 1:
                    Change[Partner[service]] = -2
                    message = 19
                    messageTime = 3
                    mode = 1
            else:
                directoryPage = 0
                mode = 9
        if abs(my + 104) < 17 and abs(mx) < 57:
            mode = 1
        if abs(my + 62) < 17:
            if abs(mx + 120) < 57 and seatState == 1:
                Seats[service] = Seats[service] + 12
                kits += -1
                upgraded()
            if abs(mx) < 57 and redirectState == 1:
                chosen = To[service]
                reroute = service
                mode = 1
            if abs(mx - 120) < 57:
                if Partner[service] > 0:
                    Change[Partner[service]] = -1
                Change[service] = -1
                message = 9
                messageTime = 4
                mode = 1
    if screen == 4:
        if abs(abs(mx) - 89) < 83 and abs(my - 18) < 36:
            if mx < 0:
                fleet += 1
            else:
                permits += 1
            mode = 1
        if abs(abs(mx) - 89) < 83 and abs(my + 64) < 36:
            if mx < 0:
                halls += 1
            else:
                kits += 1
            mode = 1
    if (screen == 5 or screen == 18 or screen == 22) and abs(my + 104) < 17:
        if abs(mx) < 57:
            mode = 1
        if screen == 5 and abs(mx - 120) < 57:
            mode = 18
        if screen == 5 and abs(mx + 120) < 57:
            mode = 22
        if screen == 22 and abs(mx - 120) < 57:
            mode = 5
        if screen == 18 and abs(mx + 120) < 57:
            mode = 5
    if (screen == 6 or screen == 7) and abs(my + 90) < 17:
        if abs(mx - 60) < 57:
            if screen == 6:
                # A player can edit the entire network without unpausing.
                try_checkpoint()
                record()
            mode = 10
            messageTime = 0
        if abs(mx + 60) < 57:
            if screen == 7:
                replay = 1
                new_game()
            else:
                mode = 1


def chart_input():
    hit_test()
    # Claim tool presses and releases before map or airport hit testing.
    if toolHit > 0 or toolDown > 0:
        if toolHit > 0 and (toolDown == toolHit or toolDown == 0 and chosen == 0):
            if toolHit == 1:
                panMode = 0
            if toolHit == 2:
                panMode = 1
            if toolHit == 3:
                fit()
        if aimed == 0:
            chosen = 0
    else:
        chart_commands()


def chart_commands():
    if my > 140:
        chosen = 0
        reroute = 0
        if abs(mx + 91) < 20:
            flip_view()
        if abs(mx - 56) < 20:
            fit()
        if abs(mx - 108) < 22:
            paused = 1 - paused
        if abs(mx - 155) < 22:
            speed = 4 - speed
        if abs(mx - 204) < 22:
            mode = 6
    else:
        if my < -138:
            if abs(mx - 22) < 16:
                factor = 1 / 1.25
                change_zoom()
            if abs(mx - 56) < 16:
                factor = 1.25
                change_zoom()
            if abs(mx - 100) < 26:
                focus_alert()
            if abs(mx - 157) < 29:
                open_sectors()
            if abs(mx - 212) < 25:
                mode = 5
        else:
            if chosen > 0:
                if hit == 0:
                    pick_edge()
                    hit = focus
                if hit > 0:
                    if hit == chosen:
                        if reroute == 0:
                            terminal = hit
                            mode = 2
                    else:
                        connect()
                chosen = 0
                reroute = 0
            else:
                if hit > 0:
                    terminal = hit
                    mode = 2
                else:
                    pick_edge()
                    if focus == 0:
                        pick_route()


def pick_route():
    r = 0
    near = 15 * 15
    for _ in range(active):
        r += 1
        if From[r] > 0:
            dx = (X[From[r]] + X[To[r]]) / 2 - mx
            arc_height()
            dy = (Y[From[r]] + Y[To[r]]) / 2 + apex - my
            if dx * dx + dy * dy < near:
                service = r
                mode = 3
                near = dx * dx + dy * dy
    if mode == 1:
        pick_line()


def connect():
    messageTime = 3
    message = 11
    slot = 0
    r = 0
    for _ in range(active):
        r += 1
        if From[r] == 0:
            slot = r
        if (From[r] == hit and To[r] == chosen) or (From[r] == chosen and To[r] == hit):
            message = 2
    if not (Gates[hit] < Limit[hit]) or (
        reroute == 0 and not (Gates[chosen] < Limit[chosen])
    ):
        message = 4
    if reroute == 0 and (fleet < 1 or links < 1):
        message = 3
    if message == 11:
        if reroute > 0:
            Change[reroute] = hit
        else:
            if slot == 0:
                active += 1
                slot = active
            Badges[1] = 1
            chime()
            fleet += -1
            links += -1
            From[slot] = chosen
            To[slot] = hit
            Gates[chosen] = Gates[chosen] + 1
            Gates[hit] = Gates[hit] + 1
            r = slot
            measure()
            Change[r] = 0
            Growth[r] = 0
            Progress[r] = -1
            dirty = 1
            # Save the first connections with the new sector, without
            # consuming an extra slot while the player is still planning.
            if (
                paused == 1
                and elapsed == lastExpansion
                and (chosen == opening or hit == opening)
            ):
                sectorSave = 1
            messageTime = 0


def measure():
    dx = WorldX[To[r]] - WorldX[From[r]]
    dy = WorldY[To[r]] - WorldY[From[r]]
    Duration[r] = round(sqrt(dx * dx + dy * dy) * 1000 / 17) / 1000
    # Long-haul aircraft cruise faster outside the original region. Retain
    # exact legacy timings for every flight between the original sites.
    if Site[To[r]] > 16 or Site[From[r]] > 16:
        Duration[r] = round(sqrt(dx * dx + dy * dy) * 1000 / 38) / 1000


def plan():
    # Weighted all-pairs shortest paths with a turnaround cost.
    i = 0
    for _ in range(576):
        i += 1
        Cost[i] = 9999
        Next[i] = 0
    i = 0
    for _ in range(active):
        i += 1
        if From[i] > 0:
            u = (From[i] - 1) * 24 + To[i]
            v = (To[i] - 1) * 24 + From[i]
            Cost[u] = Duration[i] + 1
            Cost[v] = Duration[i] + 1
            Next[u] = To[i]
            Next[v] = From[i]
    k = 0
    for _ in range(ports):
        k += 1
        i = 0
        for _ in range(ports):
            i += 1
            u = (i - 1) * 24 + k
            if Cost[u] < 9999 and not i == k:
                j = 0
                for _ in range(ports):
                    j += 1
                    v = (k - 1) * 24 + j
                    w = (i - 1) * 24 + j
                    if not i == j and Cost[u] + Cost[v] < Cost[w]:
                        Cost[w] = Cost[u] + Cost[v]
                        Next[w] = Next[u]
    dirty = 0


def board():
    origin = From[r]
    j = 0
    for _ in range(ports):
        j += 1
        q = (origin - 1) * 24 + j
        if Next[q] == To[r] and Queue[q] > 0:
            count = Queue[q]
            if count > Seats[r] - Load[r]:
                count = Seats[r] - Load[r]
            c = (r - 1) * 24 + j
            via = Connecting[q]
            if via > count:
                via = count
            Transit[c] = via
            Connecting[q] = Connecting[q] - via
            Cargo[c] = count
            Load[r] = Load[r] + count
            Queue[q] = Queue[q] - count
            Waiting[origin] = Waiting[origin] - count


def land():
    origin = From[r]
    dest = To[r]
    j = 0
    for _ in range(ports):
        j += 1
        c = (r - 1) * 24 + j
        if Cargo[c] > 0:
            if j == dest:
                deliveredVia += Transit[c]
                if deliveredVia > 0:
                    Badges[2] = 1
                score += Cargo[c]
                if expansion == 0 and sectors < 8:
                    expansion_status()
                    if expansion == 1:
                        message = 23
                        messageTime = 5
                runPax += Cargo[c]
                if runPax > earnedBest:
                    earnedBest = runPax
                if score > 999:
                    Badges[4] = 1
                career += Cargo[c]
                if score > best:
                    best = score
            else:
                q = (dest - 1) * 24 + j
                Connecting[q] = Connecting[q] + Cargo[c]
                Queue[q] = Queue[q] + Cargo[c]
                Waiting[dest] = Waiting[dest] + Cargo[c]
            Transit[c] = 0
            Cargo[c] = 0
    if charter > 0 and origin == pickup and dest == dropoff and Load[r] > 0:
        charters += 1
        kits += 1
        charter = 0
        Badges[3] = 1
        chime()
        message = 15
        messageTime = 4
    Load[r] = 0
    # Preserve the part of this step spent on the ground after landing.
    Progress[r] = round((Progress[r] - Duration[r]) * 1000) / 1000 - 1
    From[r] = dest
    To[r] = origin
    if Change[r] < 0:
        From[r] = 0
        To[r] = 0
        if Partner[r] > 0:
            Partner[Partner[r]] = 0
            Partner[r] = 0
        else:
            Gates[origin] = Gates[origin] - 1
            Gates[dest] = Gates[dest] - 1
            links += 1
        fleet += 1
        kits += (Seats[r] - 24) / 12
        Seats[r] = 24
        dirty = 1
    if Change[r] > 0:
        target = Change[r]
        ok = 1
        i = 0
        for _ in range(active):
            i += 1
            if (From[i] == dest and To[i] == target) or (
                From[i] == target and To[i] == dest
            ):
                ok = 0
        if ok == 1 and Gates[target] < Limit[target]:
            Gates[origin] = Gates[origin] - 1
            Gates[target] = Gates[target] + 1
            To[r] = target
            measure()
            Growth[r] = 0
            dirty = 1
        else:
            message = 4
            messageTime = 3
    Change[r] = 0


def advance_time():
    # Use the same simulation ticks at 1x and 3x on fast and slow players.
    # Keep the fraction for interpolating flights and saving between ticks.
    tickNumber = floor(elapsed * 10 + 0.000001)
    stepCount = floor((elapsed + realTime * speed) * 10 + 0.000001) - tickNumber
    substep = elapsed + realTime * speed - (tickNumber + stepCount) / 10
    dt = 0.1
    for _ in range(stepCount):
        if mode == 1:
            tickNumber += 1
            elapsed = tickNumber / 10
            simulate()
    if not mode == 1:
        substep = 0
    elapsed = tickNumber / 10 + substep


def simulate():
    if charter > 0:
        charter = round((charter - dt) * 10) / 10
        if not charter > 0:
            message = 16
            messageTime = 3
    if not elapsed < nextDay:
        day += 1
        nextDay += 14
        storm = 0
        curfew = 0
        if day == 4 and week > 1:
            storm = seed % ports + 1
        if day == 6:
            curfew = seed % ports + 1
        if day == 2 and week > 1:
            pickup = seed % ports + 1
            dropoff = (pickup + floor(seed / 10) % (ports - 1)) % ports + 1
            charter = 65
        if day > 7:
            day = 1
            week += 1
            bonus = 2
            if week > 5:
                Badges[6] = 1
            if week > 6:
                bonus = 1
            links += bonus
            fleet += bonus
            total += bonus
            chime()
            mode = 4
            chosen = 0
            reroute = 0
    coreCount = ports - sectors
    if not elapsed < nextPort and coreCount < 16 and not (coreCount == 8 and week < 4):
        ports += 1
        opening = ports
        pulse = 0
        if coreCount == 7:
            Badges[5] = 1
        chime()
        nextPort += 42
        if coreCount > 6:
            nextPort = elapsed + 68
        message = 5
        messageTime = 4
    spawn = round((spawn - dt) * 1000) / 1000
    if not spawn > 0:
        interval = 1.7 / (1 + (week - 1) * 0.16)
        if ports > 8:
            interval = 1.84 - (ports - 9) * 0.04
            if ports > 16:
                # More destinations already increase demand on every wave.
                interval = 1.56
            if week > 10:
                interval = interval / (1 + (week - 10) * 0.08)
        # Every wave generates one passenger per airport. Spread the waves
        # on the larger charts to allow time for extra transfer legs.
        interval = interval * (1 + sectors * 0.12)
        if interval < 0.32:
            interval = 0.32
        spawn += round(interval * 1000) / 1000
        generated += ports
        i = 0
        for _ in range(ports):
            i += 1
            seed = seed * 16807 % 2147483647
            j = seed % (ports - 1) + 1
            if not j < i:
                j += 1
            q = (i - 1) * 24 + j
            Queue[q] = Queue[q] + 1
            Waiting[i] = Waiting[i] + 1
    if dirty == 1:
        plan()
    r = 0
    for _ in range(active):
        r += 1
        if From[r] > 0:
            advance = dt
            if From[r] == curfew and Progress[r] < 0:
                advance = 0
            if To[r] == storm or From[r] == storm:
                advance = advance * 0.55
            nextProgress = round((Progress[r] + advance) * 1000) / 1000
            if Progress[r] < 0 and not nextProgress < 0:
                if dirty == 1:
                    plan()
                board()
            Progress[r] = nextProgress
            if not Progress[r] < Duration[r]:
                land()
    warning = 0
    i = 0
    for _ in range(ports):
        i += 1
        if Waiting[i] < Capacity[i]:
            Alarm[i] = 0
        else:
            Alarm[i] = round((Alarm[i] + dt) * 10) / 10
            if Alarm[i] > warning:
                warning = Alarm[i]
                danger = i
            if not Alarm[i] < 20 and not mode == 7:
                record()
                mode = 7


def measure_number():
    # Keep alignment and stamp count in sync for one to seven digits.
    value = round(value)
    places = length(value)
    if places > 7:
        places = 7


def stamp_number():
    for _ in range(places):
        goto(px, py)
        wear(join("d", value % 10))
        stamp()
        value = floor(value / 10)
        px += -8 * scale / 100


def number():
    measure_number()
    stamp_number()


def centered_number():
    measure_number()
    px += 4 * (places - 1) * scale / 100
    stamp_number()


def draw():
    lastArt = ""
    lastHeading = -999
    lastAlpha = -999
    lastSize = -999
    # The first full-size, opaque home or sea stamp hides the Stage thumbnail.
    # Each screen redraws in one frame, including the first green-flag frame.
    erase()
    show()
    zoom = 100
    alpha = 0
    offsetY = 0
    offsetX = 0
    turn(90)
    goto(0, 0)
    if mode == 1 or inPanel == 1:
        draw_world()
        if sheet > 0:
            # Keep the exact chart under a modal through entry and exit.
            # Drawing the outgoing sheet never changes the input mode.
            goto(0, 0)
            alpha = 100 - 70 * sheet * (2 - sheet)
            wear("shade")
            stamp()
            page = lastPanel
            alpha = 100 * (1 - sheet) * (1 - sheet)
            zoom = 94 + 6 * sheet
            offsetY = -10 * (1 - sheet)
            if swapping == 1 and inPanel == 1:
                alpha += (100 - alpha) * 0.75 * spring
                zoom = zoom - 3 * spring
                offsetY = offsetY - 5 * spring
            draw_page()
    else:
        # Flights and the island chart stay in Stage coordinates. Only the
        # foreground card participates in entry springs and region slides.
        menu_sky()
        zoom = 100 - 4 * spring
        alpha = 80 * spring
        page = mode
        draw_page()
    hide()


def draw_world():
    relief()
    airspace()
    # The toolbar masks the lower edge of an arriving or departing tip.
    advisories()
    goto(0, 0)
    wear("hud")
    stamp()
    instruments()
    if tilt > 0:
        map_tools()


def region_card():
    # The chart moves between stationary hit targets. Restore the parent
    # transform before stamping the chevrons or any of the other controls.
    goto(0, -9)
    cardAlpha = alpha
    # Exchange the artwork at its dimmest point, so two region names never
    # overlap. Both directions meet at the same scale and position.
    dip = 4 * Motion[29] * (1 - Motion[29])
    offsetX = slideStart * dip * (1 - 2 * Motion[29])
    alpha += (100 - cardAlpha) * 0.84 * dip * dip
    scale = 100 - 4 * dip
    if Motion[29] > 0.5:
        wear(join("menu", oldRegion))
    else:
        wear(join("menu", region))
    stamp()
    alpha = cardAlpha
    scale = 100
    offsetX = 0
    wear("pickerArrows")
    stamp()


def draw_page():
    if page == 22:
        wear("growthGuide")
        stamp()
    if page == 20:
        sector_page()
    if page == 21:
        checkpoint_page()
    if page == 10:
        home()
    if page == 11:
        wear("settings")
        stamp()
        goto(21, 70)
        wear(join("song", nowPlaying * (1 - musicMuted)))
        stamp()
        settings_switches()
    if page == 19:
        wear("music")
        stamp()
        goto(0, 70 - 22 * Motion[30])
        wear(join("playing", musicMuted))
        stamp()
        goto(0, 0)
        wear("titles")
        stamp()
        goto(-120, -104)
        wear(join("mute", musicMuted))
        stamp()
    if page == 13:
        wear("choose")
        stamp()
    if page == 14:
        wear("load")
        stamp()
    if page == 15:
        wear("save")
        stamp()
    if page == 17:
        show_page()
    if page == 16:
        wear("invalid")
        stamp()
    if page == 12:
        wear("about")
        stamp()
    if page == 8:
        logbook()
    if page == 9:
        wear("directorySingle")
        if total == links:
            wear("directoryEmpty")
        if total - links > 20 and not total - links > 40:
            wear(join("directory", directoryPage))
        if total - links > 40:
            wear(join("directoryLarge", directoryPage))
        stamp()
        directory()
    if page == 0:
        wear("picker")
        stamp()
        region_card()
        goto(-151, 125)
        wear("backHome")
        stamp()
        goto(-69, -77)
        wear("launch")
        if career < Unlock[region]:
            wear("locked")
        scale = pressScale
        stamp()
        scale = 100
        px = -35
        py = -117
        value = career
        number()
        px = 90
        value = best
        number()
        if messageTime > 0:
            goto(0, 48)
            wear(join("tip", message))
            stamp()
    if page == 2:
        terminal_panel()
    if page == 3:
        service_panel()
    if page == 4:
        wear("reward")
        stamp()
    if page == 18:
        wear("events")
        stamp()
    if page == 5:
        wear("help")
        stamp()
    if page == 6 or page == 7:
        if page == 6:
            wear("options")
        else:
            wear("lost")
        stamp()
        if page == 7:
            py = 24
            px = -112
            value = score
            centered_number()
            px = 0
            value = deliveredVia
            centered_number()
            px = 112
            value = (week - 1) * 7 + day
            centered_number()
            goto(-36, -9)
            wear(join("code", Site[danger]))
            stamp()
            py = -9
            px = 106
            value = charters
            number()
        else:
            goto(103, 4)
            option_lights()
            px = 0
            py = 4
            value = score
            centered_number()


def show_page():
    # Works in the player even where Scratch's list export is unavailable.
    wear("read")
    stamp()
    py = -66
    px = -16
    value = savePage
    centered_number()
    px = 16
    value = pageCount
    centered_number()
    pageIndex = 0
    pageStart = (savePage - 1) * 120
    for _ in range(120):
        if pageStart + pageIndex < length(token):
            column = pageIndex % 24
            goto(
                -151.5 + 11 * column + 10 * floor(column / 4),
                39 - floor(pageIndex / 24) * 20,
            )
            wear(join("glyph", letter(pageStart + pageIndex + 1, token)))
            stamp()
        pageIndex += 1


def airspace():
    distant = Motion[38]
    width(2 - 0.75 * distant)
    r = 0
    for _ in range(active):
        r += 1
        if From[r] > 0 and (Partner[r] == 0 or Partner[r] > r):
            a = From[r]
            b = To[r]
            if Growth[r] < 1:
                Growth[r] = Growth[r] + realTime / 0.25
                if Growth[r] > 1 or reduced == 1:
                    Growth[r] = 1
            draw_route()
    if chosen > 0 and held == 1:
        x1 = X[chosen]
        y1 = Y[chosen]
        x2 = mx
        y2 = my
        style = 2
        line()
    r = 0
    for _ in range(active):
        r += 1
        if From[r] > 0 and Progress[r] > 0:
            a = From[r]
            b = To[r]
            draw_flight()
    turn(90)
    if overview == 1 and mode == 1:
        hit_test()
    i = 0
    for _ in range(ports):
        i += 1
        if OnMap[i] == 1:
            draw_marker()
        else:
            edge()
    # A single label floats above the chart instead of covering adjacent
    # queues. Never let another airport draw over the focused code.
    if overview == 1 and mode == 1 and labels == 1 and moving == 0:
        focusLabel = hit
        if hit == 0:
            focusLabel = chosen
        if focusLabel > 0 and OnMap[focusLabel] == 1:
            emphasis = Motion[72 + focusLabel]
            goto(X[focusLabel], Y[focusLabel] + 15 + 5 * emphasis)
            wear(join("code", Site[focusLabel]))
            alpha = 100 * (1 - emphasis)
            stamp()
            alpha = 0
    if mode == 1 and moving == 0 and labels == 1 and toolHit == 0:
        edge_label()


def draw_marker():
    goto(X[i], Y[i])
    if i == opening and pulse < 1 and reduced == 0:
        scale = 100 + 100 * pulse
        alpha = 100 * pulse
        wear("arrival")
        stamp()
        scale = 100
        alpha = 0
    if i == storm:
        scale = 100 - 42 * distant
        wear("storm")
        stamp()
        scale = 100
    channel = 72 + i
    springGoal = 0
    if (
        i == chosen
        or (overview == 1 and hit == i and mode == 1)
        or (
            overview == 0
            and toolHit == 0
            and moving == 0
            and abs(mx - X[i]) < 20
            and abs(my - Y[i]) < 20
        )
    ):
        springGoal = 1
    animate()
    if springPos > 0:
        alpha = 100 * (1 - springPos)
        scale = (80 + 20 * springPos) * (1 - 0.39 * distant)
        wear("pick")
        stamp()
        alpha = 0
        scale = 100
    # Share the number and move the same label into the smaller marker.
    # Compact near the top bar as well, so a label never flips underneath.
    blend = Motion[13]
    if Y[i] > 98 and (Y[i] - 98) * Motion[1] / 14 > blend:
        blend = (Y[i] - 98) * Motion[1] / 14
        if blend > 1:
            blend = 1
    tint = 0
    if not Waiting[i] < Capacity[i] * 0.7:
        tint = 1
    if not Waiting[i] < Capacity[i]:
        tint = 2
    scale = 100 - 35 * distant
    if blend < 1 and distant < 1:
        alpha = 100 - 100 * (1 - blend * blend) * (1 - distant)
        fillLevel = Motion[48 + i]
        if fillLevel == 0:
            wear("empty")
        else:
            turn(360 * fillLevel - 90)
            wear(join("sweep", tint))
            stamp()
            turn(90)
            if fillLevel < 0.5:
                wear(join("mask", tint))
            else:
                wear(join("leading", tint))
        stamp()
    if blend > 0 and distant < 1:
        alpha = 100 - 100 * blend * (1 - distant)
        wear(join("compact", tint))
        stamp()
    if distant > 0:
        alpha = 100 * (1 - distant)
        scale = 120 - 20 * distant
        wear(join("pin", tint))
        stamp()
    if Motion[1] > 0 and distant < 1:
        goto(X[i], Y[i] + 26 - 20 * blend)
        if blend < 1:
            alpha = 100 - 100 * Motion[1] * (1 - blend) * (1 - distant)
            scale = 100 - 17 * blend
            wear(join("code", Site[i]))
            stamp()
        if blend > 0:
            alpha = 100 - 100 * Motion[1] * blend * (1 - distant)
            scale = 120 - 20 * blend
            wear(join("tag", Site[i]))
            stamp()
    alpha = 0
    scale = 100 - 16 * distant
    value = Waiting[i]
    if value > 99:
        scale = 100 - 28 * distant
    px = X[i]
    py = Y[i] - 5.5 * blend * (1 - distant)
    centered_number()
    scale = 100
    if i == curfew or i == storm:
        # Place the event badge above the opaque gauge and inside the map.
        badgeX = X[i] + 20 - 10 * distant
        if badgeX > 231 or (tilt > 0 and badgeX > 193 and Y[i] > 0):
            badgeX = X[i] - 20 + 10 * distant
        goto(badgeX, Y[i] + 9)
        scale = 100 - 30 * distant
        wear("night")
        if i == storm:
            wear("bolt")
        stamp()
        scale = 100


def instruments():
    py = 160
    px = -183
    value = week
    number()
    px = -128
    value = day
    number()
    px = 13
    value = score
    number()
    hud_controls()
    py = -166
    px = -210
    value = fleet
    centered_number()
    px = -163
    value = links
    centered_number()
    px = -115
    value = halls
    centered_number()
    px = -67
    value = permits
    centered_number()
    px = -20
    value = kits
    centered_number()


def advisories():
    tip = -1
    if charter > 0:
        tip = 21
    if messageTime > 0:
        tip = message
        if message == 18 and panMode == 1:
            tip = 20
    if chosen > 0:
        tip = 1
    if reroute > 0:
        tip = 10
    if warning > 0:
        tip = 7
    if not tip == notice and tip > -1:
        previousTip = notice
        notice = tip
        Motion[46] = 0
        Speeds[46] = 0
        if tip == 7 or Motion[47] == 0:
            # Don't delay an urgent countdown or replay a hidden message.
            previousTip = -1
            Motion[46] = 1
    channel = 46
    springGoal = 1
    animate()
    channel = 47
    springGoal = 0
    if tip > -1:
        springGoal = 1
    animate()
    if Motion[47] > 0:
        strength = Motion[47]
        card = notice
        if previousTip > -1 and Motion[46] < 1:
            strength = strength * abs(2 * Motion[46] - 1)
            if Motion[46] < 0.5:
                card = previousTip
        # Move the entire row as one piece, including badges and countdowns.
        rowY = -124 - 18 * (1 - strength)
        alpha = 100 * (1 - strength)
        goto(0, rowY)
        if card == 21:
            wear("charter")
            stamp()
            goto(-54, rowY)
            wear(join("code", Site[pickup]))
            stamp()
            goto(4, rowY)
            wear(join("code", Site[dropoff]))
            stamp()
            py = rowY
            px = 119
            value = ceiling(charter)
            if value < 0:
                value = 0
            number()
        else:
            wear(join("tip", card))
            stamp()
            if card == 7 and warning > 0:
                py = rowY
                px = 190
                value = ceiling(20 - warning)
                number()
                goto(-183, rowY)
                wear(join("code", Site[danger]))
                stamp()
        alpha = 0


# Each action uses the same state for drawing and for activation.
# 0 lacks a resource or prerequisite, 1 ready, 2 at limit, 3 scheduled.
def terminal_actions():
    hallState = 0
    if halls > 0:
        hallState = 1
    if not Capacity[terminal] < 150:
        hallState = 2
    gateState = 0
    if permits > 0:
        gateState = 1
    if not Limit[terminal] < 5:
        gateState = 2


def service_actions():
    mate = Partner[service]
    seatState = 0
    if kits > 0:
        seatState = 1
    if not Seats[service] < 48:
        seatState = 2
    if Change[service] < 0:
        seatState = 3
    planeState = 0
    if fleet > 0:
        planeState = 1
    redirectState = 1
    if mate > 0:
        redirectState = 0
    recallState = 1
    if not Change[service] == 0 or (mate > 0 and not Change[mate] == 0):
        planeState = 3
        redirectState = 3
        recallState = 3


def upgraded():
    mode = 1
    message = 11
    messageTime = 3


def terminal_panel():
    if mode == 2:
        terminal_actions()
    wear("terminal")
    stamp()
    goto(0, -62)
    wear(join("hall", hallState))
    enabled = hallState
    channel = 23
    action_button()
    goto(120, -62)
    wear(join("gate", gateState))
    enabled = gateState
    channel = 24
    action_button()
    goto(-99, 102)
    wear(join("code", Site[terminal]))
    stamp()
    py = 73
    px = -28
    value = Waiting[terminal]
    number()
    px = 7
    value = Capacity[terminal]
    number()
    px = 80
    value = Gates[terminal]
    number()
    px = 110
    value = Limit[terminal]
    number()
    i = 0
    columns = 4
    if ports > 16:
        columns = 6
        scale = 84
    for _ in range(ports):
        i += 1
        py = 22 - floor((i - 1) / columns) * 19
        px = -151 + (i - 1) % 4 * 88
        if columns == 6:
            px = -167 + (i - 1) % 6 * 60
        goto(px, py)
        wear(join("code", Site[i]))
        stamp()
        px += 44
        if columns == 6:
            px += -9
        value = Queue[(terminal - 1) * 24 + i]
        number()
    scale = 100


def service_panel():
    if mode == 3:
        service_actions()
    wear("route")
    if mate > 0:
        wear("paired")
    stamp()
    goto(-120, -62)
    wear(join("seat", seatState))
    enabled = seatState
    channel = 23
    action_button()
    goto(0, -62)
    wear(join("redirect", redirectState))
    enabled = redirectState
    channel = 24
    action_button()
    if mate > 0:
        goto(120, -104)
        wear(join("recall", recallState))
        enabled = recallState
    else:
        goto(-120, -104)
        wear(join("extraPlane", planeState))
        enabled = planeState
    channel = 25
    action_button()
    if recallState == 3:
        goto(0, 73)
        wear("queued")
        stamp()
    if mate > 0:
        goto(120, 33)
        wear("extra1")
        if mate < service:
            wear("extra2")
        stamp()
    goto(-44, 33)
    wear(join("code", Site[From[service]]))
    stamp()
    goto(44, 33)
    wear(join("code", Site[To[service]]))
    stamp()
    py = -25
    px = -78
    value = Load[service]
    number()
    px = 9
    value = Seats[service]
    number()
    px = 95
    value = Duration[service]
    number()


def add_plane():
    slot = 0
    i = 0
    for _ in range(active):
        i += 1
        if From[i] == 0:
            slot = i
    if slot == 0:
        active += 1
        slot = active
    fleet += -1
    Partner[service] = slot
    Partner[slot] = service
    To[slot] = From[service]
    From[slot] = To[service]
    Duration[slot] = Duration[service]
    Progress[slot] = -1
    Change[slot] = 0
    upgraded()
    chime()


def directory():
    i = 0
    index = 0
    for _ in range(active):
        i += 1
        if From[i] > 0 and (Partner[i] == 0 or Partner[i] > i):
            cx = index % 4 * 92 - 138
            cy = 48 - floor((index % 20) / 4) * 28
            if (
                floor(index / 20) == directoryPage
                and selecting == 1
                and mode == 9
                and held == 0
                and abs(mx - cx) < 44
                and abs(my - cy) < 12
            ):
                service = i
                mode = 3
            if page == 9 and selecting == 0 and floor(index / 20) == directoryPage:
                goto(cx, cy)
                wear("chip0")
                if not Change[i] == 0 or (
                    Partner[i] > 0 and not Change[Partner[i]] == 0
                ):
                    wear("chip1")
                stamp()
                goto(cx - 21, cy)
                wear(join("code", Site[From[i]]))
                stamp()
                goto(cx + 21, cy)
                wear(join("code", Site[To[i]]))
                stamp()
            index += 1


def on_restore_record():
    # Only the publisher's upload has a detached editor button. No game
    # script broadcasts this message. Never take the value from a player.
    read_world_record()
    if (
        publishedPax > 0 and publishedPax < 10000000
        and publishedPax == floor(publishedPax)
        and restoreSent == 0 and worldRecord < publishedPax
        and (mode == 0 or mode == 10)
    ):
        restoreBase = worldPax
        if (
            length(restoreBase) < 8 and not restoreBase < 0
            and restoreBase < publishedPax
            and join("#", restoreBase) == join("#", floor(restoreBase))
        ):
            # Cancel if the feed changes even briefly while we wait.
            restoreStable = 1
            for _ in range(30):
                rest(0.1)
                read_world_record()
                if not join("#", worldPax) == join("#", restoreBase):
                    restoreStable = 0
            if (
                restoreStable == 1 and restoreSent == 0
                and (mode == 0 or mode == 10)
                and worldRecord < publishedPax and earnedBest < publishedPax
                and join("#", worldPax) == join("#", restoreBase)
                and worldPax < publishedPax
            ):
                restoreSent = 1
                recordHere = 1
                retryRecord = 0
                worldRecord = publishedPax
                lastSubmission = clock
                worldPax = publishedPax
                still = 0


def read_world_record():
    # Zero is the file's unsynchronised placeholder, never permission to
    # overwrite an unknown server record. A timeout cannot establish sync.
    # The prefix forces a text comparison (reject e.g. "1e3" or " 42").
    samplePax = 0
    if length(worldPax) < 8 and worldPax > 0 and worldPax < 10000000:
        if join("#", worldPax) == join("#", floor(worldPax)):
            samplePax = floor(worldPax)
    if not samplePax == cloudSample:
        cloudSample = samplePax
        cloudSince = clock
        still = 0
    if cloudSample > worldRecord:
        worldRecord = cloudSample
        recordHere = 0
        retryRecord = 0
        Motion[48] = 1
        still = 0


def world_record():
    read_world_record()
    # Read immediately, but allow an initial burst of out-of-order updates to
    # settle. Never submit a saved floor, a spectator's score or a tied score.
    if (
        cloudSample > 0
        # A local editor restore is not evidence of a live connection.
        and not (restoreSent == 1 and cloudSample == publishedPax)
        and clock - cloudSince > 2
        and earnedBest > publishedPax
        and earnedBest > cloudSample
        and earnedBest < 10000000
    ):
        if earnedBest > worldRecord or (
            recordHere == 1 and retryRecord == 1 and earnedBest == worldRecord
        ):
            # Coalesce landings. Only the player who earned a record may
            # retry it once after a conflicting lower write from another tab.
            if clock - lastSubmission > 10 or (
                (mode == 6 or mode == 7 or mode == 10) and clock - lastSubmission > 1
            ):
                if cloudSample == worldPax and earnedBest > worldPax:
                    retryRecord = 0
                    if earnedBest > worldRecord:
                        retryRecord = 1
                    worldPax = earnedBest
                    worldRecord = earnedBest
                    cloudSample = earnedBest
                    recordHere = 1
                    lastSubmission = clock
                    Motion[48] = 1
                    still = 0


def record():
    if score > High:
        third = second
        second = High
        High = score
    else:
        if score > second:
            third = second
            second = score
        else:
            if score > third:
                third = score


def logbook():
    wear("book")
    stamp()
    recordY = 64
    show_records()
    py = 7
    px = -110
    value = High
    centered_number()
    px = 0
    value = second
    centered_number()
    px = 110
    value = third
    centered_number()
    i = 0
    for _ in range(6):
        if Badges[i + 1] == 1:
            goto(i % 3 * 118 - 118, -36 - floor(i / 3) * 32)
            wear("badge")
            stamp()
        i += 1


def chime():
    if sound == 1:
        play()


def motion():
    ui_rate()
    if mode == 1:
        instrument_motion()
    preferences()
    panel_motion()
    if mode == 19:
        channel = 30
        springGoal = nowPlaying
        if not previous == mode:
            Motion[30] = nowPlaying
            Speeds[30] = 0
        animate()
    if mode == 1 or inPanel == 1:
        capacity_motion()
    if not previous == mode:
        spring = 1
        velocity = 0
        Motion[29] = 0
        Speeds[29] = 0
    if previous == 0 and mode == 0 and not previousRegion == region:
        # A quick opposite tap reverses the running slide in place.
        if region == oldRegion and Motion[29] > 0:
            Motion[29] = 1 - Motion[29]
            Speeds[29] = 0 - Speeds[29]
        else:
            Motion[29] = 1
            Speeds[29] = 0
        oldRegion = previousRegion
        slideStart = 14
        if (region - previousRegion) % 8 == 7:
            slideStart = -14
    previous = mode
    previousRegion = region
    if not spring == 0 or not velocity == 0:
        springPos = spring
        springSpeed = velocity
        springGoal = 0
        spring_step()
        spring = springPos
        velocity = springSpeed
    if mode == 0:
        if Motion[29] > 0 or not Speeds[29] == 0:
            rate = 21
            spring_rate()
            channel = 29
            springGoal = 0
            animate()
            ui_rate()
        springGoal = 100
        if (
            reduced == 0
            and not career < Unlock[region]
            and abs(mx + 69) < 83
            and abs(my + 77) < 16
        ):
            springGoal = 102
            if held == 1:
                springGoal = 97
        springPos = pressScale
        springSpeed = pressVelocity
        spring_step()
        pressScale = springPos
        pressVelocity = springSpeed
    if pulse < 1:
        pulse += realTime / 0.5
    scale = 100
    heading = 90


def reset_badges():
    clear(Badges)
    for _ in range(6):
        append(Badges, 0)


def menu_sky():
    wear("home")
    stamp()
    if reduced == 0:
        flyby = (flyby + realTime / 13) % 1
    headingSide = 1
    fraction = flyby
    for _ in range(2):
        flyX = -253 + 130 * fraction + 90 * fraction * fraction
        flyY = 59 + 160 * fraction - 26 * fraction * fraction
        if flyX > -245 and flyY < 186:
            goto(headingSide * flyX, headingSide * flyY)
            wear("airliner")
            turn(
                90
                - atan((160 - 52 * fraction) / (130 + 180 * fraction))
                + (1 - headingSide) * 90
            )
            stamp()
        headingSide = -1
        fraction = (flyby + 0.89) % 1
    turn(90)
    goto(0, 0)


def home():
    goto(0, 90)
    wear("brand")
    stamp()
    btn = 0
    for _ in range(3):
        anchor = 3 - btn * 47
        channel = 43 + btn
        springGoal = 0
        if reduced == 0 and abs(mx) < 106 and abs(my - anchor) < 19:
            springGoal = 1
            if held == 1:
                springGoal = -1.5
        animate()
        scale = 100 + 2 * springPos
        goto(0, anchor)
        wear(join("action", btn))
        stamp()
        btn += 1
    scale = 100
    recordY = -143
    show_records()


def show_records():
    goto(0, recordY)
    wear("records")
    stamp()
    py = recordY - 10
    px = -55
    if worldRecord > 0 or publishedPax > 0:
        channel = 48
        springGoal = 0
        animate()
        scale = 100 + 6 * springPos
        value = worldRecord
        # A published snapshot is display-only. Keep it separate from the
        # connected server, which may be Scratch or TurboWarp.
        if publishedPax > worldRecord:
            value = publishedPax
            wear("savedUnit")
        else:
            if recordHere == 1:
                wear("localUnit")
            else:
                wear("paxUnit")
        record_value()
        scale = 100
    else:
        goto(px, py)
        if clock - cloudStarted < 4:
            wear("syncRecord")
        else:
            wear("noRecord")
        stamp()
    px = 55
    value = best
    wear("paxUnit")
    record_value()


def record_value():
    # Center the digit run and the unit as a pair at the current scale.
    measure_number()
    px += (4 * places - 17) * scale / 100
    goto(px + 20 * scale / 100, py)
    stamp()
    stamp_number()
