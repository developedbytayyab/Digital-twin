/*
 * Streamlit CCv2 inline JavaScript module string for a conveyor digital twin.
 *
 * CDN caveat: Three.js and OrbitControls are loaded as pinned native ESM
 * modules from jsDelivr at runtime. The browser therefore needs network access
 * to cdn.jsdelivr.net and a host CSP that permits those module requests. Offline
 * use, blocked CDN requests, or restrictive CSP will show an accessible error;
 * vendor/bundle both matching Three.js modules for deployments that cannot use
 * the CDN. Both URLs use the same pinned Three.js version.
 *
 * Lifecycle: CCv2 invokes this default export again as component data changes.
 * The WeakMap keeps one renderer/scene per parentElement; update() changes only
 * scene state and never rebuilds the renderer. Return the cleanup callback so
 * CCv2 can stop animation and release GPU/observer/control resources on unmount.
 */
const THREE_MODULE_URL = "https://cdn.jsdelivr.net/npm/three@0.187.0/+esm";
const ORBIT_CONTROLS_URL =
  "https://cdn.jsdelivr.net/npm/three@0.187.0/examples/jsm/controls/OrbitControls.js/+esm";

const instances = new WeakMap();
const PALETTE = {
  cyan: 0x20d9f2,
  blue: 0x137ba2,
  steel: 0x506273,
  darkSteel: 0x202c38,
  belt: 0x18232d,
  amber: 0xffb547,
  red: 0xff4c5b,
  green: 0x55df9a,
};

function makeElement(tag, className, text) {
  const element = document.createElement(tag);
  if (className) element.className = className;
  if (text !== undefined) element.textContent = text;
  return element;
}

function installStyles(root) {
  const style = makeElement("style");
  style.textContent = `
    .dt-shell{position:relative;width:100%;height:min(68vh,560px);min-height:360px;
      overflow:hidden;border:1px solid var(--dt-border);border-radius:14px;
      background:var(--dt-bg);color:var(--dt-text);font:500 13px/1.35 system-ui,-apple-system,
      BlinkMacSystemFont,"Segoe UI",sans-serif;isolation:isolate}
    .dt-canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
    .dt-top{position:absolute;z-index:2;inset:12px 14px auto;display:flex;
      align-items:flex-start;justify-content:space-between;gap:12px;pointer-events:none}
    .dt-title{font-size:12px;letter-spacing:.13em;text-transform:uppercase;
      color:var(--dt-muted);font-weight:700}
    .dt-sides{display:flex;gap:8px;flex-wrap:wrap;justify-content:flex-end}
    .dt-chip{padding:5px 9px;border:1px solid rgba(99,180,205,.34);border-radius:999px;
      background:var(--dt-chip-bg);color:var(--dt-accent);font-size:10px;letter-spacing:.08em}
    .dt-metrics{position:absolute;z-index:2;left:14px;right:14px;bottom:12px;
      display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:7px;
      pointer-events:none}
    .dt-metric{min-width:0;padding:7px 9px;border:1px solid rgba(112,151,170,.25);
      border-radius:8px;background:var(--dt-metric-bg)}
    .dt-label{display:block;color:var(--dt-muted);font-size:9px;letter-spacing:.1em;
      text-transform:uppercase;white-space:nowrap}
    .dt-value{display:block;margin-top:3px;color:var(--dt-text);font-size:14px;
      font-weight:700;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
    .dt-value[data-tone="warning"]{color:#b76800}
    .dt-value[data-tone="fault"]{color:#c12634}
    .dt-shell[data-theme="dark"] .dt-value[data-tone="warning"]{color:#ffd184}
    .dt-shell[data-theme="dark"] .dt-value[data-tone="fault"]{color:#ff8790}
    .dt-live{position:absolute;z-index:3;top:48px;left:14px;max-width:70%;
      padding:5px 8px;border-radius:6px;background:var(--dt-chip-bg);
      color:var(--dt-accent);font-size:11px}
    .dt-live[data-state="error"]{color:#c12634}
    .dt-live[data-state="fault"]{color:#c12634}
    .dt-shell[data-theme="dark"] .dt-live[data-state="error"],
    .dt-shell[data-theme="dark"] .dt-live[data-state="fault"]{color:#ff9aa1}
    .dt-shell[data-theme="light"]{--dt-bg:#e9eff5;--dt-border:rgba(31,62,86,.32);
      --dt-text:#142b43;--dt-muted:#415a72;--dt-accent:#075e80;
      --dt-chip-bg:rgba(247,250,253,.94);--dt-metric-bg:rgba(247,250,253,.96)}
    .dt-shell[data-theme="dark"]{--dt-bg:#08131c;--dt-border:rgba(98,132,153,.35);
      --dt-text:#e8f4fa;--dt-muted:#b9d1dd;--dt-accent:#9fefff;
      --dt-chip-bg:rgba(5,20,29,.88);--dt-metric-bg:rgba(5,17,25,.9)}
    .dt-shell canvas:focus-visible{outline:2px solid #20d9f2;outline-offset:-3px}
    @media(max-width:640px){
      .dt-shell{height:460px;min-height:420px}
      .dt-top{inset:10px 10px auto}
      .dt-metrics{left:10px;right:10px;bottom:10px;grid-template-columns:repeat(4,minmax(0,1fr))}
      .dt-live{top:68px;left:10px;max-width:84%}
      .dt-value{font-size:12px}
    }
    @media(prefers-reduced-motion:reduce){.dt-shell{scroll-behavior:auto}}
  `;
  root.appendChild(style);
}

