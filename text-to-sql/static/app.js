const form = document.getElementById("query-form");
const questionInput = document.getElementById("question-input");
const tableInput = document.getElementById("table-input");
const clearBtn = document.getElementById("clear-btn");
const sqlOutput = document.getElementById("sql-output");
const engineTag = document.getElementById("engine-tag");
const tableBadge = document.getElementById("table-badge");
const noteOutput = document.getElementById("note-output");
const copySqlBtn = document.getElementById("copy-sql-btn");

async function generateSQL(question, tableName) {
  sqlOutput.textContent = "-- Generando consulta SQL con SQLMind...";
  noteOutput.textContent = "Analizando tu pregunta...";

  try {
    const res = await fetch("/api/query", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        question,
        table_name: tableName || "",
      }),
    });
    const data = await res.json();

    if (!res.ok) {
      sqlOutput.textContent = "-- No se pudo generar la consulta";
      noteOutput.innerHTML = `<span class="error-msg">${data.error || "Error en la petición"}</span>`;
      return;
    }

    sqlOutput.textContent = data.sql;
    engineTag.textContent = data.engine;
    tableBadge.textContent = `Tabla: ${data.table_name}`;
    noteOutput.textContent = data.note;
  } catch (err) {
    sqlOutput.textContent = "-- Error de conexión";
    noteOutput.innerHTML = `<span class="error-msg">No se pudo conectar con el servidor: ${err.message}</span>`;
  }
}

form.addEventListener("submit", (e) => {
  e.preventDefault();
  const q = questionInput.value.trim();
  const t = tableInput.value.trim();
  if (q) {
    generateSQL(q, t);
  }
});

clearBtn.addEventListener("click", () => {
  questionInput.value = "";
  tableInput.value = "";
  sqlOutput.textContent = '-- Escribe una pregunta arriba y presiona "Generar SQL".';
  engineTag.textContent = "Listo para generar";
  tableBadge.textContent = "Tabla: name_de_tu_tabla";
  noteOutput.textContent =
    "Consejo: si indicas el nombre de tu tabla abajo del buscador, SQLMind lo tomará como contexto.";
  questionInput.focus();
});

document.querySelectorAll(".chip").forEach((chip) => {
  chip.addEventListener("click", () => {
    const q = chip.getAttribute("data-q") || "";
    const t = tableInput.value.trim();
    questionInput.value = q;
    generateSQL(q, t);
  });
});

copySqlBtn.addEventListener("click", async () => {
  const sqlText = sqlOutput.textContent.trim();
  if (!sqlText || sqlText.startsWith("--")) return;
  try {
    await navigator.clipboard.writeText(sqlText);
    const prev = copySqlBtn.textContent;
    copySqlBtn.textContent = "¡Copiado!";
    setTimeout(() => {
      copySqlBtn.textContent = prev;
    }, 1400);
  } catch {
    copySqlBtn.textContent = "Error al copiar";
  }
});

document.querySelectorAll(".nav-item").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".nav-item").forEach((b) => b.classList.remove("active"));
    btn.classList.add("active");
    const targetId = btn.getAttribute("data-target");
    const targetEl = document.getElementById(targetId);
    if (targetEl) {
      targetEl.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  });
});