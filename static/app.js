const $ = id => document.getElementById(id);
const STEPS = [["transcribe","Transcript"],["title","Title"],["summary","Summary"],
  ["actions","Action items"],["decisions","Key decisions"],["questions","Open questions"],["index","Finishing touches"]];
let job = null;

async function api(path, body) {
  const opts = {method: "POST"};
  if (body instanceof FormData) opts.body = body;
  else if (body) { opts.headers = {"Content-Type": "application/json"}; opts.body = JSON.stringify(body); }
  const res = await fetch("/api/" + path, opts);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Server error. Check the terminal.");
  return data;
}

function busy(on) {
  $("go").disabled = $("file").disabled = on;
}
function chatReady(on) {
  $("chat").hidden = !on;
}
function card(title, text) {
  const a = document.createElement("article");
  a.innerHTML = "<h3></h3><div></div>";
  a.querySelector("h3").textContent = title;
  a.querySelector("div").textContent = text.replace(/\*\*/g, "");
  $("results").append(a);
}

async function run(start) {
  busy(true); chatReady(false); $("export").hidden = true;
  $("results").innerHTML = ""; $("log").innerHTML = "";
  $("live").hidden = false; $("bar").value = 0; $("quote").textContent = "";
  $("live").scrollIntoView();
  try {
    $("status").textContent = "Sending your video…";
    const first = await start();
    job = first.job_id; $("quote").textContent = first.quote;
    for (const [i, [step, label]] of STEPS.entries()) {
      $("status").textContent = `Step ${i + 1} of ${STEPS.length}: ${label}…`;
      const data = await api(`jobs/${job}/${step}`, step === "transcribe" ? {language: $("lang").value} : null);
      $("quote").textContent = data.quote;
      if (step !== "index") card(label, data.result);
      $("bar").value = i + 1;
    }
    $("status").textContent = "Your results are ready.";
    $("txt").href = `/api/jobs/${job}/export/txt`;
    $("pdf").href = `/api/jobs/${job}/export/pdf`;
    $("export").hidden = false; chatReady(true);
  } catch (err) {
    $("status").textContent = err.message;
  }
  busy(false);
}

$("file").onchange = e => {
  const file = e.target.files[0];
  if (!file) return;
  const form = new FormData();
  form.append("file", file);
  run(() => api("upload", form));
  e.target.value = "";
};
$("go").onclick = () => run(() => api("youtube", {url: $("url").value}));

function bubble(text, cls) {
  const d = document.createElement("div");
  d.className = cls || ""; d.textContent = text;
  $("log").append(d); $("log").scrollTop = $("log").scrollHeight;
  return d;
}
$("ask").onsubmit = async e => {
  e.preventDefault();
  const question = $("q").value.trim();
  if (!question) return;
  $("q").value = ""; bubble(question, "me");
  const answer = bubble("Thinking…");
  try {
    const data = await api(`jobs/${job}/chat`, {question});
    answer.textContent = data.answer.replace(/\*\*/g, "") + "\n\n✦ " + data.quote;
  } catch (err) { answer.textContent = err.message; }
};