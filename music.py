"""The embedded playlist, in the same order as the Stage Sounds tab."""

from pathlib import Path

tracks = (
    "Something In the Air",
    "First Snow",
    "Waves",
    "2 Hour Delay",
    "Windows Down",
    "Snow Drift",
)
volume = 35
rate = 24000
frame_size = 192
samples_per_frame = 576


def file(title):
    return Path("music", title.lower().replace(" ", "-") + ".mp3")


def samples(size):
    # MPEG-2 Layer III, 64 kb/s at 24 kHz, with no padding or tags.
    assert size > 0 and size % frame_size == 0
    return size // frame_size * samples_per_frame


def duration(title):
    seconds = round(samples(file(title).stat().st_size) / rate)
    return f"{seconds // 60}:{seconds % 60:02}"


# Only the Stage waits on music. The Pen loop, text prompt and Dispatch
# sound effects can all run while a track is playing.
source = f"""
def on_play_music():
    stop_stage_threads()
    while True:
        choose_track()
        listen(nowPlaying)
        rest(0.2)

def on_music_volume():
    set_volume({volume} * (1 - musicMuted))

def choose_track():
    # An explicit choice starts a fresh shuffle with that track first.
    # -1 requests a fresh shuffle on the green flag.
    if remaining == 0 or not requestedSong == 0:
        clear(Playlist)
        remaining = 0
        for _ in range({len(tracks)}):
            remaining += 1
            append(Playlist, remaining)
    if requestedSong > 0:
        trackSlot = requestedSong
    else:
        if remaining == {len(tracks)} and nowPlaying > 0:
            trackSlot = rand(1, remaining - 1)
            if not trackSlot < nowPlaying:
                trackSlot += 1
        else:
            trackSlot = rand(1, remaining)
    requestedSong = 0
    nowPlaying = Playlist[trackSlot]
    Playlist[trackSlot] = Playlist[remaining]
    remaining += -1
"""
