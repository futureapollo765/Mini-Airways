const assert = require("node:assert/strict");

module.exports = async ({
  vm,
  v,
  reset,
  link,
  network,
  click,
  mouse,
  pos,
  step,
  tick,
  settle,
  until,
  hasArt,
  frameArt,
  eq,
  mode,
  sum,
  load,
  snapshot,
  example,
}) => {
  const sectors = () => {
    click(157, -159);
    mode(20);
  };
  const play = () => click(108, 160);
  const fit = () => {
    click(56, 160);
    settle();
  };
  const choose = (n) =>
    click((((n - 1) % 3) - 1) * 118, 42 - Math.floor((n - 1) / 3) * 42);
  const open = () => click(120, -106);
  // The projection cache packs only the open islands. Check all of the
  // actual pen vertices, including a noncontiguous selection of sectors.
  const terrain = () => {
    const cosine = Math.cos((v.yaw * Math.PI) / 180);
    const sine = Math.sin((v.yaw * Math.PI) / 180);
    const slope = (v.elevation * Math.PI) / 180;
    let out = 0;
    eq(v.IslandStart.length, 14);
    v.IslandStart.forEach((start, shape) => {
      eq(v.MapStart[shape], out);
      if (shape >= 6 && !+v.Owned[shape - 6]) return;
      const end = v.IslandStart[shape + 1] ?? v.LandX.length;
      for (let p = +start; p < end; p++) {
        const x = +v.LandX[p],
          y = +v.LandY[p],
          z = +v.LandZ[p];
        const dx = (x * cosine - y * sine) * v.magnify;
        const dy =
          ((x * sine + y * cosine) * Math.sin(slope) + z * Math.cos(slope)) *
          v.magnify;
        assert(Math.abs(v.MapDX[out] - dx) < 1e-6);
        assert(Math.abs(v.MapDY[out] - dy) < 1e-6);
        out++;
      }
    });
    eq(v.MapDX.length, out);
    eq(v.MapDY.length, out);
  };
  const mapKey = () => {
    for (const isDown of [true, false]) {
      vm.postIOData("keyboard", { key: "m", isDown });
      tick();
    }
  };
  const claim = (cell) => {
    const count = +v.ports,
      start = +v.sectors;
    const old = [v.Site, v.WorldX, v.WorldY].map((a) => a.slice(0, count));
    const demand = [+v.score, +v.generated, +v.elapsed, +v.seed, +v.nextPort];
    const stock = [+v.fleet, +v.links, +v.total, +v.permits];
    const payload = [v.Cargo, v.Queue, v.From, v.To, v.Progress].map((x) =>
      x.slice(),
    );
    choose(cell);
    hasArt("openSector", "tile" + cell + "2", "sectorHint2");
    open();
    mode(1);
    eq(v.sectors, start + 1);
    eq(v.ports, count + 1);
    eq(v.paused, 1);
    eq(v.opening, v.ports);
    eq(v.Capacity[count], 90);
    const which = cell - (cell > 5);
    eq(v.Owned[which - 1], v.ports);
    eq(v.Site[count], 16 + which);
    assert.deepEqual(
      [v.Site, v.WorldX, v.WorldY].map((a) => a.slice(0, count)),
      old,
    );
    assert.deepEqual(
      [+v.score, +v.generated, +v.elapsed, +v.seed, +v.nextPort],
      demand,
    );
    assert.deepEqual(
      [+v.fleet, +v.links, +v.total, +v.permits],
      stock.map((x) => x + 1),
    );
    assert.deepEqual([v.Cargo, v.Queue, v.From, v.To, v.Progress], payload);
    settle();
    eq(v.OnMap[count], 1, "new sector visible");
    eq(v.OnMap[v.anchor - 1], 1, "available hub visible");
    terrain();
    network();
  };

  // Earn an expansion by actually delivering passengers early in week one.
  reset();
  v.seed = 314159;
  play();
  mapKey();
  mode(20);
  hasArt("sectors", "nextMilestone", "lockedSector", "tile21", "tile10");
  open();
  mode(20);
  eq(v.sectors, 0);
  choose(1);
  hasArt("sectorHint0");
  open();
  mode(20);
  mapKey();
  mode(1);
  link(1, 2);
  click(155, 160);
  play();
  until(() => +v.ports === 3);
  link(2, 3);
  until(() => v.score >= 50);
  step(5);
  hasArt("sectorsReady");
  sectors();
  const credited = +v.runPax;
  const oldPorts = +v.ports;
  const nextCore = +v.Site[oldPorts];
  const nextPosition = [v.WorldX[oldPorts], v.WorldY[oldPorts]];
  choose(1);
  open();
  mode(20);
  eq(v.sectors, 0);
  const time = +v.elapsed;
  step(10);
  eq(v.elapsed, time);
  claim(6);
  eq(v.runPax, credited);
  assert.match(v.AutoCodes[0], /^MA2-/);
  eq(v.expansion, 0);
  const local = +v.ports;
  const unconnected = v.AutoCodes.slice();
  link(v.anchor, local);
  eq(v.Gates[local - 1], 1);
  assert.notEqual(v.AutoCodes[0], unconnected[0]);
  assert.deepEqual(v.AutoCodes.slice(1), unconnected.slice(1));
  hasArt(+v.compact ? "tag21" : "code21");
  sectors();
  choose(3);
  hasArt("sectorHint1", "lockedSector");
  open();
  mode(20);
  choose(6);
  hasArt("focusSector");
  open();
  settle();
  eq(v.X[local - 1], 0);
  eq(v.Y[local - 1], 0);
  assert(v.camX > 370);
  fit();
  const expanded = await snapshot();
  assert(expanded.startsWith("MA2-"));
  eq(v.Gates[local - 1], 1);
  play();
  until(() => v.ports > local || +v.mode === 4);
  if (+v.mode === 4) click(-89, -64);
  mode(1);
  play();
  eq(v.paused, 1);
  eq(v.ports, local + 1);
  eq(v.Site[local], nextCore);
  assert.deepEqual([v.WorldX[local], v.WorldY[local]], nextPosition);
  eq(v.Site[local - 1], 21);
  network();
  // A code with a removed/incorrect version must not replace the map.
  await load(expanded.replace("MA2-", "MA1-"));
  mode(16);
  await load(expanded);
  mode(1);
  eq(v.sectors, 1);
  eq(v.Site[local - 1], 21);
  const active = network();
  fit();
  sectors();
  choose(5);
  open();
  settle();
  assert(Math.abs(v.camX) < 1);
  assert(+v.OnMap[local - 1] === 0);
  // Connect directly to an off-screen dot. Pick another free hub.
  let source = 1;
  const partner = v.From[active - 1];
  while (+partner === source || +v.Gates[source - 1] >= +v.Limit[source - 1])
    source++;
  const [x, y] = pos(local),
    scale = Math.max(Math.abs(x) / 227, Math.abs(y) / 126);
  assert(v.links > 0);
  click(...pos(source));
  mode(2);
  click(-120, -62);
  mode(1);
  click(x / scale, y / scale);
  settle();
  eq(network(), active + 1);
  eq(v.Gates[local - 1], 2);
  console.log(
    "OK earned expansion, adjacent tiles, paused claim, later core openings and MA2",
  );
  // Re-use a real old network, then open all eight sectors in a player-
  // selected order. Every new link is built by dragging on the chart.
  const order = [4, 7, 8, 9, 6, 3, 2, 1];
  await load(example);
  mode(1);
  eq(v.expansion, 1);
  const old = Array.from(v.Duration.slice(0, v.active));
  for (const cell of order) {
    sectors();
    claim(cell);
    link(v.anchor, v.ports);
    eq(v.Gates[v.ports - 1], 1);
    eq(v.links, 0);
    eq(v.fleet, 0);
  }
  assert.deepEqual(v.Duration.slice(0, old.length), old);
  eq(v.expansion, 0);
  eq(v.ports, 24);
  eq(v.sectors, 8);
  eq(v.permits, 8);
  assert.deepEqual(v.Owned.map(Number), [24, 23, 22, 17, 21, 18, 19, 20]);
  assert.equal(new Set(v.Site).size, 24);
  eq(network(), 27);
  sectors();
  hasArt("complete", "tile13", "tile93", "focusSector");
  choose(2);
  open();
  settle();
  eq(v.ports, 24);
  eq(v.X[22], 0);
  eq(v.Y[22], 0);
  sectors();
  click(0, -106);
  settle();
  step(5);
  const coords = [v.WorldX.slice(), v.WorldY.slice(), v.Duration.slice()];
  for (const view of [1, 0]) {
    terrain();
    eq(v.view, view);
    eq(v.overview, 1);
    assert(v.OnMap.every((x) => +x === 1));
    assert(v.X.every((x) => Math.abs(x) < 210));
    assert(v.Y.every((y) => y < 121 && y > -104));
    eq(frameArt().filter(([k]) => /^pin[012]$/.test(k)).length, 24);
    mouse(...pos(24), false);
    step(6);
    hasArt("code17");
    click(...pos(24));
    mode(2);
    eq(v.terminal, 24);
    for (let i = 1; i <= 24; i++) hasArt("code" + i);
    click(0, -104);
    mode(1);
    assert.deepEqual([v.WorldX, v.WorldY, v.Duration], coords);
    if (view === 1) {
      click(-91, 160);
      assert(v.tilt > 0 && v.tilt < 1);
      settle();
      step(3);
    }
  }
  const full = await snapshot();
  assert.match(full, /^MA2-/);
  eq(v.ports, 24);
  // At the edge of a full network most airports project in nearly the
  // same direction. Every dot must have an independent hover and tap.
  v.reduced = 1;
  const northwest = () => {
    sectors();
    choose(1);
    open();
    settle();
    step(1);
  };
  northwest();
  const dots = v.Offscreen.map(Number);
  assert(dots.length >= 18);
  for (const airport of dots) {
    const x = +v.EdgePosX[airport - 1],
      y = +v.EdgePosY[airport - 1];
    for (const other of dots) {
      if (airport === other) continue;
      assert(
        Math.hypot(x - v.EdgePosX[other - 1], y - v.EdgePosY[other - 1]) > 12,
      );
    }
    mouse(x, y, false);
    hasArt("code" + v.Site[airport - 1]);
    click(x, y);
    eq(
      v.mode,
      1,
      "dot " +
        airport +
        " at " +
        [x, y] +
        " terminal " +
        v.terminal +
        " centered " +
        pos(v.terminal),
    );
    settle();
    eq(v.X[airport - 1], 0, "edge x " + airport);
    eq(v.Y[airport - 1], 0, "edge y " + airport);
    northwest();
  }
  v.reduced = 0;
  console.log(
    "OK",
    dots.length,
    "individually selectable edge dots from a corner",
  );
  // The checkpoint resumes with exactly the same site-to-ID mapping.
  const arrangement = v.Site.slice();
  click(204, 160);
  click(-143, 102);
  mode(21);
  click(60, -104);
  mode(1);
  eq(v.paused, 1);
  eq(network(), 27);
  assert.deepEqual(v.Site, arrangement);
  assert.deepEqual([v.WorldX, v.WorldY, v.Duration], coords);
  eq(v.score, 4006);
  console.log(
    "OK 24 airports, map bounds in both views, panel, old network + 8 live links",
  );

  // This fixture was earned with the regular distribution of aircraft,
  // bonuses and permits. It uses a different interleaving of core sites.
  const sample = require("node:fs")
    .readFileSync(
      require("node:path").join(__dirname, "docs", "expanded.txt"),
      "utf8",
    )
    .trim();
  await load(sample);
  mode(1);
  eq(v.ports, 24);
  eq(v.score, 3606);
  eq(v.week, 8);
  eq(v.warning, 0);
  eq(v.sectors, 8);
  eq(network(), 27);
  assert(v.Gates.every((x) => +x > 0));
  assert.equal(await snapshot(), sample);
  const savedMap = v.Site.slice();
  const savedTime = +v.elapsed;
  const savedQueues = v.Queue.slice();
  const savedCargo = v.Cargo.slice();
  const savedProgress = v.Progress.slice();
  // Force a queue surge. Cross the weekly supply and an attempted autosave
  // before the loss, then use the actual one-click recovery action.
  const due = +v.nextAuto;
  play();
  until(() => v.elapsed > savedTime + 10);
  v.Waiting[23] = +v.Waiting[23] + 500;
  v.Queue[23 * 24] = +v.Queue[23 * 24] + 500;
  v.generated = +v.generated + 500;
  until(() => +v.mode === 4);
  click(-89, -64);
  until(() => +v.mode === 7);
  eq(v.danger, 24);
  assert(v.elapsed > due && v.nextAuto > v.elapsed);
  assert.equal(v.AutoCodes[0], sample);
  click(-61, -48);
  mode(1);
  eq(v.paused, 1);
  eq(v.elapsed, savedTime);
  eq(v.score, 3606);
  eq(v.runPax, 0);
  eq(v.warning, 0);
  eq(network(), 27);
  assert.deepEqual(v.Site, savedMap);
  assert.deepEqual(v.Queue, savedQueues);
  assert.deepEqual(v.Cargo, savedCargo);
  assert.deepEqual(v.Progress, savedProgress);
  // Generate a valid checksum around an impossible duplicate airport.
  // Rejection must happen before modifying any part of the live map.
  const assigned = v.Owned.slice();
  v.Owned[0] = v.Owned[1];
  click(204, 160);
  click(-107, 4);
  const broken = v.SaveCode[0];
  v.Owned[0] = assigned[0];
  await load(broken);
  mode(16);
  assert.deepEqual(v.Owned, assigned);
  assert.deepEqual(v.Site, savedMap);
  assert.equal(v.AutoCodes[0], sample);
  console.log(
    "OK earned MA2 example, 24-airport overflow, one-click recovery and duplicate rejection",
  );

  // Capacity test. Start with a synthetic supply of planes and upgrades
  // but actually open all sectors, draw every route and add each partner.
  reset();
  play();
  v.score = 3600;
  v.generated = +v.generated + 3600;
  v.ports = 16;
  v.total = v.links = 52;
  v.fleet = 112;
  v.Limit.fill(5);
  v.reduced = 1;
  const previousSlots = v.AutoCodes.slice(0, 2);
  for (const cell of order) {
    sectors();
    claim(cell);
  }
  eq(v.AutoPorts[0], 24);
  assert.deepEqual(v.AutoCodes.slice(1), previousSlots);
  fit();
  for (let a = 1; a <= 24; a++) {
    for (const gap of a <= 12 ? [1, 2, 12] : [1, 2]) {
      const b = ((a + gap - 1) % 24) + 1;
      link(a, b);
      mode(1);
      eq(v.message, 11, "link " + a + "-" + b);
      v.service = v.active;
      v.mode = 3;
      click(-120, -104);
      mode(1);
    }
  }
  eq(network(), 120);
  eq(v.links, 0);
  eq(v.fleet, 0);
  click(204, 160);
  click(120, -39);
  mode(9);
  hasArt("directoryLarge0");
  click(120, -104);
  hasArt("directoryLarge1");
  click(120, -104);
  hasArt("directoryLarge2");
  click(120, -104);
  eq(v.directoryPage, 2);
  click(-120, -104);
  eq(v.directoryPage, 1);
  click(120, -104);
  click(138, -64);
  mode(3);
  eq(v.service, 119);
  click(0, -104);
  mode(1);
  click(155, 160);
  play();
  until(() => v.elapsed > 29);
  assert(v.score > 3600);
  assert(v.Next.every((x, j) => j % 25 === 0 || x > 0));
  eq(v.generated, sum(v.Waiting) + sum(v.Load) + Number(v.score));
  assert.match(v.AutoCodes[0], /^MA2-/);
  play();
  click(-91, 160);
  settle();
  eq(v.view, 1);
  const max = await snapshot();
  assert.match(max, /^MA2-/);
  eq(network(), 120);
  eq(v.ports, 24);
  play();
  step(5);
  mode(1);
  eq(v.generated, sum(v.Waiting) + sum(v.Load) + Number(v.score));
  console.log(
    "OK 60 links, route page three, 120 planes, full manifests, resume and conservation",
  );
};
