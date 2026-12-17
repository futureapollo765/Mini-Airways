"""Keep MA1 portable. MA2 adds eight site assignments after the old fields."""

alphabet = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
header = """region daily ports active seed initial score career best High second third deliveredVia charters charter pickup dropoff storm curfew fleet links total kits halls permits week day elapsed nextDay nextPort spawn generated speed labels sound reduced camX camY magnify orbit pitch view""".split()
# Store simulation time to a millisecond. Offset signed values before packing.
scale = {
    k: 1000
    for k in "elapsed nextDay nextPort spawn Progress Alarm charter magnify".split()
}
bias = dict(camX=1000, camY=1000, Progress=2, Change=2, spawn=2, charter=2)
groups = [
    ("6", "Badges"),
    ("ports", "Capacity Limit Alarm"),
    ("active", "From To Seats Progress Change Partner"),
    ("ports * ports", "Queue Connecting"),
    ("active * ports", "Cargo Transit"),
]


def checks():
    # Validate before replacing the live network. Every encoded number is
    # already unsigned. Camera limits apply after the codec scale and bias.
    ranges = {
        "daily": (0, 1),
        "seed": (1, 2147483646),
        "initial": (1, 2147483646),
        "day": (1, 7),
        "week": (1, 100000),
        "speed": (1, 3),
        "magnify": (260, 1800),
        "camX": (360, 1640),
        "camY": (595, 1405),
        "pitch": (22, 76),
        "orbit": (0, 360),
        **{k: (0, 1) for k in "sound labels reduced view".split()},
        **{k: (0, "pcount") for k in "storm curfew pickup dropoff".split()},
    }
    lines = []
    for field, (lo, hi) in ranges.items():
        i = header.index(field) + 1
        lines.append(f"    if Packed[{i}]<{lo} or Packed[{i}]>{hi}:")
        lines.append("        valid = 0")
    for field, lo, hi in (
        ("magnify", 520, 1800),
        ("camX", 630, 1370),
        ("camY", 778, 1222),
    ):
        i = header.index(field) + 1
        lines.append(f"    if version==1 and (Packed[{i}]<{lo} or Packed[{i}]>{hi}):")
        lines.append("        valid = 0")
    return "\n".join(lines)


def source():
    write = ["def capture_game():", "    clear(Packed)"]
    read = [
        "def restore_game():",
        "    region = Packed[1]",
        "    daily = Packed[2]",
        "    begin()",
    ]
    for i, k in enumerate(header, 1):
        if k == "elapsed":
            # Rounding a partial frame up could skip the next simulation tick.
            write.append("    append(Packed,floor(elapsed*1000+0.0001))")
        else:
            write.append(
                f"    append(Packed,round(({k}+{bias.get(k,0)})*{scale.get(k,1)}))"
            )
        read.append(f"    {k} = Packed[{i}]/{scale.get(k,1)}-{bias.get(k,0)}")
    read.extend(
        [
            "    if version == 2:",
            "        sectors = ownedCount",
            "        fieldIndex = 0",
            "        for _ in range(8):",
            "            fieldIndex += 1",
            "            Owned[fieldIndex] = Packed[expected-8+fieldIndex]",
            "        map_sites()",
            "    expansion_status()",
            "    tilt = view",
            "    tiltVelocity = 0",
            "    project()",
            "    reset_motion()",
            "    Motion[13] = compact*labels",
            "    Motion[38] = overview",
        ]
    )
    read.append(f"    cursor = {len(header)}")
    for n, keys in groups:
        for lines in (write, read):
            lines.extend(
                [
                    "    fieldIndex = 0",
                    f"    for _ in range({n}):",
                    "        fieldIndex += 1",
                ]
            )
            if "*" in n:
                lines.append(
                    "        address = floor((fieldIndex-1)/ports)*24+(fieldIndex-1)%ports+1"
                )
            else:
                lines.append("        address = fieldIndex")
        for k in keys.split():
            write.append(
                f"        append(Packed,round(({k}[address]+{bias.get(k,0)})*{scale.get(k,1)}))"
            )
            read.extend(
                [
                    "        cursor += 1",
                    f"        {k}[address] = Packed[cursor]/{scale.get(k,1)}-{bias.get(k,0)}",
                ]
            )
    write.extend(
        [
            "    if sectors > 0:",
            "        fieldIndex = 0",
            "        for _ in range(8):",
            "            fieldIndex += 1",
            "            append(Packed, Owned[fieldIndex])",
            "    encode()",
        ]
    )
    read.append("    restore_counts()")
    return (
        "\n"
        + "\n".join(write + read)
        + "\n"
        + logic.replace("HEADER_SIZE", str(len(header)))
        .replace("HEADER_CHECKS", checks())
        .replace("SPEED_INDEX", str(header.index("speed") + 1))
        .replace("SCORE_INDEX", str(header.index("score") + 1))
        .replace("DEMAND_INDEX", str(header.index("generated") + 1))
    )


