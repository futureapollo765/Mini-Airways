// Exercise the publisher's actual detached block in a local Scratch VM.
const assert = require("node:assert/strict");
const { execFileSync } = require("node:child_process");
const { ScratchStorage } = require("scratch-storage");

module.exports = async (VM, project) => {
  const upload = execFileSync(
    "python3",
    [
      "-B",
      "-c",
      [
        "import io, sys",
        "from tools.scratch_upload import prepare",
        "output = io.BytesIO()",
        "prepare(io.BytesIO(sys.stdin.buffer.read()), output, 582)",
        "sys.stdout.buffer.write(output.getvalue())",
      ].join("\n"),
    ],
    { cwd: __dirname, input: project, maxBuffer: 16_000_000 },
  );
  const name = "☁ World best PAX";
  async function open() {
    const vm = new VM();
    if (process.env.TURBOWARP_VM)
      vm.setCompilerOptions({ enabled: process.env.TW_COMPILE !== "0" });
    const rt = vm.runtime;
    vm.attachStorage(new ScratchStorage());
    await vm.loadProject(upload);
    const sensor = vm.editingTarget;
    assert.equal(sensor.getName(), "Airport input");
    assert(sensor.blocks.getBlock("restoreButton"));
    const fields = rt.targets.find((t) => t.getName() === "Dispatch").variables;
    assert.equal(+fields.VpublishedPax.value, 582);
    const cloud = rt.getTargetForStage().variables.VworldPax;
    assert(cloud.isCloud && cloud.name === name);
    assert.equal(+cloud.value, 0);
    const writes = [];
    vm.setCloudProvider({
      updateVariable(key, value) {
        assert.equal(key, name);
        writes.push(+value);
      },
      requestCloseConnection() {},
    });
    let now = 0;
    const step = rt.sequencer.stepThread.bind(rt.sequencer);
    rt.sequencer.stepThread = (thread) => {
      step(thread);
      rt.requestRedraw();
    };
    rt.currentStepTime = 1000 / 30;
    rt.updateCurrentMSecs = () => { rt.currentMSecs = now; };
    rt.ioDevices.clock.projectTimer = () => now / 1000;
    const tick = (frames = 180) => {
      for (let i = 0; i < frames; i++) {
        now += 34;
        rt._step();
      }
    };
    const receive = (n) =>
      vm.postIOData("cloud", { varUpdate: { name, value: String(n) } });
    const click = () =>
      rt.toggleScript("restoreButton", { target: sensor, stackClick: true });
    return { vm, writes, fields, receive, click, tick };
  }

  // A fresh editor can explicitly recover from zero. Replaying the game
  // in that tab must not treat our own unconfirmed write as a server reply.
  const a = await open();
  a.tick();
  a.click();
  a.tick(60);
  assert.deepEqual(a.writes, []);
  a.tick();
  assert.deepEqual(a.writes, [582]);
  a.vm.greenFlag();
  a.tick(10);
  a.fields.VearnedBest.value = 620;
  a.tick();
  assert.deepEqual(a.writes, [582]);
  a.vm.stopAll();

  const b = await open();
  for (const bad of ["", -1, 2.5, "1e2", "026", "9".repeat(256)]) {
    b.receive(bad);
    b.click();
    b.tick();
    assert.deepEqual(b.writes, []);
  }
  // Even a transient change to the current score cancels a pending restore.
  b.receive(26);
  b.click();
  b.tick(30);
  b.receive(31);
  b.tick(30);
  b.receive(26);
  b.tick();
  assert.deepEqual(b.writes, []);
  b.vm.greenFlag();
  b.tick();
  assert.deepEqual(b.writes, []);
  b.click();
  b.tick();
  assert.deepEqual(b.writes, [582]);
  b.receive(26);
  b.click();
  b.tick();
  b.vm.greenFlag();
  b.tick();
  b.click();
  b.tick();
  assert.deepEqual(b.writes, [582]);
  b.vm.stopAll();

  const c = await open();
  c.receive(26);
  c.click();
  c.tick(30);
  c.receive(650);
  c.tick(30);
  c.receive(26);
  c.tick();
  c.click();
  c.tick();
  c.vm.greenFlag();
  c.tick(12);
  c.receive(26);
  c.click();
  c.tick();
  assert.deepEqual(c.writes, []);
  assert.equal(+c.fields.VworldRecord.value, 650);
  c.vm.stopAll();

  const d = await open();
  for (const n of [582, 583, 0]) {
    d.receive(n);
    d.click();
    d.tick();
    assert.deepEqual(d.writes, []);
  }
  d.vm.stopAll();
  console.log("OK manual record restoration, cancellation and fresh sessions");
};
