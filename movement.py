# Critical damping uses elapsed time, independent of simulation speed. A
# bounded interval leaves intermediate frames even on a busy Scratch player.
def spring_rate():
    frameTime = realTime
    if frameTime > 0.065:
        frameTime = 0.065
    decay = exp(0 - rate * frameTime)


def spring_step():
    # Exact solution over this frame. Reversing an in-flight spring retains
    # velocity. Inputs and outputs are Scratch variables on Dispatch.
    displacement = springPos - springGoal
    impulse = springSpeed + rate * displacement
    springPos = springGoal + (displacement + impulse * frameTime) * decay
    springSpeed = (springSpeed - impulse * rate * frameTime) * decay
    if reduced == 1 or (
        abs(springPos - springGoal) < tolerance and abs(springSpeed) < 20 * tolerance
    ):
        springPos = springGoal
        springSpeed = 0


def reset_motion():
    # Normalized visual states, never simulation values or save fields.
    # 1..3 settings, 4..6 tools, 7..9 hints, 10 pan, 11..12 transport,
    # 13 compact markers, 14..22 HUD buttons, 23..25 action controls.
    # 26..28 are the autosave selection and action buttons.
    hintTool = 0
    hintTime = 0
    # 42 presents the in-game sheet over the moving map.
    sheet = 0
    lastPanel = 0
    inPanel = 0
    swapping = 0
    clear(Motion)
    clear(Speeds)
    # 43..45 home actions, 46 message change, 47 notification row, 48 record.
    notice = -1
    previousTip = -1
    # 29 moves the region card and 30 follows the current song.
    # 31..37 control the sector HUD, selection and actions.
    # 49..72 hold the visible queue fractions.
    # 73..96 give each airport its own hover ring.
    for _ in range(96):
        append(Motion, 0)
        append(Speeds, 0)
    Motion[1] = labels
    Motion[2] = sound
    Motion[3] = reduced


def animate():
    springPos = Motion[channel]
    springSpeed = Speeds[channel]
    if not springPos == springGoal or not springSpeed == 0:
        spring_step()
        Motion[channel] = springPos
        Speeds[channel] = springSpeed
        still = 0


def ui_rate():
    rate = 26
    tolerance = 0.002
    spring_rate()


def preferences():
    channel = 1
    springGoal = labels
    animate()
    channel = 2
    springGoal = sound
    animate()
    channel = 3
    springGoal = reduced
    animate()


def capacity_motion():
    # Keep easing through pauses, panel transitions and camera movement.
    # Only the indicator is delayed. The counts and warnings stay live.
    rate = 17
    tolerance = 0.0002
    spring_rate()
    portIndex = 0
    for _ in range(ports):
        portIndex += 1
        channel = 48 + portIndex
        springGoal = Waiting[portIndex] / Capacity[portIndex]
        if springGoal > 1:
            springGoal = 1
        animate()
    ui_rate()


def instrument_motion():
    find_tool()
    if not hintTool == toolHit:
        hintTool = toolHit
        hintTime = 1.25
    if hintTime > 0 and hintTool > 0:
        hintTime = hintTime - realTime
        if not hintTime > 0:
            still = 0
    channel = 10
    springGoal = panMode
    animate()
    channel = 11
    springGoal = paused
    animate()
    channel = 12
    springGoal = (speed - 1) / 2
    animate()
    channel = 13
    springGoal = compact * labels
    animate()
    channel = 38
    springGoal = overview
    animate()


def map_tools():
    tool = 0
    for _ in range(3):
        tool += 1
        toolY = 154 - tool * 38
        channel = 3 + tool
        springGoal = 0
        if toolHit == tool and moving == 0 and chosen == 0 and reduced == 0:
            springGoal = 1
            if held == 1:
                springGoal = -1
        animate()
        scale = 86 + 14 * tilt + 8 * springPos
        goto(toolX, toolY)
        selected = 0
        if tool == 1:
            selected = 1 - Motion[10]
        if tool == 2:
            selected = Motion[10]
        if selected < 1:
            alpha = (1 - tilt) * 100
            wear(join("tool", tool))
            stamp()
        if selected > 0:
            alpha = (1 - tilt * selected) * 100
            wear(join("active", tool))
            stamp()
        scale = 100
        channel = 6 + tool
        springGoal = 0
        if toolHit == tool and hintTime > 0 and moving == 0 and chosen == 0:
            springGoal = 1
        animate()
        if springPos > 0:
            alpha = (1 - tilt * springPos) * 100
            goto(toolX - 43 - 7 * springPos, toolY)
            wear(join("hint", tool))
            stamp()
        alpha = 0