function buildShell(parentElement) {
  const root = makeElement("section", "dt-shell");
  root.setAttribute("role", "region");
  root.setAttribute("aria-label", "Interactive 3D conveyor and digital twin");
  installStyles(root);

  const canvas = makeElement("canvas", "dt-canvas");
  canvas.tabIndex = 0;
  canvas.setAttribute(
    "aria-label",
    "Rotatable 3D conveyor visualization. Use pointer drag to orbit and the mouse wheel to zoom.",
  );
  root.appendChild(canvas);

  const top = makeElement("div", "dt-top");
  top.appendChild(makeElement("div", "dt-title", "Conveyor system · live model"));
  const sides = makeElement("div", "dt-sides");
  sides.appendChild(makeElement("span", "dt-chip", "PHYSICAL SIDE"));
  sides.appendChild(makeElement("span", "dt-chip", "CYAN DIGITAL TWIN"));
  top.appendChild(sides);
  root.appendChild(top);

  const live = makeElement("div", "dt-live", "Loading 3D conveyor…");
  live.setAttribute("role", "status");
  live.setAttribute("aria-live", "polite");
  live.dataset.state = "loading";
  root.appendChild(live);

  const metrics = makeElement("div", "dt-metrics");
  const fields = [
    ["temperature_c", "Temperature", "— °C"],
    ["current_a", "Current", "— A"],
    ["load_pct", "Load", "— %"],
    ["rpm", "Motor", "— RPM"],
    ["actual_speed_pct", "Belt speed", "— %"],
    ["object_count", "Products", "—"],
    ["fault_status", "Status", "Waiting"],
  ];
  const valueElements = {};
  const labelElements = {};
  for (const [key, label, initial] of fields) {
    const metric = makeElement("div", "dt-metric");
    const labelElement = makeElement("span", "dt-label", label);
    labelElements[key] = labelElement;
    metric.appendChild(labelElement);
    const value = makeElement("span", "dt-value", initial);
    valueElements[key] = value;
    metric.appendChild(value);
    metrics.appendChild(metric);
  }
  root.appendChild(metrics);
  parentElement.appendChild(root);
  return { root, canvas, live, valueElements, labelElements };
}

function valueOr(telemetry, key, fallback) {
  const value = telemetry && telemetry[key];
  return value === null || value === undefined || value === "" ? fallback : value;
}

function formatNumber(value, places = 1) {
  const number = Number(value);
  return Number.isFinite(number) ? number.toFixed(places) : "—";
}

