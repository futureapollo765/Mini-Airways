"""Build matching save and load stacks from one bounded MA1 field schema."""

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


def source():
    write = ["def save_game():", "    clear(Packed)"]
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
                    "        address = floor((fieldIndex-1)/ports)*16+(fieldIndex-1)%ports+1"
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
    write.append("    encode()")
    read.append("    restore_counts()")
    return (
        "\n"
        + "\n".join(write + read)
        + "\n"
        + logic.replace("HEADER_SIZE", str(len(header)))
    )


logic = """
def encode():
    token = "MA1-"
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
    clear(SaveCode)
    append(SaveCode,token)
    reveal(SaveCode)
    clear(Packed)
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
    codeLength = length(token)
    if codeLength>20000 or codeLength<8 or not letter(1,token)=="M" or not letter(2,token)=="A" or not letter(3,token)=="1" or not letter(4,token)=="-":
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
                                if word<1 or word+countof(Packed)>4000:
                                    valid = 0
                                else:
                                    for _ in range(word):
                                        append(Packed,0)
                                zeros = 0
                            else:
                                if word==0:
                                    zeros = 1
                                else:
                                    append(Packed,word)
                        factor = 1
                        word = 0
        pcount = Packed[3]
        acount = Packed[4]
        expected = HEADER_SIZE+6+pcount*3+acount*6+pcount*pcount*2+acount*pcount*2
        if not factor==1 or not expected==countof(Packed) or Packed[1]<1 or Packed[1]>8 or pcount<2 or pcount>16 or acount>80:
            valid = 0
    if valid==1:
        cursor = HEADER_SIZE+6+pcount*3
        for _ in range(acount):
            if Packed[cursor+1]>pcount or Packed[cursor+2]>pcount or Packed[cursor+6]>acount or Packed[cursor+5]>pcount+2:
                valid = 0
            cursor += 6
    if valid==1:
        restore_game()
    else:
        mode = 16
    token = ""
    clear(Packed)
    last = clock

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
            Waiting[i] = Waiting[i]+Queue[(i-1)*16+j]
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
                Load[r] = Load[r]+Cargo[(r-1)*16+j]
    dirty = 1
    held = 0
    captured = 0
    paused = 1
    message = 17
    messageTime = 4
    mode = 1
"""
