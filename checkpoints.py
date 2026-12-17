# Local rolling history. The clean build contains no checkpoints. Scratch
# keeps the hidden lists between flag presses in the same loaded project.
def start_checkpoints():
    if not countof(AutoCodes) == 3 or not countof(AutoPorts) == 3:
        clear(AutoCodes)
        clear(AutoWeek)
        clear(AutoDay)
        clear(AutoRegion)
        clear(AutoPorts)
        clear(AutoScore)
        for _ in range(3):
            append(AutoCodes, "")
            append(AutoWeek, 0)
            append(AutoDay, 0)
            append(AutoRegion, 0)
            append(AutoPorts, 0)
            append(AutoScore, 0)
    # Never publish someone else's progress from a re-opened project file.
    clear(AutoCredit)
    for _ in range(3):
        append(AutoCredit, 0)
    autoFrom = 13
    autoError = 0


def try_checkpoint():
    # Pack only a stable simulation tick. Retry next day if a terminal is
    # nearly full instead of replacing a checkpoint with a losing position.
    autoSafe = 1
    autoIndex = 0
    for _ in range(ports):
        autoIndex += 1
        if Waiting[autoIndex] * 10 > Capacity[autoIndex] * 9:
            autoSafe = 0
    if autoSafe == 1 and warning == 0:
        checkpoint()
    else:
        nextAuto = (floor(elapsed / 14) + 1) * 14


def checkpoint():
    # Manual export is the only path that reveals the SaveCode monitor.
    capture_game()
    shiftCount = 2
    # Opening several sectors while paused is one planning session. Keep
    # the two earlier checkpoints instead of filling every slot at once.
    if token == AutoCodes[1] or (paused == 1 and elapsed == lastExpansion):
        shiftCount = 0
    store_checkpoint()
    if sectorSave == 1:
        lastExpansion = elapsed


def store_checkpoint():
    # When rewinding, promote just the chosen slot. The other two remain
    # accessible, so resuming a past day doesn't discard the newer branch.
    autoIndex = shiftCount + 1
    for _ in range(shiftCount):
        AutoCodes[autoIndex] = AutoCodes[autoIndex - 1]
        AutoWeek[autoIndex] = AutoWeek[autoIndex - 1]
        AutoDay[autoIndex] = AutoDay[autoIndex - 1]
        AutoRegion[autoIndex] = AutoRegion[autoIndex - 1]
        AutoPorts[autoIndex] = AutoPorts[autoIndex - 1]
        AutoScore[autoIndex] = AutoScore[autoIndex - 1]
        AutoCredit[autoIndex] = AutoCredit[autoIndex - 1]
        autoIndex += -1
    AutoCodes[1] = token
    AutoWeek[1] = week
    AutoDay[1] = day
    AutoRegion[1] = region
    AutoPorts[1] = ports
    AutoScore[1] = score
    AutoCredit[1] = runPax
    token = ""
    # Anchor on the simulation day. Fast frames may overshoot its boundary.
    nextAuto = (floor(elapsed / 14) + 2) * 14


def open_checkpoints():
    autoFrom = screen
    autoSlot = 1
    autoError = 0
    Motion[26] = 1
    Speeds[26] = 0
    mode = 21


def checkpoint_input():
    if abs(mx) < 174:
        autoIndex = 0
        for _ in range(3):
            autoIndex += 1
            if (
                abs(my - (84 - autoIndex * 44)) < 20
                and length(AutoCodes[autoIndex]) > 0
            ):
                autoSlot = autoIndex
                autoError = 0
    if abs(my + 104) < 17:
        if abs(mx + 60) < 57:
            mode = autoFrom
        if abs(mx - 60) < 57 and length(AutoCodes[autoSlot]) > 0:
            resume_checkpoint()


def resume_checkpoint():
    token = AutoCodes[autoSlot]
    decode()
    if valid == 1:
        # Only deliveries originally earned on this branch can count again.
        # The high-water mark already submitted to the cloud stays intact.
        runPax = AutoCredit[autoSlot]
        token = AutoCodes[autoSlot]
        shiftCount = autoSlot - 1
        store_checkpoint()
        message = 22
        messageTime = 4
        still = 0
    else:
        mode = 21
        autoError = 1


def checkpoint_page():
    wear("autosaves")
    if autoError == 1:
        wear("autoError")
    stamp()
    if length(AutoCodes[1]) > 0:
        channel = 26
        springGoal = autoSlot
        animate()
        goto(0, 84 - 44 * springPos)
        wear("autoFocus")
        stamp()
    autoIndex = 0
    for _ in range(3):
        autoIndex += 1
        py = 84 - autoIndex * 44
        goto(0, py)
        if length(AutoCodes[autoIndex]) > 0:
            wear(join("autoRow", AutoRegion[autoIndex]))
            stamp()
            value = AutoPorts[autoIndex]
            scale = 81
            px = -147
            py += -8
            number()
            scale = 100
            py += 8
            value = AutoWeek[autoIndex]
            px = -4
            number()
            value = AutoDay[autoIndex]
            px = 49
            number()
            value = AutoScore[autoIndex]
            px = 154
            number()
        else:
            wear("emptySlot")
            stamp()
    goto(-60, -104)
    wear("autoBack")
    channel = 27
    enabled = 1
    action_button()
    goto(60, -104)
    wear("autoLoad")
    if length(AutoCodes[autoSlot]) == 0:
        enabled = 0
        wear("autoDisabled")
    channel = 28
    action_button()