function setStatus(instance, message, state) {
  instance.ui.live.textContent = message;
  instance.ui.live.dataset.state = state;
}

function createBeltTexture(THREE) {
  const canvas = document.createElement("canvas");
  canvas.width = 256;
  canvas.height = 128;
  const context = canvas.getContext("2d");
  if (!context) return null;

  context.fillStyle = "#18232d";
  context.fillRect(0, 0, canvas.width, canvas.height);
  context.strokeStyle = "#354855";
  context.lineWidth = 7;
  for (let x = -128; x < 384; x += 48) {
    context.beginPath();
    context.moveTo(x, 0);
    context.lineTo(x + 64, 64);
    context.lineTo(x, 128);
    context.stroke();
  }
  const texture = new THREE.CanvasTexture(canvas);
  texture.wrapS = THREE.RepeatWrapping;
  texture.wrapT = THREE.RepeatWrapping;
  texture.repeat.set(3.2, 1);
  texture.colorSpace = THREE.SRGBColorSpace;
  return texture;
}

function createConveyor(THREE, scene, side, isTwin, beltTexture) {
  const group = new THREE.Group();
  group.position.z = side;
  scene.add(group);

  const materials = {
    frame: new THREE.MeshStandardMaterial({
      color: isTwin ? PALETTE.cyan : PALETTE.steel,
      emissive: isTwin ? PALETTE.cyan : 0x101820,
      emissiveIntensity: isTwin ? 0.42 : 0.08,
      metalness: 0.62,
      roughness: 0.36,
      wireframe: isTwin,
    }),
    belt: new THREE.MeshStandardMaterial({
      color: isTwin ? PALETTE.cyan : 0xffffff,
      map: isTwin ? null : beltTexture,
      emissive: isTwin ? PALETTE.cyan : 0x05090c,
      emissiveIntensity: isTwin ? 0.24 : 0.02,
      metalness: 0.18,
      roughness: 0.9,
      wireframe: isTwin,
    }),
    roller: new THREE.MeshStandardMaterial({
      color: isTwin ? PALETTE.cyan : 0x738797,
      emissive: isTwin ? PALETTE.cyan : 0x101820,
      emissiveIntensity: isTwin ? 0.38 : 0.04,
      metalness: 0.76,
      roughness: 0.29,
      wireframe: isTwin,
    }),
    package: new THREE.MeshStandardMaterial({
      color: isTwin ? PALETTE.cyan : 0xd8904c,
      emissive: isTwin ? PALETTE.cyan : 0x251408,
      emissiveIntensity: isTwin ? 0.34 : 0.03,
      roughness: 0.58,
      wireframe: isTwin,
    }),
  };
  const dimensions = { length: 6.4, width: 1.5, beltY: 1.12 };
  const box = (w, h, d, material, x, y, z, parent = group) => {
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), material);
    mesh.position.set(x, y, z);
    parent.add(mesh);
    return mesh;
  };
  const cylinder = (radiusTop, radiusBottom, height, material, x, y, z, parent = group) => {
    const mesh = new THREE.Mesh(
      new THREE.CylinderGeometry(radiusTop, radiusBottom, height, 20, 1),
      material,
    );
    mesh.position.set(x, y, z);
    parent.add(mesh);
    return mesh;
  };

  const groundMaterial = new THREE.MeshStandardMaterial({
    color: isTwin ? 0x092331 : 0x101b23,
    roughness: 0.92,
    metalness: 0.05,
    wireframe: isTwin,
    transparent: isTwin,
    opacity: isTwin ? 0.36 : 1,
  });
  box(7.7, 0.035, 2.35, groundMaterial, 0, 0.025, 0);

  const legX = [-2.65, -0.9, 0.9, 2.65];
  for (const x of legX) {
    for (const z of [-0.73, 0.73]) {
      box(0.13, 0.94, 0.13, materials.frame, x, 0.49, z);
      box(0.33, 0.055, 0.27, materials.frame, x, 0.055, z);
    }
  }

  box(dimensions.length + 0.3, 0.2, 1.82, materials.frame, 0, 0.99, 0);
  for (const z of [-0.83, 0.83]) {
    box(dimensions.length, 0.26, 0.12, materials.frame, 0, 1.23, z);
  }
  box(dimensions.length, 0.1, dimensions.width, materials.belt, 0, dimensions.beltY, 0);

  const rollers = [];
  for (let x = -2.85; x <= 2.86; x += 0.52) {
    const roller = cylinder(0.12, 0.12, 1.63, materials.roller, x, 0.88, 0);
    roller.rotation.x = Math.PI / 2;
    rollers.push(roller);
  }

  const motor = new THREE.Group();
  motor.position.set(3.58, 0.88, 0);
  group.add(motor);
  const motorBody = cylinder(0.3, 0.3, 0.82, materials.frame, 0, 0, 0, motor);
  motorBody.rotation.z = Math.PI / 2;
  const motorCap = cylinder(0.21, 0.21, 0.16, materials.roller, 0.48, 0, 0, motor);
  motorCap.rotation.z = Math.PI / 2;
  const shaft = cylinder(0.075, 0.075, 0.52, materials.roller, -0.58, 0, 0, motor);
  shaft.rotation.z = Math.PI / 2;
  cylinder(0.13, 0.13, 0.09, materials.frame, -0.82, 0, 0, motor).rotation.z =
    Math.PI / 2;

  const packages = [];
  const packageX = [-2.2, -0.15, 1.9];
  for (let i = 0; i < packageX.length; i += 1) {
    const packageGroup = new THREE.Group();
    packageGroup.position.set(packageX[i], dimensions.beltY + 0.29, 0);
    group.add(packageGroup);
    box(0.6, 0.5, 0.68, materials.package, 0, 0, 0, packageGroup);
    if (!isTwin) {
      const seamMaterial = new THREE.MeshStandardMaterial({
        color: 0xf2bd7a,
        roughness: 0.72,
      });
      box(0.04, 0.51, 0.69, seamMaterial, 0, 0, 0, packageGroup);
    }
    packages.push({ group: packageGroup, offset: i / packageX.length });
  }

  const sensorLampMaterial = new THREE.MeshStandardMaterial({
    color: isTwin ? PALETTE.cyan : PALETTE.green,
    emissive: isTwin ? PALETTE.cyan : PALETTE.green,
    emissiveIntensity: 1.3,
    roughness: 0.25,
    wireframe: isTwin,
  });
  const sensorLamps = [];
  const sensorBeams = [];
  for (const x of [-1.6, 1.65]) {
    for (const z of [-0.67, 0.67]) {
      box(0.09, 0.56, 0.09, materials.frame, x, 1.55, z);
      const lamp = new THREE.Mesh(
        new THREE.SphereGeometry(0.105, 12, 8),
        sensorLampMaterial.clone(),
      );
      lamp.position.set(x, 1.88, z);
      group.add(lamp);
      sensorLamps.push(lamp);
    }
    const beam = new THREE.Line(
      new THREE.BufferGeometry().setFromPoints([
        new THREE.Vector3(x, 1.65, -0.65),
        new THREE.Vector3(x, 1.65, 0.65),
      ]),
      new THREE.LineBasicMaterial({
        color: isTwin ? PALETTE.cyan : PALETTE.green,
        transparent: true,
        opacity: isTwin ? 0.72 : 0.42,
      }),
    );
    group.add(beam);
    sensorBeams.push(beam);
  }

  const scanMaterial = new THREE.MeshBasicMaterial({
    color: isTwin ? PALETTE.cyan : 0x39b6d2,
    transparent: true,
    opacity: isTwin ? 0.23 : 0.1,
    side: THREE.DoubleSide,
    depthWrite: false,
    wireframe: isTwin,
  });
  const scanner = new THREE.Mesh(new THREE.PlaneGeometry(1.48, 1.85), scanMaterial);
  scanner.rotation.y = Math.PI / 2;
  scanner.position.set(-3.05, 1.1, 0);
  group.add(scanner);

  const faultLamp = new THREE.Mesh(
    new THREE.SphereGeometry(0.13, 14, 10),
    new THREE.MeshStandardMaterial({
      color: PALETTE.green,
      emissive: PALETTE.green,
      emissiveIntensity: 1.7,
      wireframe: isTwin,
    }),
  );
  faultLamp.position.set(3.32, 1.68, 0.73);
  group.add(faultLamp);

  return {
    group,
    materials,
    dimensions,
    rollers,
    shaft,
    packages,
    sensorLamps,
    sensorBeams,
    scanner,
    faultLamp,
    beltTexture: isTwin ? null : beltTexture,
    isTwin,
  };
}

