// Drive the packaged sound blocks without an output device. Finish a song
// by resolving its sound-bank promise, the same signal as natural playback.
const assert = require("node:assert/strict");

module.exports = async ({
  vm,
  v,
  click,
  step,
  tick,
  mode,
  hasArt,
  load,
  example,
}) => {
  const rt = vm.runtime;
  const stage = rt.getTargetForStage();
  const fx = rt.targets.find((t) => t.getName() === "Dispatch");
  const tracks = stage.sprite.sounds;
  assert.equal(tracks.length, 6);
  tracks.forEach((song, index) => {
    assert.equal(song.dataFormat, "mp3");
    assert(!song.broken && song.sampleCount / song.rate > 120);
    song.soundId = index + 1;
  });
  const history = [];
  let playing = null;
  function finish() {
    const current = playing;
    playing = null;
    current?.resolve();
  }
  stage.sprite.soundBank = {
    setEffects() {},
    playSound(target, id) {
      assert.equal(target, stage);
      assert.equal(playing, null, "overlapping songs");
      assert.equal(id, +v.nowPlaying);
      history.push(id);
      return new Promise((resolve) => {
        playing = { id, resolve };
      });
    },
    stop(target, id) {
      if (target === stage && id === playing?.id) finish();
    },
    stopAllSounds: finish,
  };
  let chimes = 0;
  fx.sprite.soundBank = {
    setEffects() {},
    playSound() {
      chimes++;
    },
    stop() {},
    stopAllSounds() {},
  };
  // Drive Scratch's wait blocks with the same synthetic clock as the game.
  rt.updateCurrentMSecs = () => {
    rt.currentMSecs = rt.ioDevices.clock.projectTimer() * 1000;
  };
  const ended = async () => {
    const before = history.length;
    finish();
    await new Promise((resolve) => setImmediate(resolve));
    step(8);
    assert.equal(history.length, before + 1);
    assert.notEqual(history.at(-1), history.at(-2));
  };
  vm.greenFlag();
  step(12);
  assert.equal(history.length, 1);
  assert.equal(stage.volume, 35);
  for (let n = 0; n < 12; n++) await ended();
  for (const start of [0, 6])
    assert.equal(new Set(history.slice(start, start + 6)).size, 6);
  click(0, -44);
  mode(11);
  hasArt("song" + playing.id);
  click(0, 70);
  mode(19);
  hasArt("home", "music", "playing0", "titles", "mute0");
  for (let n = 1; n <= 6; n++) {
    click(0, 70 - 22 * n);
    step(2);
    assert.equal(playing.id, n);
  }
  step(10);
  click(0, 48);
  tick();
  assert(v.Motion[29] > 1 && v.Motion[29] < 6);
  assert.equal(playing.id, 1);
  click(120, -104);
  step(3);
  assert.notEqual(playing.id, 1);
  const beforeMute = playing;
  click(-120, -104);
  step(2);
  assert.equal(stage.volume, 0);
  hasArt("playing1", "mute1");
  click(0, -104);
  mode(11);
  hasArt("song0");
  click(117, -11);
  click(117, -11);
  assert.equal(chimes, 1);
  assert.equal(fx.volume, 75);
  assert.equal(playing, beforeMute, "mute must not restart a song");
  click(0, -104);
  await load(example, false);
  mode(1);
  assert.equal(playing, beforeMute);
  assert.equal(stage.volume, 0);
  const pausedAt = v.elapsed;
  click(204, 160);
  click(144, 102);
  mode(19);
  hasArt("sea", "shade", "music", "mute1");
  await ended();
  click(-120, -104);
  step(3);
  assert.equal(stage.volume, 35);
  assert.equal(v.elapsed, pausedAt);
  click(0, -104);
  mode(6);
  click(-60, -90);
  mode(1);
  assert.equal(v.elapsed, pausedAt);
  vm.stopAll();
  assert.equal(playing, null);
  console.log(
    "OK two shuffles, manual selection, skip, mute, chime, load and in-game music",
  );
};
