// Two independent instances of the packaged project. Relay packets through
// Scratch's cloud I/O API in memory, without connecting to any public project.
const assert = require("node:assert/strict");
const { ScratchStorage } = require("scratch-storage");
const label = "☁ World best PAX";

async function player(VM, project, initial = null, published = 0) {
  const vm = new VM();
  if (process.env.TURBOWARP_VM)
    vm.setCompilerOptions({ enabled: process.env.TW_COMPILE !== "0" });
  const rt = vm.runtime;
  vm.attachStorage(new ScratchStorage());
  await vm.loadProject(project);
  const stage = rt.getTargetForStage().variables;
  const sprite = rt.targets.find((t) => t.getName() === "Dispatch");
  const fields = { ...stage, ...sprite.variables };
  const read = (name) => +fields["V" + name].value;
  assert(stage.VworldPax.isCloud);
  assert.equal(stage.VworldPax.name, label);
  assert.equal(+stage.VworldPax.value, 0);
  assert(!sprite.variables.VworldPax);
  assert.equal(read("publishedPax"), 0);
  fields.VpublishedPax.value = published;

  let clock = 0;
  const writes = [];
  vm.setCloudProvider({
    updateVariable(name, value) {
      assert.equal(name, label);
      assert.match(String(value), /^[1-9][0-9]{0,6}$/);
      assert.equal(+value, read("earnedBest"));
      assert(read("cloudSample") > 0);
      assert(+value > read("cloudSample"));
      assert(+value > published);
      assert(+value >= read("worldRecord"));
      assert(clock - read("cloudSince") >= 2);
      if (writes.length) assert(clock - writes.at(-1).time >= 1);
      writes.push({ time: clock, score: +value });
    },
    requestCloseConnection() {},
  });
  const receive = (score) =>
    vm.postIOData("cloud", {
      varUpdate: { name: label, value: String(score) },
    });

  // Read the actual digit costumes selected in the left column of both menus.
  let art = "",
    unit = "",
    digits = "";
  Object.defineProperty(sprite.variables.Vartwork, "value", {
    get: () => art,
    set(name) {
      art = name;
      if (name === "records") {
        digits = "";
        unit = "";
      }
      if (
        ["localUnit", "savedUnit", "noRecord", "syncRecord"].includes(name) ||
        (name === "paxUnit" && read("px") < 0)
      )
        unit = name;
      if (
        /^d\d$/.test(name) &&
        read("drawX") < 0 &&
        read("drawY") === read("recordY") - 10
      )
        digits = name.slice(1) + digits;
    },
  });
  const step = rt.sequencer.stepThread.bind(rt.sequencer);
  rt.sequencer.stepThread = (thread) => {
    step(thread);
    rt.requestRedraw();
  };
  rt.currentStepTime = 1000 / 30;
  rt.ioDevices.clock.projectTimer = () => clock;
  const tick = (frames = 1) => {
    for (let i = 0; i < frames; i++) {
      clock += 0.1;
      rt._step();
    }
  };
  const point = (x, y, isDown) => {
    vm.postIOData("mouse", {
      x: x + 240,
      y: 180 - y,
      isDown,
      canvasWidth: 480,
      canvasHeight: 360,
    });
    tick();
  };
  function click(x, y, u = x, w = y) {
    point(x, y, true);
    point(u, w, false);
  }
  function start() {
    vm.greenFlag();
    tick(10);
    assert.equal(read("mode"), 10);
  }
  if (initial !== null) receive(initial);
  start();
  return {
    vm,
    read,
    earn: (score) => {
      fields.VearnedBest.value = score;
    },
    receive,
    writes,
    tick,
    click,
    start,
    digits: () => digits,
    unit: () => unit,
  };
}

function fly(a) {
  a.click(0, 3);
  a.click(0, 27);
  a.click(-69, -77);
  a.click(-95, 26, 83, -27);
  a.click(155, 160);
  assert.equal(a.read("speed"), 3);
}