logic = """
def encode():
    token = "MA1-"
    if sectors > 0:
        token = "MA2-"
    checksum = 17
    zeros = 0
    fieldIndex = 0
    for _ in range(countof(Packed)):
        fieldIndex += 1
        if Packed[fieldIndex]==0:
            zeros += 1
        else:
            flush_zeros()
            word = Packed[fieldIndex]
            emit_word()
    flush_zeros()
    word = checksum
    emit_word()
    clear(Packed)

def save_game():
    capture_game()
    clear(SaveCode)
    append(SaveCode,token)
    reveal(SaveCode)
    mode = 15

def flush_zeros():
    if zeros>0:
        word = 0
        emit_word()
        word = zeros
        emit_word()
        zeros = 0

def emit_word():
    checksum = (checksum*131+word)%65521
    for _ in range(10):
        if not word<0:
            digit = word%16+1
            word = floor(word/16)
            if word>0:
                digit += 16
            else:
                word = -1
            token = join(token,Alphabet[digit])

def decode():
    clear(Packed)
    valid = 1
    # Allow grouped manual entry and newlines from an exported text file.
    if not length(token)>20000:
        rawCode = token
        token = ""
        cursor = 0
        for _ in range(length(rawCode)):
            cursor += 1
            symbol = letter(cursor,rawCode)
            # TurboWarp considers a tab equal to numeric zero. Use the
            # string contains block, never a numeric equality test here.
            if not contains(" \\n\\r\\t",symbol):
                token = join(token,symbol)
        symbol = ""
        rawCode = ""
    codeLength = length(token)
    version = letter(3,token)
    if codeLength>20000 or codeLength<8 or not letter(1,token)=="M" or not letter(2,token)=="A" or not (version=="1" or version=="2") or not letter(4,token)=="-":
        valid = 0
    if valid==1:
        cursor = 4
        checksum = 17
        factor = 1
        zeros = 0
        word = 0
        for _ in range(codeLength-4):
            cursor += 1
            if valid==1:
                digit = indexof(Alphabet,letter(cursor,token))-1
                if digit<0 or factor>68719476736:
                    valid = 0
                else:
                    word += factor*(digit%16)
                    if digit>15:
                        factor = factor*16
                    else:
                        if cursor==codeLength:
                            if not checksum==word or zeros==1:
                                valid = 0
                        else:
                            checksum = (checksum*131+word)%65521
                            if zeros==1:
                                if word<1 or word+countof(Packed)>7760:
                                    valid = 0
                                else:
                                    for _ in range(word):
                                        append(Packed,0)
                                zeros = 0
                            else:
                                if word==0:
                                    zeros = 1
                                else:
                                    if countof(Packed)<7760:
                                        append(Packed,word)
                                    else:
                                        valid = 0
                        factor = 1
                        word = 0
        pcount = Packed[3]
        acount = Packed[4]
        expected = HEADER_SIZE+6+pcount*3+acount*6+pcount*pcount*2+acount*pcount*2
        if version==2:
            expected += 8
        if version==1 and (pcount>16 or acount>80):
            valid = 0
        if not factor==1 or not expected==countof(Packed) or Packed[1]<1 or Packed[1]>8 or pcount<2 or pcount>24 or acount>120:
            valid = 0
    if valid==1:
        validate_fields()
    if valid==1:
        restore_game()
    else:
        mode = 16
    token = ""
    clear(Packed)
    last = clock

def validate_fields():
HEADER_CHECKS
    if Packed[SPEED_INDEX]==2:
        valid = 0
    cursor = HEADER_SIZE
    for _ in range(6):
        cursor += 1
        if Packed[cursor]>1:
            valid = 0
    for _ in range(pcount):
        if Packed[cursor+1]<60 or Packed[cursor+1]>150 or not Packed[cursor+1]%30==0:
            valid = 0
        if Packed[cursor+2]<3 or Packed[cursor+2]>5 or Packed[cursor+3]>20000:
            valid = 0
        cursor += 3
    firstFlight = cursor
    flightIndex = 0
    for _ in range(acount):
        flightIndex += 1
        sourcePort = Packed[cursor+1]
        destPort = Packed[cursor+2]
        seatCount = Packed[cursor+3]
        twin = Packed[cursor+6]
        if sourcePort>pcount or destPort>pcount or twin>acount or Packed[cursor+5]>pcount+2:
            valid = 0
        if (sourcePort==0 and destPort>0) or (sourcePort>0 and destPort==0) or (sourcePort>0 and sourcePort==destPort):
            valid = 0
        if seatCount<24 or seatCount>48 or not seatCount%12==0 or Packed[cursor+4]>60000:
            valid = 0
        if twin>0:
            if twin==flightIndex or not Packed[firstFlight+twin*6]==flightIndex or sourcePort==0:
                valid = 0
        cursor += 6
    counted = Packed[SCORE_INDEX]
    for _ in range(pcount*pcount):
        if Packed[cursor+2]>Packed[cursor+1]:
            valid = 0
        counted += Packed[cursor+1]
        cursor += 2
    flightIndex = 0
    for _ in range(acount):
        loaded = 0
        for _ in range(pcount):
            if Packed[cursor+2]>Packed[cursor+1]:
                valid = 0
            loaded += Packed[cursor+1]
            cursor += 2
        if loaded>Packed[firstFlight+flightIndex*6+3] or (loaded>0 and Packed[firstFlight+flightIndex*6+1]==0):
            valid = 0
        counted += loaded
        flightIndex += 1
    if not counted==Packed[DEMAND_INDEX]:
        valid = 0
    if version==2:
        validate_sectors()

def validate_sectors():
    # Check ID uniqueness and original opening order without touching the
    # current network. Corners need an earlier side sector as a neighbor.
    ownedCount = 0
    clear(DecodedSites)
    fieldIndex = 0
    for _ in range(8):
        fieldIndex += 1
        outerID = Packed[expected-8+fieldIndex]
        if outerID>0:
            if outerID<3 or outerID>pcount or indexof(DecodedSites,outerID)>0:
                valid = 0
            ownedCount += 1
        append(DecodedSites,outerID)
    if ownedCount==0 or pcount-ownedCount<2 or pcount-ownedCount>16:
        valid = 0
    if Packed[SCORE_INDEX]<SectorCost[ownedCount]:
        valid = 0
    corner = 0
    for _ in range(4):
        corner += 1
        sideA = 2
        sideB = 4
        cornerIndex = 1
        if corner>2:
            sideA = 7
            cornerIndex += 5
        if corner%2==0:
            sideB = 5
            cornerIndex += 2
        outerID = DecodedSites[cornerIndex]
        if outerID>0 and not (DecodedSites[sideA]>0 and DecodedSites[sideA]<outerID) and not (DecodedSites[sideB]>0 and DecodedSites[sideB]<outerID):
            valid = 0
    clear(DecodedSites)

def restore_counts():
    substep = elapsed - floor(elapsed * 10 + 0.000001) / 10
    Waiting[1] = 0
    Waiting[2] = 0
    i = 0
    for _ in range(ports):
        i += 1
        if Alarm[i]>warning:
            warning = Alarm[i]
            danger = i
        j = 0
        for _ in range(ports):
            j += 1
            Waiting[i] = Waiting[i]+Queue[(i-1)*24+j]
        Motion[48+i] = Waiting[i]/Capacity[i]
        if Motion[48+i]>1:
            Motion[48+i] = 1
    r = 0
    for _ in range(active):
        r += 1
        if From[r]>0:
            measure()
            if Partner[r]==0 or Partner[r]>r:
                Gates[From[r]] = Gates[From[r]]+1
                Gates[To[r]] = Gates[To[r]]+1
            j = 0
            for _ in range(ports):
                j += 1
                Load[r] = Load[r]+Cargo[(r-1)*24+j]
    dirty = 1
    held = 0
    captured = 0
    paused = 1
    message = 17
    messageTime = 4
    mode = 1
"""
