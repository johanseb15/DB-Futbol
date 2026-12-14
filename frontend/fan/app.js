const list = document.querySelector("#match-list");
const statusBox = document.querySelector("#status");
const count = document.querySelector("#match-count");
const refresh = document.querySelector("#refresh");

const statusNames = {
  scheduled: "Programado", live: "En juego", finished: "Finalizado",
  postponed: "Postergado", cancelled: "Cancelado", suspended: "Suspendido"
};

function localTime(value) {
  if (!value) return "Fecha por confirmar";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "Fecha por confirmar";
  return new Intl.DateTimeFormat("es-AR", { dateStyle: "medium", timeStyle: "short" }).format(date);
}

function renderMatch(match) {
  const article = document.createElement("article");
  article.className = "match";
  const meta = document.createElement("div");
  meta.className = "meta";
  const competition = document.createElement("strong");
  competition.textContent = match.competition_name || "Competición sin nombre";
  meta.append(competition, document.createTextNode(`${match.season_name || ""} · ${localTime(match.kickoff_time)}`));

  const teams = document.createElement("div");
  teams.className = "teams";
  const home = document.createElement("span");
  home.textContent = match.home_team_name;
  const away = document.createElement("span");
  away.textContent = match.away_team_name;
  const score = document.createElement("span");
  const hasScore = match.home_score !== null && match.away_score !== null;
  score.className = hasScore ? "score" : "score pending";
  score.textContent = hasScore ? `${match.home_score} – ${match.away_score}` : "vs";
  teams.append(home, score, away);

  const matchStatus = document.createElement("div");
  matchStatus.className = "status";
  matchStatus.append(document.createTextNode(statusNames[match.status] || match.status || "Estado desconocido"));
  if (match.updated_at) {
    const freshness = document.createElement("time");
    freshness.className = "freshness";
    freshness.dateTime = match.updated_at;
    freshness.textContent = `Actualizado ${localTime(match.updated_at)}`;
    matchStatus.append(freshness);
  }
  article.append(meta, teams, matchStatus);
  return article;
}

async function loadMatches() {
  refresh.disabled = true;
  statusBox.hidden = false;
  statusBox.textContent = "Cargando partidos…";
  try {
    const response = await fetch("/v1/public/matches", { cache: "no-store", headers: { Accept: "application/json" } });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const data = await response.json();
    list.replaceChildren(...data.items.map(renderMatch));
    count.textContent = `${data.count} ${data.count === 1 ? "partido" : "partidos"} en esta vista`;
    if (data.count === 0) {
      statusBox.textContent = "Todavía no hay partidos registrados para mostrar. Probá actualizar más tarde.";
    } else {
      statusBox.hidden = true;
    }
  } catch {
    list.replaceChildren();
    count.textContent = "Información no disponible";
    statusBox.textContent = "No se pudieron cargar los partidos. Revisá tu conexión y probá de nuevo con Actualizar.";
  } finally {
    refresh.disabled = false;
  }
}

refresh.addEventListener("click", loadMatches);
loadMatches();