module.exports = async (VM, project) => {
  // No packet is different from a world record of zero. Simulate a real
  // flight with a provider attached that never sends its initial snapshot.
  const cold = await player(VM, project);
  assert.equal(cold.unit(), "syncRecord");
  cold.tick(40);
  assert.equal(cold.unit(), "noRecord");
  fly(cold);
  cold.tick(100);
  assert(cold.read("earnedBest") > 0);
  cold.click(204, 160);
  cold.tick(15);
  cold.click(60, -90);
  cold.tick(15);
  assert.equal(cold.read("mode"), 10);
  assert.equal(cold.digits(), "");
  assert(cold.read("best") > 0);
  assert.equal(cold.writes.length, 0);
  // A low startup packet immediately followed by the real record must
  // never authorize the pending score, even from Home.
  cold.receive(1);
  cold.tick(14);
  cold.receive(582);
  cold.tick(30);
  assert.equal(cold.digits(), "582");
  assert.equal(cold.unit(), "paxUnit");
  assert.equal(cold.writes.length, 0);
  cold.vm.stopAll();
  console.log("OK missing initial cloud data, delayed updates and Home redraw");

  // The Scratch log fell from 582 to 5 and later ended at 26. Replaying
  // that sequence should never reduce a record or submit a spectator score.
  const scratch = await player(VM, project, 582);
  const turbo = await player(VM, project, 2130);
  assert.equal(scratch.digits(), "582");
  assert.equal(turbo.digits(), "2130");
  for (const x of [5, 106, 7, 21, 26]) {
    scratch.receive(x);
    scratch.tick(4);
    assert.equal(scratch.digits(), "582");
  }
  scratch.earn(582);
  scratch.tick(30);
  assert.equal(scratch.writes.length, 0);
  scratch.start();
  assert.equal(scratch.digits(), "582");
  assert.equal(scratch.read("earnedBest"), 0);
  assert.equal(turbo.digits(), "2130");
  assert.equal(turbo.writes.length, 0);
  scratch.vm.stopAll();
  turbo.vm.stopAll();

  // A site-specific snapshot is a read-only floor, never a cloud write.
  const hosted = await player(VM, project, null, 582);
  assert.equal(hosted.digits(), "582");
  assert.equal(hosted.unit(), "savedUnit");
  hosted.receive(26);
  hosted.earn(582);
  hosted.tick(35);
  assert.equal(hosted.digits(), "582");
  assert.equal(hosted.unit(), "savedUnit");
  hosted.earn(600);
  for (const value of [0, -1, " ", "026", "1e2", "3.5", "bad", "9".repeat(256)]) {
    hosted.receive(value);
    hosted.tick(22);
    assert.equal(hosted.digits(), "582");
    assert.equal(hosted.writes.length, 0);
  }
  hosted.receive(582);
  hosted.tick(5);
  assert.equal(hosted.unit(), "paxUnit");
  hosted.tick(10);
  assert.equal(hosted.writes.length, 0);
  hosted.receive(2130);
  hosted.tick(30);
  assert.equal(hosted.writes.length, 0);
  assert.equal(hosted.digits(), "2130");
  hosted.earn(2131);
  hosted.tick(5);
  assert.deepEqual(hosted.writes.map((w) => w.score), [2131]);
  // A later record from another player cancels the previous player's retry.
  hosted.receive(2250);
  hosted.tick();
  hosted.receive(26);
  hosted.tick(30);
  assert.equal(hosted.digits(), "2250");
  assert.equal(hosted.writes.length, 1);
  hosted.vm.stopAll();

  const recovered = await player(VM, project, 26, 582);
  recovered.earn(582);
  recovered.tick(30);
  assert.equal(recovered.writes.length, 0);
  recovered.earn(583);
  recovered.tick();
  assert.deepEqual(recovered.writes.map((w) => w.score), [583]);
  assert.equal(recovered.digits(), "583");
  assert.equal(recovered.unit(), "localUnit");
  recovered.vm.stopAll();
  console.log(
    "OK independent providers, regressing cloud history and saved record floor",
  );

  const a = await player(VM, project, 1);
  const b = await player(VM, project);
  assert.equal(a.digits(), "1");
  assert.equal(b.digits(), "");
  fly(a);
  for (let i = 0; i < 75 && !a.writes.length; i++) a.tick();
  assert.equal(a.writes.length, 1);
  const first = a.writes[0].score;
  assert.equal(first, a.read("score"));
  assert.equal(a.read("recordHere"), 1);
  b.receive(first);
  b.tick(8);
  assert.equal(b.digits(), String(first));
  assert.equal(b.unit(), "paxUnit");
  assert.equal(b.read("recordHere"), 0);
  assert.equal(b.read("best"), 0);

  // A second landing is batched while playing and flushed on pause.
  for (let i = 0; i < 75 && a.read("score") === first; i++) a.tick();
  const high = a.read("score");
  assert(high > first);
  assert.equal(a.writes.length, 1);
  a.click(204, 160);
  a.tick(3);
  assert.equal(a.writes.length, 2);
  assert.equal(a.writes[1].score, high);
  b.click(0, 3);
  b.click(0, 27);
  b.click(138, -117);
  b.tick(15);
  assert.equal(b.read("mode"), 8);
  b.receive(high);
  b.tick(10);
  assert.equal(b.digits(), String(high));

  // A lower packet arrived late. Only the player who earned the record may
  // repair the race, and only once. A tie must not cause another submission.
  a.receive(first);
  b.receive(first);
  a.tick(25);
  b.tick(25);
  assert.deepEqual(
    a.writes.map((w) => w.score),
    [first, high, high],
  );
  assert.equal(b.digits(), String(high));
  a.receive(first);
  a.tick(25);
  a.receive(high);
  a.tick(12);
  assert.equal(a.writes.length, 3);
  a.click(60, -90);
  a.tick(8);
  assert.equal(a.digits(), String(high));
  assert.equal(a.unit(), "localUnit");
  assert.equal(b.writes.length, 0);

  // The spectator starts a new network. Matching the old record is silent,
  // and beating it updates the first player's idle Home screen.
  b.receive(high);
  b.click(0, -104);
  b.click(-69, -77);
  b.click(-95, 26, 83, -27);
  b.click(155, 160);
  for (let i = 0; i < 180 && !b.writes.length; i++) b.tick();
  assert.equal(b.writes.length, 1);
  const next = b.writes[0].score;
  assert(next > high);
  a.receive(next);
  a.tick(8);
  assert.equal(a.digits(), String(next));
  assert.equal(a.unit(), "paxUnit");
  for (const score of [-1, 500.5, "bad", "9".repeat(256), 10000000]) {
    a.receive(score);
    a.tick(2);
    assert.equal(a.digits(), String(next));
  }
  a.receive(9999999);
  a.tick(8);
  assert.equal(a.digits(), "9999999");
  assert.equal(a.read("recordHere"), 0);
  assert.equal(a.read("best"), high);
  a.start();
  assert.equal(a.digits(), "9999999");
  assert.equal(a.read("best"), 0);
  assert.equal(a.writes.length, 3);
  assert.equal(b.writes.length, 1);
  a.vm.stopAll();
  b.vm.stopAll();
  console.log(
    "OK two-player cloud scores, local labels, delayed updates and bounded retries",
  );
};
