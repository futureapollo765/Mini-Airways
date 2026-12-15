// Two independent instances of the packaged project. Relay packets through
// Scratch's cloud I/O API in memory, without connecting to any public project.
const assert = require("node:assert/strict");
const { ScratchStorage } = require("scratch-storage");
const label = "☁ World best PAX";

async function player(VM, project) {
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

  let clock = 0;
  const writes = [];
  vm.setCloudProvider({
    updateVariable(name, value) {
      assert.equal(name, label);
      assert.match(String(value), /^[1-9][0-9]{0,6}$/);
      assert.equal(+value, read("earnedBest"));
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
      if (name === "records") digits = "";
      if (name === "localUnit" || (name === "paxUnit" && read("px") < 0))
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
  start();
  return {
    vm,
    read,
    receive,
    writes,
    tick,
    click,
    start,
    digits: () => digits,
    unit: () => unit,
  };
}

module.exports = async (VM, project) => {
  const a = await player(VM, project);
  const b = await player(VM, project);
  assert.equal(a.digits(), "");
  assert.equal(b.digits(), "");
  a.click(0, 3);
  a.click(0, 27);
  a.click(-69, -77);
  a.click(-95, 26, 83, -27);
  a.click(155, 160);
  assert.equal(a.read("speed"), 3);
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
  a.tick(18);
  b.tick(18);
  assert.deepEqual(
    a.writes.map((w) => w.score),
    [first, high, high],
  );
  assert.equal(b.digits(), String(high));
  a.receive(first);
  a.tick(18);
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
