const rawText = document.getElementById("rawText");
const analyzeBtn = document.getElementById("analyzeBtn");
const sampleBtn = document.getElementById("sampleBtn");
const newNoteBtn = document.getElementById("newNoteBtn");
const skeletonState = document.getElementById("skeletonState");
const resultState = document.getElementById("resultState");
const historyList = document.getElementById("historyList");
const searchInput = document.getElementById("searchInput");
const modeIndicator = document.getElementById("modeIndicator");

let currentPriority = "Todas";
let useLocalFallback = false;

const SAMPLE_TEXT = `Hola equipo, les paso el resumen de la llamada con el cliente de hoy. Es urgente cerrar el diseño de la pantalla principal en Figma antes del viernes porque el lunes presentan el avance a inversores. También quedó pendiente revisar las consultas SQL del historial para que filtren rápido por prioridad y preparar una demo funcional en la nube para compartir el enlace.`;

function updateTaskCounter() {
  const all = document.querySelectorAll("#resTasks input[type='checkbox']").length;
  const checked = document.querySelectorAll("#resTasks input[type='checkbox']:checked").length;
  document.getElementById("taskCounter").textContent = `${checked}/${all} listas`;
}

function renderResult(data) {
  document.getElementById("resTitle").textContent = data.titulo;
  document.getElementById("resSummary").textContent = data.resumen;
  document.getElementById("resDeadline").textContent = data.fecha_limite || "Sin fecha";

  const badge = document.getElementById("resPriority");
  badge.textContent = data.prioridad;
  badge.className = `badge ${data.prioridad}`;

  const list = document.getElementById("resTasks");
  list.innerHTML = "";
  (data.tareas || []).forEach((tarea) => {
    const li = document.createElement("li");
    const cb = document.createElement("input");
    cb.type = "checkbox";
    cb.addEventListener("change", () => {
      li.classList.toggle("done", cb.checked);
      updateTaskCounter();
    });

    const span = document.createElement("span");
    span.textContent = tarea;

    li.append(cb, span);
    list.appendChild(li);
  });

  updateTaskCounter();
  skeletonState.classList.add("hidden");
  resultState.classList.remove("hidden");
}

function analyzeInBrowser(texto) {
  const oraciones = texto.split(/[.\n]+/).map((s) => s.trim()).filter((s) => s.length > 8);
  const titulo = oraciones[0] ? (oraciones[0].length > 46 ? oraciones[0].slice(0, 46) + "..." : oraciones[0]) : "Nota estructurada";
  const resumen = oraciones.slice(0, 2).join(". ") + (oraciones.length ? "." : "Texto procesado.");
  const tareas = oraciones.slice(1, 5).map((s) => s.charAt(0).toUpperCase() + s.slice(1));
  if (!tareas.length) tareas.push("Revisar puntos clave", "Definir próximos pasos");

  const low = texto.toLowerCase();
  let prioridad = "Baja";
  if (/(urgente|hoy|crítico|inmediato|entrega|error)/.test(low)) prioridad = "Alta";
  else if (/(pronto|semana|viernes|revisar|pendiente)/.test(low)) prioridad = "Media";

  return {
    id: Date.now(),
    titulo,
    resumen,
    tareas,
    prioridad,
    fecha_limite: "Sin fecha definida",
    fecha_creacion: new Date().toLocaleString("es-AR", { dateStyle: "short", timeStyle: "short" }),
  };
}

function getLocalHistory() {
  return JSON.parse(localStorage.getItem("smartbrief_history") || "[]");
}

async function deleteAnalysis(id, event) {
  event.stopPropagation();

  if (!useLocalFallback) {
    const res = await fetch(`/api/analisis/${id}`, { method: "DELETE" });
    if (!res.ok) return;
  } else {
    const updated = getLocalHistory().filter((item) => item.id !== id);
    localStorage.setItem("smartbrief_history", JSON.stringify(updated));
  }

  if (String(resultState.dataset.currentId) === String(id)) {
    resultState.classList.add("hidden");
    resultState.dataset.currentId = "";
  }

  await loadHistory();
}

async function loadHistory() {
  let items = [];
  if (!useLocalFallback) {
    try {
      const params = new URLSearchParams({
        prioridad: currentPriority,
        q: searchInput.value.trim(),
      });
      const res = await fetch(`/api/analisis?${params}`);
      if (!res.ok) throw new Error("No backend");
      items = await res.json();
      modeIndicator.textContent = "Backend Python + SQL";
    } catch {
      useLocalFallback = true;
      modeIndicator.textContent = "Modo Demo Web (Local)";
    }
  }

  if (useLocalFallback) {
    const q = searchInput.value.trim().toLowerCase();
    items = getLocalHistory().filter((item) => {
      const matchPrio = currentPriority === "Todas" || item.prioridad === currentPriority;
      const matchText = !q || item.titulo.toLowerCase().includes(q) || item.resumen.toLowerCase().includes(q);
      return matchPrio && matchText;
    });
  }

  historyList.innerHTML = "";
  if (!items.length) {
    historyList.innerHTML = `<p style="color:var(--text-muted);font-size:0.82rem;padding:0.25rem;">Sin notas guardadas aún.</p>`;
    return;
  }

  items.forEach((item) => {
    const div = document.createElement("div");
    div.className = "history-item";

    const content = document.createElement("div");
    content.className = "history-content";
    content.innerHTML = `
      <h5>${item.titulo}</h5>
      <div class="history-meta">
        <span>${item.prioridad}</span>
        <span>${item.fecha_creacion}</span>
      </div>
    `;
    content.addEventListener("click", () => {
      resultState.dataset.currentId = item.id;
      renderResult(item);
    });

    const delBtn = document.createElement("button");
    delBtn.type = "button";
    delBtn.className = "delete-btn";
    delBtn.title = "Eliminar del historial";
    delBtn.textContent = "✕";
    delBtn.addEventListener("click", (e) => deleteAnalysis(item.id, e));

    div.append(content, delBtn);
    historyList.appendChild(div);
  });
}

analyzeBtn.addEventListener("click", async () => {
  const texto = rawText.value.trim();
  if (!texto) return;

  analyzeBtn.disabled = true;
  resultState.classList.add("hidden");
  skeletonState.classList.remove("hidden");

  try {
    if (!useLocalFallback) {
      const res = await fetch("/api/estructurar", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ texto }),
      });
      if (!res.ok) throw new Error("Backend error");
      const data = await res.json();
      renderResult(data);
    } else {
      await new Promise((r) => setTimeout(r, 450));
      const data = analyzeInBrowser(texto);
      const history = [data, ...getLocalHistory()];
      localStorage.setItem("smartbrief_history", JSON.stringify(history));
      renderResult(data);
    }
    rawText.value = "";
    await loadHistory();
  } finally {
    analyzeBtn.disabled = false;
  }
});

sampleBtn.addEventListener("click", () => {
  rawText.value = SAMPLE_TEXT;
  rawText.focus();
});

newNoteBtn.addEventListener("click", () => {
  rawText.value = "";
  resultState.classList.add("hidden");
  rawText.focus();
});

document.querySelectorAll(".filter-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".filter-btn").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    currentPriority = btn.dataset.priority;
    loadHistory();
  });
});

searchInput.addEventListener("input", () => loadHistory());

loadHistory();