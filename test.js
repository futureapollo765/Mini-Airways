const VM = require(process.env.TURBOWARP_VM || "scratch-vm"),
  fs = require("fs"),
  assert = require("node:assert/strict");
const vm = new VM(),
  rt = vm.runtime;
async function run() {
  if (process.env.TURBOWARP_VM)
    vm.setCompilerOptions({ enabled: process.env.TW_COMPILE !== "0" });
  vm.attachStorage(new (require("scratch-storage").ScratchStorage)());
  await vm.loadProject(fs.readFileSync(process.argv[2] || "Mini Airways.sb3"));

  const fields = { ...rt.targets[0].variables, ...rt.targets[1].variables };
  const v = new Proxy(
    {},
    {
      get: (_, k) => (fields["V" + k] || fields["L" + k]).value,
      set: (_, k, x) => {
        (fields["V" + k] || fields["L" + k]).value = x;
        return true;
      },
    },
  );
  // The TurboWarp compiler can inline Pen blocks. Observe costume choices
  // on the Dispatch sprite in both runtimes, before stamping.
  let choices = 0,
    glyphs = "",
    artwork = v.artwork;
  Object.defineProperty(fields.Vartwork, "value", {
    get() {
      return artwork;
    },
    set(name) {
      choices++;
      artwork = name;
      if (typeof name === "string" && name.startsWith("glyph"))
        glyphs += name.slice(5);
    },
  });
  const seq = rt.sequencer,
    stepThread = seq.stepThread.bind(seq);
  seq.stepThread = (thread) => {
    stepThread(thread);
    rt.requestRedraw();
  };
  let time = 0;
  rt.currentStepTime = 1000 / 30;
  rt.ioDevices.clock.projectTimer = () => time;
  function tick(dt = 0.04) {
    time += dt;
    rt._step();
  }
  function mouse(x, y, isDown, advance = true) {
    vm.postIOData("mouse", {
      x: x + 240,
      y: 180 - y,
      isDown,
      canvasWidth: 480,
      canvasHeight: 360,
    });
    if (advance) tick();
  }
  function quickTap(x, y) {
    mouse(x, y, true, false);
    mouse(x, y, false, false);
    // Give the stage hat and Dispatch a turn without observing down.
    tick();
    tick();
    tick();
  }
  function click(x, y, u = x, w = y) {
    mouse(x, y, true);
    mouse(u, w, false);
  }
  vm.greenFlag();
  for (let warm = 0; warm < 10; warm++) tick();
  assert.equal(rt.targets.length, 19);
  const eq = (a, b, label = "") =>
    assert.equal(+a, +b, label + " expected " + b + " got " + a);
  const mode = (b) => eq(v.mode, b, "screen");
  const sum = (a) => a.reduce((x, y) => x + Number(y), 0);
  const network = () => {
    let gates = Array(16).fill(0),
      planes = 0;
    for (let i = 0; i < v.active; i++) {
      let a = +v.From[i],
        b = +v.To[i];
      if (a) {
        assert(a !== b && b > 0);
        planes++;
        if (!+v.Partner[i] || v.Partner[i] > i + 1) {
          gates[a - 1]++;
          gates[b - 1]++;
        }
        if (+v.Partner[i]) eq(v.Partner[v.Partner[i] - 1], i + 1);
      }
      eq(sum(v.Cargo.slice(i * 16, i * 16 + 16)), v.Load[i], "manifest");
      assert(+v.Load[i] <= +v.Seats[i]);
    }
    gates.forEach((count, i) => {
      eq(count, v.Gates[i], "gates");
      assert(count <= v.Limit[i]);
      eq(v.Waiting[i], sum(v.Queue.slice(i * 16, i * 16 + 16)), "queue total");
    });
    eq(v.links + sum(gates) / 2, v.total, "route permits");
    return planes;
  };
  const pos = (i) => [+v.X[i - 1], +v.Y[i - 1]];
  const link = (a, b) => click(...pos(a), ...pos(b));
  const route = (a, b) => click(...pos(a).map((x, i) => (x + pos(b)[i]) / 2));
  const start = () => {
    click(-69, -77);
    mode(1);
  };
  const reset = () => {
    vm.greenFlag();
    for (let warm = 0; warm < 10; warm++) tick();
    mode(10);
    click(0, 3);
    mode(13);
    click(0, 27);
    mode(0);
    start();
  };
  const step = (n) => {
    for (let i = 0; i < n; i++) tick(0.145);
  };
  const until = (f, n = 1500) => {
    for (let i = 0; i < n && !f(); i++) tick(0.145);
    assert(f(), "timeout at " + v.elapsed + " screen " + v.mode);
  };
  mode(10);
  quickTap(0, -91);
  mode(12);
  quickTap(0, -104);
  mode(10);
  click(0, -44);
  mode(11);
  click(117, -53);
  eq(v.reduced, 1);
  click(117, -53);
  eq(v.reduced, 0);
  click(117, 31);
  eq(v.labels, 0);
  click(117, 31);
  click(117, -11);
  eq(v.sound, 0);
  click(117, -11);
  click(0, -104);
  mode(10);
  click(0, 3);
  mode(13);
  click(0, 27);
  mode(0);
  click(-151, 125);
  mode(10);
  click(0, 3);
  mode(13);
  click(0, 27);
  mode(0);
  click(147, -9);
  eq(v.region, 2);
  click(-69, -77);
  mode(0);
  eq(v.message, 8);
  click(-147, -9);
  start();
  eq(v.ports, 2);
  eq(v.fleet, 4);
  eq(v.links, 4);
  click(108, 160);
  eq(v.paused, 1);
  let t = v.elapsed;
  step(3);
  eq(t, v.elapsed);
  click(191, -159);
  mode(5);
  click(120, -104);
  mode(18);
  click(-120, -104);
  mode(5);
  click(0, -104);
  click(204, 160);
  click(120, -39);
  mode(9);
  click(120, -104);
  eq(v.directoryPage, 0);
  click(0, -104);
  click(-60, -90);
  mode(1);
  click(...pos(1));
  mode(2);
  click(-120, -62);
  click(...pos(2));
  eq(network(), 1);
  link(2, 1);
  eq(network(), 1);
  eq(v.message, 2);
  click(204, 160);
  mode(6);
  click(-120, -39);
  eq(v.labels, 0);
  click(0, -39);
  eq(v.sound, 0);
  click(120, -39);
  mode(9);
  click(-138, 48);
  mode(3);
  click(-120, -104);
  eq(network(), 2);
  eq(v.links, 3);
  route(1, 2);
  mode(3);
  eq(v.service, 1);
  click(-120, -104);
  mode(3);
  eq(v.service, 2);
  v.kits = 1;
  click(-120, -62);
  eq(v.Seats[0], 24);
  eq(v.Seats[1], 36);
  route(1, 2);
  click(120, -104);
  eq(v.Change[1], -2);
  eq(v.message, 19);
  click(108, 160);
  click(155, 160);
  eq(v.speed, 3);
  until(() => v.score > 0);
  eq(network(), 1);
  eq(v.fleet, 3);
  eq(v.kits, 1, "recalled seat kit");
  route(1, 2);
  click(120, -104);
  mode(9);
  click(-138, 48);
  mode(3);
  click(0, -104);
  until(() => v.ports == 3);
  route(1, 2);
  mode(3);
  click(0, -62);
  eq(v.reroute, 1);
  click(...pos(3));
  eq(v.Change[0], 3);
  until(() => v.To[0] == 3);
  network();
  route(v.From[0], 3);
  mode(3);
  click(120, -62);
  until(() => v.fleet == 4);
  eq(network(), 0);
  console.log("OK controls, links, recall, reroute, close");
  reset();
  v.ports = 3;
  v.spawn = 999;
  v.nextPort = 999;
  v.Queue[2] = 7;
  v.Waiting[0] = 10;
  link(1, 2);
  link(2, 3);
  eq(v.Next[2], 2);
  click(155, 160);
  until(() => v.score == 13);
  eq(v.deliveredVia, 7);
  eq(sum(v.Waiting) + sum(v.Load), 0);
  network();
  console.log("OK two-leg transfers, no duplicate deliveries");
  reset();
  click(155, 160);
  until(() => v.mode == 4);
  eq(v.week, 2);
  eq(v.fleet, 6);
  eq(v.links, 6);
  click(-89, -64);
  eq(v.halls, 1);
  click(...pos(1));
  click(0, -62);
  eq(v.Capacity[0], 90);
  until(() => v.mode == 7);
  eq(v.warning, 20, "20 seconds at capacity");
  let initial = v.initial;
  click(-60, -90);
  mode(1);
  eq(v.initial, initial);
  eq(v.score, 0);
  eq(v.fleet, 4);
  console.log("OK weekly support, expansion, loss, replay");
  for (let [x, y, key] of [
    [-89, 18, "fleet"],
    [89, 18, "permits"],
    [89, -64, "kits"],
  ]) {
    v.mode = 4;
    let n = v[key];
    click(x, y);
    eq(v[key], +n + 1);
  }
  click(...pos(1));
  click(120, -62);
  eq(v.Limit[0], 4);
  link(1, 2);
  route(1, 2);
  click(-120, -62);
  eq(v.Seats[0], 36);
  v.pickup = 1;
  v.dropoff = 2;
  v.charter = 65;
  until(() => v.charters == 1);
  eq(v.kits, 1);
  click(204, 160);
  click(60, -90);
  mode(10);
  click(0, 3);
  mode(13);
  click(0, 27);
  mode(0);
  click(138, -117);
  mode(8);
  eq(v.High, v.score);
  click(0, -104);
  click(95, -77);
  mode(1);
  eq(v.daily, 1);
  let daySeed = v.initial;
  click(204, 160);
  click(60, -90);
  click(0, 3);
  mode(13);
  click(0, 27);
  click(95, -77);
  eq(v.initial, daySeed);
  console.log("OK bonuses, charter, logbook, daily seed");
  for (let i = 1; i <= 8; i++) {
    vm.greenFlag();
    for (let warm = 0; warm < 10; warm++) tick();
    click(0, 3);
    mode(13);
    click(0, 27);
    v.career = 18000;
    for (let j = 1; j < i; j++) click(147, -9);
    start();
    eq(v.region, i);
    v.ports = 8;
    v.fleet = 20;
    v.links = 20;
    v.total = 20;
    v.spawn = 999;
    for (let j = 1; j <= 8; j++) link(j, (j % 8) + 1);
    eq(network(), 8);
    assert(
      v.Next.every((x, j) => j % 16 >= 8 || j >= 128 || j % 17 === 0 || +x > 0),
    );
    link(1, 3);
    link(1, 4);
    eq(v.message, 4);
    network();
  }
  console.log("OK all charts, shortest paths, gate rejection");
  // Replay equal simulated time with identical starting state. Check the
  // airport opening, demand generator and flights, not just the clock.
  const clockTrial = (speed, frames, delta) => {
    reset();
    click(108, 160);
    link(1, 2);
    if (speed === 3) click(155, 160);
    v.seed = 314159;
    v.elapsed = 0;
    v.paused = 0;
    for (let i = 0; i < frames; i++) tick(delta);
    mode(1);
    eq(Math.round(v.elapsed * 1000), 45000);
    return JSON.stringify([
      v.seed,
      v.day,
      v.ports,
      v.generated,
      v.score,
      v.Waiting,
      v.Load,
      v.Progress,
      v.Queue,
      v.Cargo,
    ]);
  };
  const steady = clockTrial(1, 1350, 1 / 30);
  assert.equal(clockTrial(3, 450, 1 / 30), steady);
  assert.equal(clockTrial(3, 120, 0.125), steady);
  console.log("OK equal traffic at 1x and 3x, 30 and 8 frames per second");
  reset();
  click(155, 160);
  v.seed = 314159;
  let seen = 0;
  for (let i = 0; i < 2400; i++) {
    if (+v.mode === 4) click(89, -64);
    if (+v.mode === 7) break;
    if (seen < v.ports) {
      click(108, 160);
      for (let j = seen + 1; j <= v.ports; j++) if (j > 1) link(j - 1, j);
      seen = +v.ports;
      click(108, 160);
    }
    tick(0.145);
    eq(
      v.generated,
      sum(v.Waiting) + sum(v.Load) + Number(v.score),
      "passenger conservation",
    );
    if (i % 20 === 0) network();
  }
  console.log(
    "Endurance",
    v.week,
    v.ports,
    v.score,
    v.deliveredVia,
    v.generated,
    sum(v.Waiting) + sum(v.Load) + Number(v.score),
  );
  mode(7);
  eq(v.ports, 7);
  eq(v.score, 383);
  eq(v.deliveredVia, 164);
  eq(v.generated, 686);
  const load = async (code, restart = true) => {
    if (restart) {
      vm.greenFlag();
      step(6);
    }
    mode(10);
    click(0, 3);
    mode(13);
    let asked = false;
    rt.once("QUESTION", (q) => {
      asked = !!q;
    });
    click(0, -26);
    step(3);
    mode(14);
    assert(asked);
    rt.emit("ANSWER", code);
    await new Promise((resolve) => setImmediate(resolve));
    step(5);
  };
  const snapshot = async () => {
    click(204, 160);
    mode(6);
    click(-107, 4);
    mode(15);
    const code = v.SaveCode[0];
    assert(/^MA1-[0-9A-Z]+$/.test(code));
    // Read the actual letter stamps a player sees, including the final
    // partial page, and compare them with the exported Scratch list.
    click(122, -104);
    mode(17);
    eq(v.pageCount, Math.ceil(code.length / 120));
    click(-120, -104);
    eq(v.savePage, 1);
    let displayed = "";
    for (let page = 1; page <= v.pageCount; page++) {
      eq(v.savePage, page);
      glyphs = "";
      tick();
      displayed += glyphs;
      click(120, -104);
    }
    eq(v.savePage, v.pageCount);
    assert.equal(displayed, code);
    click(0, -104);
    mode(15);
    assert.equal(v.SaveCode[0], code);
    click(0, -104);
    mode(6);
    assert.equal(v.SaveCode.length, 0);
    assert.equal(v.token, "");
    const fields = [
      "region",
      "score",
      "generated",
      "fleet",
      "links",
      "seed",
      "initial",
      "ports",
      "week",
      "day",
      "deliveredVia",
      "career",
      "view",
      "pitch",
      "orbit",
      "charters",
      "total",
      "active",
      "speed",
      "paused",
      "charter",
      "camX",
      "camY",
      "magnify",
      "elapsed",
      "nextDay",
      "nextPort",
      "spawn",
      "labels",
      "sound",
      "reduced",
      "Waiting",
      "Gates",
      "Cargo",
      "Transit",
      "Queue",
      "Connecting",
      "From",
      "To",
      "Load",
      "Seats",
      "Partner",
      "Change",
      "Limit",
      "Capacity",
      "Badges",
      "Progress",
      "Alarm",
    ];
    const capture = () =>
      Object.fromEntries(fields.map((k) => [k, [v[k]].flat().map(Number)]));
    let before = capture();
    await load(code);
    mode(1);
    eq(v.paused, 1);
    network();
    let after = capture();
    for (const k of fields)
      if (k !== "paused")
        before[k].forEach((x, j) =>
          assert(
            Math.abs(x - after[k][j]) <=
              (["camX", "camY", "pitch", "orbit"].includes(k) ? 0.51 : 0.001),
            k + "[" + j + "] " + x + " vs " + after[k][j],
          ),
        );
    console.log("OK save round trip", code.length, "characters");
    return code;
  };
  reset();
  link(1, 2);
  step(25);
  let token = await snapshot();
  await load(token.slice(0, -1) + "!");
  mode(16);
  await load(token.slice(0, -3));
  mode(16);
  await load("");
  mode(13);
  await load(token.toLowerCase());
  mode(1);
  await load(" \n" + token.match(/.{1,4}/g).join(" \t") + "\r\n");
  mode(1);
  const careerBefore = +v.career;
  click(204, 160);
  click(60, -90);
  mode(10);
  await load(token.slice(0, -1) + (token.endsWith("0") ? "1" : "0"), false);
  mode(16);
  eq(v.career, careerBefore);
  assert.equal(v.rawCode, "");
  assert.equal(v.token, "");
  console.log("OK code paging, grouped text, checksum and safe rejection");
  reset();
  click(108, 160);
  const drag = (ax, ay, bx, by) => {
    mouse(ax, ay, true);
    mouse(bx, by, true);
    mouse(bx, by, false);
  };
  drag(0, 55, -60, 25);
  assert(v.camX > 59 && v.camY > 29);
  click(56, 160);
  eq(v.camX, 0);
  eq(v.camY, 0);
  link(1, 2);
  let flightTime = v.Duration[0];
  click(70, -159);
  eq(v.magnify, 1.25);
  click(32, -159);
  eq(v.magnify, 1);
  eq(v.Duration[0], flightTime);
  click(-91, 160);
  eq(v.view, 1);
  step(4);
  const arc = () => [
    Math.round((v.X[0] + v.X[1]) / 2),
    Math.round(
      (v.Y[0] + v.Y[1]) / 2 + (29 + v.Duration[0] * 1.5) * v.magnify * v.rise,
    ),
  ];
  assert(v.apex > 30);
  step(50);
  const settled = choices;
  step(6);
  eq(choices, settled, "a paused map should retain its ink");
  quickTap(204, 160);
  mode(6);
  quickTap(-60, -90);
  mode(1);
  const quarterPoint = (a, b) => (3 * a + b) / 4;
  quickTap(quarterPoint(...v.X), quarterPoint(...v.Y) + 0.75 * v.apex);
  mode(3);
  click(0, -104);
  console.log("OK short taps between frames and 3D path selection");
  click(...arc());
  mode(3);
  click(0, -104);
  drag(-10, -65, 57, -84);
  assert(v.orbit > 1 && v.pitch > 45);
  click(-100, -159);
  eq(v.panMode, 1);
  drag(-30, -80, 5, -68);
  assert(Math.abs(v.camX) > 1);
  click(70, -159);
  eq(v.Duration[0], flightTime);
  await snapshot();
  assert(v.orbit > 1 && v.pitch > 45);
  click(-34, -159);
  eq(v.pitch, 45);
  eq(v.orbit, 0);
  click(-91, 160);
  eq(v.view, 0);
  eq(v.X[0], v.WorldX[0]);
  eq(v.Y[1], v.WorldY[1]);
  console.log("OK 3D orbit, elevation, arcs, pan, camera save and reset");
  v.ports = 16;
  v.opening = 16;
  v.fleet = 35;
  v.total = 36;
  v.links = 35;
  // All the way out at RIO, the edge indicator lies at the upper left.
  quickTap(-223, 126);
  eq(v.X[15], 0);
  eq(v.Y[15], 0);
  mode(1);
  click(56, 160);
  click(122, -159);
  eq(v.X[15], 0);
  eq(v.Y[15], 0);
  click(56, 160);
  eq(v.magnify, 0.52);
  for (let i = 1; i <= 16; i++) {
    // Compact markers extend 16 units above and below their center.
    assert(Math.abs(v.X[i - 1]) < 210);
    assert(v.Y[i - 1] + 16 < 140 && v.Y[i - 1] - 16 > -112);
    if (i > 2) link(i - 1, i);
  }
  eq(network(), 15);
  click(108, 160);
  tick();
  eq(v.Next[15], 2);
  eq(v.Next[240], 15);
  console.log(
    "OK map drag, zoom, locate, all 16 airports and path independence",
  );
  await snapshot();

  // The upper bound is 16 airports with 5 gates apiece, 40 links
  // and two shuttles per link. Build a regular graph at that limit.
  reset();
  click(108, 160);
  v.ports = 16;
  v.links = v.total = 40;
  v.fleet = 80;
  v.Limit.fill(5);
  click(56, 160);
  for (let a = 1; a <= 16; a++) {
    for (const gap of a <= 8 ? [1, 2, 8] : [1, 2]) {
      const b = ((a - 1 + gap) % 16) + 1;
      link(a, b);
      mode(1);
      eq(v.message, 11);
      v.service = v.active;
      v.mode = 3;
      click(-120, -104);
    }
  }
  eq(network(), 80);
  eq(v.links, 0);
  eq(v.fleet, 0);
  click(204, 160);
  click(120, -39);
  mode(9);
  click(120, -104);
  eq(v.directoryPage, 1);
  click(-138, 48);
  mode(3);
  eq(v.service, 41);
  click(0, -104);
  mode(1);
  click(108, 160);
  until(() => v.elapsed >= 23.5);
  assert(v.score > 0);
  click(108, 160);
  click(-91, 160);
  eq(network(), 80);
  await snapshot();
  eq(network(), 80);
  eq(v.generated, sum(v.Waiting) + sum(v.Load) + Number(v.score));
  console.log("OK capacity, directory page two and 80 aircraft in 3D");

  // Start with the normal resources. Only fix the random stream.
  // Play through the outer islands using the same controls as a player.
  reset();
  v.seed = 314159;
  const hubs = [0, 0, 1, 1, 1, 2, 4, 2, 5, 4, 5, 3, 7, 10, 9, 8, 6];
  const upgrades = {
    2: ["seats", 1, 2],
    3: ["seats", 1, 2],
    4: ["hall", 1],
    5: ["hall", 2],
    6: ["plane", 1, 2],
    7: ["plane", 2, 5],
    8: ["plane", 1, 4],
  };
  let opened = 1;
  click(155, 160);
  for (let frame = 0; frame < 8100 && v.score < 4000; frame++) {
    assert.notEqual(+v.mode, 7, "premature overflow at " + v.elapsed);
    if (+v.mode === 4) {
      const [kind, a, b] = upgrades[v.week];
      click(kind === "seats" ? 89 : -89, kind === "plane" ? 18 : -64);
      click(108, 160);
      if (kind === "hall") {
        click(...pos(a));
        mode(2);
        click(0, -62);
        eq(v.Capacity[a - 1], 90);
      } else {
        route(a, b);
        mode(3);
        click(-120, kind === "plane" ? -104 : -62);
        eq(v.message, 11);
      }
      click(108, 160);
    }
    if (v.ports > opened) {
      opened = +v.ports;
      click(108, 160);
      click(56, 160);
      link(hubs[opened], opened);
      if (opened === 8) link(3, 7);
      eq(v.Gates[opened - 1], 1, "connected airport " + opened);
      click(108, 160);
      network();
    }
    tick(1 / 30);
    eq(
      v.generated,
      sum(v.Waiting) + sum(v.Load) + Number(v.score),
      "all passengers accounted for",
    );
  }
  mode(1);
  eq(v.ports, 16);
  assert(v.Gates.every((n) => n > 0));
  eq(network(), 19);
  assert(v.score >= 4000);
  console.log(
    "OK full playthrough",
    v.ports,
    "airports",
    v.score,
    "delivered in week",
    v.week,
  );
  await snapshot();
  // Keep the example text usable as a real, cross-player test fixture.
  const example = fs
    .readFileSync(
      require("node:path").join(__dirname, "docs", "week-8.txt"),
      "utf8",
    )
    .trim();
  await load(example);
  mode(1);
  eq(v.paused, 1);
  eq(v.view, 1);
  eq(v.ports, 16);
  eq(network(), 19);
  eq(v.score, 4006);
  eq(v.week, 8);
  eq(v.day, 7);
  eq(v.Seats[0], 48);
  eq(v.Seats[v.Partner[0] - 1], 24);
  assert.equal(await snapshot(), example);
  click(108, 160);
  until(() => v.mode == 4);
  eq(v.week, 9);
  eq(v.day, 1);
  click(-89, -64);
  mode(1);
  eq(v.halls, 1);
  until(() => v.score > 4006);
  eq(v.generated, sum(v.Waiting) + sum(v.Load) + Number(v.score));
  console.log("OK example export, restored network and week nine");
  vm.greenFlag();
  step(12);
  eq(rt.targets.length, 19);
  mode(10);
  console.log("OK green-flag cleanup");
  vm.stopAll();
  const archive = await vm.saveProjectSb3();
  const restored = new VM();
  restored.attachStorage(new (require("scratch-storage").ScratchStorage)());
  await restored.loadProject(
    archive.arrayBuffer ? await archive.arrayBuffer() : archive,
  );
  assert.equal(restored.runtime.targets.length, 3);
  console.log("OK VM save and reload");
}
run()
  .then(() => process.exit(0))
  .catch((e) => {
    console.error(e);
    process.exit(1);
  });
