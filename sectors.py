# The middle tile contains the original scheduled airports. Outside tiles
# are numbered in reading order, skipping the center. Owned holds the
# permanent network ID assigned when that sector's airport opened.
def reset_sectors():
    clear(Owned)
    for _ in range(8):
        append(Owned, 0)
    sectors = 0
    mapKey = 0
    sectorSave = 0
    lastExpansion = -1
    selectedCell = 2
    expansion = 0


def map_sites():
    # Never renumber a live airport. Insert new sites before future scheduled
    # openings, keeping queues, manifests, routes and charters on their IDs.
    clear(Site)
    clear(WorldX)
    clear(WorldY)
    coreSite = 0
    mapIndex = 0
    sortedAt = -1
    cachedYaw = -1
    edgePorts = 0
    minZoom = 0.52
    leftLimit = -370
    rightLimit = 370
    lowerLimit = -222
    upperLimit = 222
    for _ in range(16 + sectors):
        mapIndex += 1
        outerSite = indexof(Owned, mapIndex)
        if outerSite == 0:
            coreSite += 1
            append(Site, coreSite)
        else:
            append(Site, 16 + outerSite)
        chartIndex = (region - 1) * 24 + Site[mapIndex]
        append(WorldX, ChartX[chartIndex])
        append(WorldY, ChartY[chartIndex])
        if outerSite > 0:
            minZoom = 0.26
            if WorldX[mapIndex] - 44 < leftLimit:
                leftLimit = WorldX[mapIndex] - 44
            if WorldX[mapIndex] + 44 > rightLimit:
                rightLimit = WorldX[mapIndex] + 44
            if WorldY[mapIndex] - 40 < lowerLimit:
                lowerLimit = WorldY[mapIndex] - 40
            if WorldY[mapIndex] + 40 > upperLimit:
                upperLimit = WorldY[mapIndex] + 40
    expansion_status()


def expansion_status():
    expansion = 0
    if sectors < 8:
        if not score < SectorCost[sectors + 1]:
            expansion = 1


def sector_info():
    # 0 needs a neighbor, 1 needs deliveries, 2 ready, 3 already open.
    sectorID = cell
    if cell > 5:
        sectorID += -1
    access = 3
    if not cell == 5 and Owned[sectorID] == 0:
        access = 1 + expansion
        if (
            (cell == 1 and Owned[2] + Owned[4] == 0)
            or (cell == 3 and Owned[2] + Owned[5] == 0)
            or (cell == 7 and Owned[4] + Owned[7] == 0)
            or (cell == 9 and Owned[5] + Owned[7] == 0)
        ):
            access = 0


def open_sectors():
    expansion_status()
    mode = 20
    chosen = 0
    reroute = 0
    # Start on an available tile if the previous selection is now open.
    if expansion == 1:
        cell = selectedCell
        sector_info()
        if not access == 2:
            cell = 0
            for _ in range(9):
                cell += 1
                sector_info()
                if access == 2:
                    selectedCell = cell
    Motion[32] = (selectedCell - 1) % 3
    Motion[33] = floor((selectedCell - 1) / 3)
    Speeds[32] = 0
    Speeds[33] = 0


def sector_input():
    cell = 0
    for _ in range(9):
        cell += 1
        if (
            abs(mx - ((cell - 1) % 3 - 1) * 118) < 56
            and abs(my - (42 - floor((cell - 1) / 3) * 42)) < 19
        ):
            selectedCell = cell
    if abs(my + 106) < 17:
        if abs(mx + 120) < 56:
            mode = 1
        if abs(mx) < 56:
            mode = 1
            fit()
        if abs(mx - 120) < 56:
            cell = selectedCell
            sector_info()
            if access == 2:
                claim_sector()
            else:
                if access == 3:
                    mode = 1
                    if cell == 5:
                        home_view()
                    else:
                        focus = Owned[sectorID]
                        center_airport()
                        goalZoom = 0.9


def claim_sector():
    sectors += 1
    ports += 1
    Owned[sectorID] = ports
    Capacity[ports] = 90
    fleet += 1
    links += 1
    total += 1
    permits += 1
    map_sites()
    dirty = 1
    opening = ports
    pulse = 0
    paused = 1
    mode = 1
    sectorSave = 1
    chime()
    message = 24
    messageTime = 6
    # Frame the new airport together with the nearest available gate.
    nearest = 9999999
    neighbor = 0
    for _ in range(ports - 1):
        neighbor += 1
        dx = WorldX[ports] - WorldX[neighbor]
        dy = WorldY[ports] - WorldY[neighbor]
        penalty = 0
        if not Gates[neighbor] < Limit[neighbor]:
            penalty = 4000000
        if dx * dx + dy * dy + penalty < nearest:
            nearest = dx * dx + dy * dy + penalty
            anchor = neighbor
    boundsIndex = anchor
    start_bounds()
    boundsIndex = ports
    extend_bounds()
    frame_bounds()


def sector_page():
    wear("sectors")
    stamp()
    py = 74
    px = -76
    value = score
    number()
    if sectors < 8 and expansion == 0:
        goto(-21, 74)
        wear("nextMilestone")
        stamp()
        value = SectorCost[sectors + 1]
        px = 47
        number()
    else:
        goto(0, 74)
        wear("complete")
        if expansion == 1:
            wear("canExpand")
        stamp()
    value = sectors
    px = 134
    number()
    cell = 0
    for _ in range(9):
        cell += 1
        sector_info()
        goto(((cell - 1) % 3 - 1) * 118, 42 - floor((cell - 1) / 3) * 42)
        wear(join("tile", cell * 10 + access))
        stamp()
    channel = 32
    springGoal = (selectedCell - 1) % 3
    animate()
    tileX = (springPos - 1) * 118
    channel = 33
    springGoal = floor((selectedCell - 1) / 3)
    animate()
    goto(tileX, 42 - springPos * 42)
    wear("tileFocus")
    stamp()
    cell = selectedCell
    sector_info()
    goto(0, -74)
    wear(join("sectorHint", access))
    stamp()
    enabled = 1
    channel = 34
    goto(-120, -106)
    wear("autoBack")
    action_button()
    channel = 35
    goto(0, -106)
    wear("fitAll")
    action_button()
    goto(120, -106)
    channel = 36
    wear("focusSector")
    if access == 2:
        wear("openSector")
    if access < 2:
        wear("lockedSector")
        enabled = 0
    action_button()