def hud_button():
    buttonID += 1
    channel = 13 + buttonID
    if buttonID == 10:
        channel = 31
    springGoal = 0
    if (
        mode == 1
        and reduced == 0
        and abs(mx - drawX) < halfWidth
        and abs(my - drawY) < 15
    ):
        springGoal = 1
        if held == 1:
            springGoal = -1
    animate()
    scale = 100 + 6 * springPos
    wear(join("hud", buttonID))
    # Pass a single legible face through a short dip in scale and opacity.
    if swap > 0:
        dip = 4 * swap * (1 - swap)
        scale = scale - 11 * dip
        alpha = 42 * dip
        if swap > 0.5:
            wear(alternate)
    stamp()
    scale = 100
    alpha = 0
    swap = 0


def hud_controls():
    buttonID = 0
    halfWidth = 19
    goto(-91, 160)
    swap = tilt
    alternate = "ortho"
    hud_button()
    goto(56, 160)
    hud_button()
    halfWidth = 22
    goto(108, 160)
    swap = Motion[11]
    alternate = "paused"
    hud_button()
    goto(155, 160)
    swap = Motion[12]
    alternate = "fast"
    hud_button()
    goto(204, 160)
    hud_button()
    halfWidth = 16
    goto(22, -159)
    hud_button()
    goto(56, -159)
    hud_button()
    halfWidth = 26
    goto(100, -159)
    hud_button()
    halfWidth = 25
    goto(212, -159)
    hud_button()
    halfWidth = 29
    goto(157, -159)
    channel = 37
    springGoal = expansion
    animate()
    swap = springPos
    alternate = "sectorsReady"
    hud_button()


def settings_switches():
    toggle = 0
    panelAlpha = alpha
    for _ in range(3):
        toggle += 1
        trackY = 73 - toggle * 42
        blend = Motion[toggle]
        goto(117, trackY)
        if blend < 1:
            alpha = panelAlpha
            wear("switch0")
            stamp()
        if blend > 0:
            alpha = 100 - (100 - panelAlpha) * blend
            wear("switch1")
            stamp()
        alpha = panelAlpha
        goto(103 + 28 * blend, trackY)
        wear("knob")
        stamp()


def option_lights():
    panelAlpha = alpha
    if Motion[3] < 0.5:
        wear("motion0")
    else:
        wear("motion1")
    alpha = panelAlpha + (100 - panelAlpha) * 1.6 * Motion[3] * (1 - Motion[3])
    stamp()
    toggle = 0
    for _ in range(2):
        toggle += 1
        blend = Motion[toggle]
        goto(-282 + 120 * toggle, -39)
        if blend < 1:
            wear("off")
            alpha = panelAlpha
            stamp()
        if blend > 0:
            wear("badge")
            alpha = 100 - (100 - panelAlpha) * blend
            stamp()
    alpha = panelAlpha


def action_button():
    # Disabled controls have neither a press response nor an active hit.
    springGoal = 0
    if enabled == 1 and reduced == 0 and abs(mx - drawX) < 56 and abs(my - drawY) < 16:
        springGoal = 1
        if held == 1:
            springGoal = -1
    animate()
    if enabled == 1:
        scale = 100 + 3 * springPos
    stamp()
    scale = 100


def panel_motion():
    # Modal pages share a presentation spring. A second tap can reverse it
    # immediately. Paging within a sheet does not dismiss the backdrop.
    inPanel = 0
    if (
        (mode > 1 and mode < 8)
        or mode == 9
        or mode == 15
        or mode == 17
        or mode == 18
        or mode == 20
        or mode == 22
        or (mode == 19 and musicFrom == 6)
        or (mode == 21 and not autoFrom == 13)
    ):
        inPanel = 1
        if not previous == mode:
            swapping = 0
            if not previous == 1 and sheet > 0:
                swapping = 1
        lastPanel = mode
        toolHit = 0
    if mode == 1 or inPanel == 1:
        channel = 42
        springGoal = inPanel
        animate()
        sheet = springPos
        # A flight can finish its final trip while its sheet is fading.
        if mode == 1 and lastPanel == 3 and From[service] == 0:
            sheet = 0
    else:
        Motion[42] = 0
        Speeds[42] = 0
        sheet = 0