function createScene(THREE, OrbitControls, instance) {
  const { canvas, root } = instance.ui;
  if (!window.WebGLRenderingContext && !window.WebGL2RenderingContext) {
    throw new Error("WebGL is not available in this browser.");
  }

  const renderer = new THREE.WebGLRenderer({
    canvas,
    antialias: true,
    alpha: false,
    powerPreference: "high-performance",
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.setClearColor(0x08131c, 1);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(instance.theme === "dark" ? 0x08131c : 0xe9eff5);
  scene.fog = new THREE.Fog(instance.theme === "dark" ? 0x08131c : 0xe9eff5, 13, 27);
  const camera = new THREE.PerspectiveCamera(42, 1, 0.1, 100);
  camera.position.set(8.7, 7.1, 10.4);
  camera.lookAt(0, 0.8, 0);

  scene.add(new THREE.HemisphereLight(0xbdeeff, 0x16212a, 2.05));
  const keyLight = new THREE.DirectionalLight(0xffffff, 3.2);
  keyLight.position.set(-3, 8, 5);
  scene.add(keyLight);
  const rimLight = new THREE.PointLight(PALETTE.cyan, 34, 15, 2);
  rimLight.position.set(0, 4.5, 3);
  scene.add(rimLight);

  const beltTexture = createBeltTexture(THREE);
  const physical = createConveyor(THREE, scene, -1.65, false, beltTexture);
  const twin = createConveyor(THREE, scene, 1.65, true, null);
  const connectionMaterial = new THREE.LineBasicMaterial({
    color: PALETTE.cyan,
    transparent: true,
    opacity: 0.76,
  });
  const dataConnections = [];
  for (const x of [-1.6, 1.65]) {
    const connection = new THREE.Line(
      new THREE.BufferGeometry().setFromPoints([
        new THREE.Vector3(x, 1.7, -0.98),
        new THREE.Vector3(x, 1.7, 0.98),
      ]),
      connectionMaterial.clone(),
    );
    scene.add(connection);
    dataConnections.push(connection);
  }
  const dataSpine = new THREE.Line(
    new THREE.BufferGeometry().setFromPoints([
      new THREE.Vector3(-1.6, 2.45, -0.98),
      new THREE.Vector3(1.65, 2.45, -0.98),
      new THREE.Vector3(1.65, 2.45, 0.98),
      new THREE.Vector3(-1.6, 2.45, 0.98),
    ]),
    connectionMaterial.clone(),
  );
  scene.add(dataSpine);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0, 1.0, 0);
  controls.enableDamping = true;
  controls.dampingFactor = 0.065;
  controls.minDistance = 6;
  controls.maxDistance = 20;
  controls.maxPolarAngle = Math.PI * 0.49;
  controls.update();

  const resize = () => {
    if (instance.disposed) return;
    const bounds = root.getBoundingClientRect();
    const width = Math.max(1, Math.floor(bounds.width));
    const height = Math.max(1, Math.floor(bounds.height));
    camera.aspect = width / height;
    camera.updateProjectionMatrix();
    renderer.setSize(width, height, false);
  };
  const observer =
    typeof ResizeObserver === "function" ? new ResizeObserver(resize) : null;
  if (observer) observer.observe(root);
  else window.addEventListener("resize", resize);
  resize();

  instance.sceneState = {
    THREE,
    scene,
    camera,
    renderer,
    controls,
    observer,
    resize,
    physical,
    twin,
    dataConnections,
    dataSpine,
    beltTexture,
    lastFrameTime: performance.now(),
    elapsed: 0,
    raf: 0,
  };
  instance.update(instance.telemetry);
  setStatus(instance, "3D scene ready · drag to orbit, scroll to zoom", "ready");

  const renderFrame = () => {
    if (instance.disposed) return;
    const state = instance.sceneState;
    const now = performance.now();
    const delta = Math.min((now - state.lastFrameTime) / 1000, 0.05);
    state.lastFrameTime = now;
    state.elapsed += delta;
    const telemetry = instance.telemetry || {};
    const beltSpeedPct = Math.max(
      0,
      Math.min(100, Number(valueOr(telemetry, "actual_speed_pct", valueOr(telemetry, "speed_pct", 0))) || 0),
    );
    const speedPct = Math.max(0, Math.min(100, Number(valueOr(telemetry, "speed_pct", 0)) || 0));
    const rpm = Math.max(0, Number(valueOr(telemetry, "rpm", 0)) || 0);
    const fault = String(valueOr(telemetry, "fault_injection", "None"));
    const motionEnabled = Boolean(telemetry.motion_enabled) && fault !== "Motor stall";
    const beltDrive = motionEnabled ? beltSpeedPct / 100 : 0;
    const motorDrive = motionEnabled ? Math.min(1, rpm / 180) : 0;
    for (const conveyor of [state.physical, state.twin]) {
      if (conveyor.beltTexture) {
        conveyor.beltTexture.offset.x = (conveyor.beltTexture.offset.x + delta * beltDrive * 0.28) % 1;
      }
      for (let i = 0; i < conveyor.rollers.length; i += 1) {
        const slipping =
          fault === "Belt slip" || Number(valueOr(telemetry, "belt_slip_pct", 0)) > 8;
        const rollerDrive = motionEnabled && slipping && !conveyor.isTwin
          ? speedPct / 100
          : beltDrive;
        conveyor.rollers[i].rotation.z += delta * rollerDrive * 2.7;
      }
      conveyor.shaft.rotation.x += delta * motorDrive * 5.2;
      for (const item of conveyor.packages) {
        const progress = (item.offset + state.elapsed * beltDrive * 0.075) % 1;
        item.group.position.x = -2.75 + progress * 5.5;
        if (fault === "Belt slip" && !conveyor.isTwin) {
          item.group.position.y =
            conveyor.dimensions.beltY + 0.29 + Math.sin(state.elapsed * 16 + item.offset * 8) * 0.045;
        } else {
          item.group.position.y = conveyor.dimensions.beltY + 0.29;
        }
      }
      const pulse = motionEnabled ? 0.52 + Math.sin(state.elapsed * 3.8) * 0.22 : 0.3;
      for (const connection of state.dataConnections) {
        connection.material.opacity = pulse;
      }
      state.dataSpine.material.opacity = pulse * 0.72;
      if (motionEnabled) {
        conveyor.scanner.position.x = -3.05 + ((state.elapsed * 0.68) % 6.1);
      }
    }
    const sceneColor = instance.theme === "dark" ? 0x08131c : 0xe9eff5;
    scene.background.setHex(sceneColor);
    scene.fog.color.setHex(sceneColor);
    state.controls.update();
    state.renderer.render(state.scene, state.camera);
    state.raf = window.requestAnimationFrame(renderFrame);
  };
  instance.sceneState.raf = window.requestAnimationFrame(renderFrame);
}

function applyTelemetry(instance, telemetry) {
  instance.telemetry =
    telemetry && typeof telemetry === "object" ? telemetry : {};
  const data = instance.telemetry;
  instance.theme = data.theme === "dark" ? "dark" : "light";
  instance.ui.root.dataset.theme = instance.theme;
  const ui = instance.ui.valueElements;
  const labels = instance.ui.labelElements;
  const hardwareSource = data.source === "hardware";
  ui.temperature_c.textContent = `${formatNumber(valueOr(data, "temperature_c", NaN))} °C`;
  ui.current_a.textContent = `${formatNumber(valueOr(data, "current_a", NaN), 2)} A`;
  ui.load_pct.textContent = `${formatNumber(valueOr(data, "load_pct", NaN))} %`;
  ui.rpm.textContent = `${formatNumber(valueOr(data, "rpm", NaN))} RPM`;
  labels.actual_speed_pct.textContent = hardwareSource ? "PWM command" : "Belt speed";
  ui.actual_speed_pct.textContent = `${formatNumber(
    hardwareSource
      ? valueOr(data, "speed_pct", NaN)
      : valueOr(data, "actual_speed_pct", valueOr(data, "speed_pct", NaN)),
  )} %`;
  labels.object_count.textContent = hardwareSource ? "Products out" : "Products";
  ui.object_count.textContent = `${formatNumber(
    valueOr(data, hardwareSource ? "exit_count" : "object_count", NaN),
    0,
  )}`;
  const fault = hardwareSource ? "None" : String(valueOr(data, "fault_injection", "None"));
  const currentHigh = !hardwareSource && (
    Boolean(valueOr(data, "overload", false)) || Number(valueOr(data, "current_a", 0)) >= 2
  );
  const thermalHigh = !hardwareSource && (
    fault === "Overheating" || Number(valueOr(data, "temperature_c", 0)) >= 65
  );
  const beltSlip = !hardwareSource && (
    fault === "Belt slip" || Number(valueOr(data, "belt_slip_pct", 0)) > 8
  );
  const faultStatus = String(valueOr(data, "fault_status", "UNAVAILABLE")).toUpperCase();
  const faulted = !hardwareSource && (
    faultStatus !== "NORMAL" || fault !== "None" || currentHigh || thermalHigh || beltSlip
  );
  const statusText = hardwareSource
    ? "NOT REPORTED"
    : faulted
    ? fault !== "None"
      ? fault
      : thermalHigh
        ? "OVERHEATING"
        : currentHigh
          ? "OVERLOAD"
          : beltSlip
            ? "BELT SLIP"
            : String(valueOr(data, "fault_status", "FAULT"))
    : String(valueOr(data, "fault_status", "NORMAL"));
  ui.fault_status.textContent = statusText;
  ui.fault_status.dataset.tone = faulted ? "fault" : hardwareSource ? "warning" : "normal";
  const temp = Number(valueOr(data, "temperature_c", 0));
  ui.temperature_c.dataset.tone = !hardwareSource && temp >= 65 ? "warning" : "normal";
  ui.current_a.dataset.tone = !hardwareSource && Boolean(valueOr(data, "overload", false))
    ? "fault"
    : "normal";

  const state = instance.sceneState;
  if (!state) return;
  const alarm = faulted ? PALETTE.red : PALETTE.blue;
  for (const conveyor of [state.physical, state.twin]) {
    const twinTint = conveyor.isTwin;
    const faultColor =
      thermalHigh
        ? PALETTE.amber
        : currentHigh
          ? PALETTE.red
          : faulted
            ? PALETTE.red
            : twinTint
              ? PALETTE.cyan
              : PALETTE.blue;
    conveyor.faultLamp.material.color.setHex(faultColor);
    conveyor.faultLamp.material.emissive.setHex(faultColor);
    conveyor.faultLamp.material.emissiveIntensity =
      faulted && Math.floor(performance.now() / 300) % 2 === 0 ? 2.5 : 1.25;
    const sensorColor = Boolean(valueOr(data, "object_detected", false))
      ? PALETTE.green
      : twinTint
        ? PALETTE.cyan
        : alarm;
    for (const lamp of conveyor.sensorLamps) {
      lamp.material.color.setHex(sensorColor);
      lamp.material.emissive.setHex(sensorColor);
    }
    for (const beam of conveyor.sensorBeams) {
      beam.material.color.setHex(sensorColor);
      beam.material.opacity = Boolean(valueOr(data, "object_detected", false)) ? 0.9 : 0.42;
    }
    const beltFault = beltSlip;
    conveyor.materials.belt.color.setHex(
      beltFault ? PALETTE.amber : twinTint ? PALETTE.cyan : 0xffffff,
    );
    const bearingFault = fault === "Bearing wear";
    conveyor.materials.roller.color.setHex(
      bearingFault ? PALETTE.red : twinTint ? PALETTE.cyan : 0x738797,
    );
    const currentFault = fault === "High current" || Boolean(valueOr(data, "overload", false));
    conveyor.materials.frame.emissive.setHex(
      thermalHigh ? PALETTE.amber : currentFault ? PALETTE.red : twinTint ? PALETTE.cyan : 0x101820,
    );
    conveyor.materials.frame.emissiveIntensity =
      fault === "None" ? (twinTint ? 0.42 : 0.08) : twinTint ? 0.75 : 0.36;
    conveyor.scanner.material.color.setHex(faulted ? PALETTE.amber : PALETTE.cyan);
  }
  if (faulted) setStatus(instance, `Simulated fault · ${statusText}`, "fault");
  else if (hardwareSource) {
    const mode = data.motion_enabled ? "RUNNING" : data.paused ? "PAUSED" : "STOPPED";
    setStatus(instance, `ESP32 telemetry · ${mode} · fault state not reported`, "ready");
  }
  else if (data.fault_status) {
    const mode = data.motion_enabled ? "RUNNING" : data.paused ? "PAUSED" : "STOPPED";
    setStatus(instance, `Simulation telemetry · ${mode} · no active fault`, "ready");
  }
  else setStatus(instance, "3D scene ready · awaiting simulator telemetry", "ready");
}

function disposeInstance(instance) {
  if (instance.disposed) return;
  instance.disposed = true;
  const state = instance.sceneState;
  if (state) {
    window.cancelAnimationFrame(state.raf);
    state.controls.dispose();
    if (state.observer) state.observer.disconnect();
    else window.removeEventListener("resize", state.resize);
    state.scene.traverse((object) => {
      if (object.geometry && typeof object.geometry.dispose === "function") {
        object.geometry.dispose();
      }
      if (object.material) {
        const materials = Array.isArray(object.material)
          ? object.material
          : [object.material];
        for (const material of materials) {
          for (const key of Object.keys(material)) {
            const value = material[key];
            if (value && value.isTexture && typeof value.dispose === "function") {
              value.dispose();
            }
          }
          material.dispose();
        }
      }
    });
    state.renderer.renderLists.dispose();
    state.renderer.dispose();
    if (typeof state.renderer.forceContextLoss === "function") {
      state.renderer.forceContextLoss();
    }
  }
  instance.ui.root.remove();
  if (instances.get(instance.parentElement) === instance) {
    instances.delete(instance.parentElement);
  }
}

export default function (component) {
  const { data, parentElement } = component;
  let instance = instances.get(parentElement);
  if (instance) {
    instance.update(data);
    return () => disposeInstance(instance);
  }

  const ui = buildShell(parentElement);
  instance = {
    parentElement,
    ui,
    telemetry: data && typeof data === "object" ? data : {},
    theme: data && data.theme === "dark" ? "dark" : "light",
    sceneState: null,
    disposed: false,
    update(telemetry) {
      this.telemetry = telemetry && typeof telemetry === "object" ? telemetry : {};
      applyTelemetry(this, this.telemetry);
    },
  };
  instances.set(parentElement, instance);

  instance.ready = Promise.all([
    import(THREE_MODULE_URL),
    import(ORBIT_CONTROLS_URL),
  ])
    .then(([THREE, controlsModule]) => {
      if (!instance.disposed) {
        createScene(THREE, controlsModule.OrbitControls, instance);
      }
    })
    .catch((error) => {
      if (!instance.disposed) {
        const reason =
          error && error.message ? error.message : "Could not initialize the 3D renderer.";
        setStatus(instance, `3D unavailable · ${reason}`, "error");
        instance.ui.canvas.setAttribute("aria-hidden", "true");
      }
    });

  return () => disposeInstance(instance);
}
