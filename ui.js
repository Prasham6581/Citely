const $ = s => document.querySelector(s);
let pages = [];
let version = 0;
async function post(action, body = {}) {
  const res = await fetch("/api/" + action, {
    method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(body)
  });
  const result = await res.json();
  if (!res.ok) throw Error(result.error);
  return result;
}

function element(tag, text, style = "") {
  const el = document.createElement(tag);
  el.textContent = text;
  el.className = style;
  return el;
}

function report(e) {
  $("[data-error]").textContent = e.message;
  $("[data-error]").scrollIntoView({block:"center"});
}

function setNotes(name, source, demo = false) {
  if (!source.join("").trim() || source.length > 120 || source.join("").length > 600000)
    throw Error("Use 1–120 nonempty text pages with up to 600,000 characters total.");
  version++;
  pages = source;
  $("#doc").textContent = name;
  $("#pages").textContent = pages.length + (pages.length === 1 ? " page" : " pages");
  $("#query").value = "";
  $("#paste").value = "";
  $("[data-error]").textContent = "";
  $("#results").replaceChildren();
  $("#examples").replaceChildren();
  $("#status").textContent = "Notes loaded. Enter a question to find passages.";
  if (demo) {
    for (const query of ["What is a hash collision?", "How does BFS find shortest paths?", "Where is the exam room?"]) {
      const button = element("button", query, "secondary");
      button.onclick = () => search(query);
      $("#examples").append(button);
    }
    search("What is a hash collision?");
  }
}

function card(hit, index) {
  const section = document.createElement("section");
  const line = element("div", "", "row");
  line.append(element("div", (index ? "Related passage" : "Best match") + " · Page " + hit.page, "kicker"));
  line.append(element("small", "Matched " + hit.matched.join(", ")));
  const quote = document.createElement("blockquote");
  for (const word of hit.excerpt.split(/([\p{L}\p{N}]+)/u)) {
    quote.append(hit.matched.includes(word.toLowerCase()) ? element("mark", word) : document.createTextNode(word));
  }
  const details = document.createElement("details");
  details.append(element("summary", "Read page " + hit.page), element("p", pages[hit.page - 1]));
  section.append(line, quote, details);
  return section;
}

async function search(query) {
  const current = ++version;
  $("#query").value = query;
  $("#results").replaceChildren();
  $("[data-error]").textContent = "";
  $("#status").textContent = "Searching…";
  try {
    const {hits} = await post("search", {pages, query});
    if (version !== current) return;
    $("#status").textContent = hits.length ?
      "Ranked by BM25 · " + hits.length + (hits.length === 1 ? " page" : " pages") + " with matching terms" :
      "No strong match. Try fewer keywords or check whether the topic is in your notes.";
    $("#results").replaceChildren(...hits.map(card));
  } catch(e) {
    if (version === current) {
      $("#status").textContent = "";
      report(e);
    }
  }
}

function useText(name, text) {
  setNotes(name, text.replaceAll("\r\n","\n").split(/\n---\n|\f/));
}
$("#source").onsubmit = e => {
  e.preventDefault();
  try { useText("Pasted notes", $("#paste").value); } catch(error) { report(error); }
};
$("#search").onsubmit = e => { e.preventDefault(); search($("#query").value); };
$("#file").onchange = async e => {
  const file = e.target.files[0];
  if (!file) return;
  try {
    if (file.size > 8000000) throw Error("Choose a file up to 8 MB.");
    if (file.name.toLowerCase().endsWith(".pdf")) {
      const encoded = await new Promise((resolve, reject) => {
        const reader = new FileReader();
        reader.onload = () => resolve(reader.result.split(",")[1]);
        reader.onerror = () => reject(Error("File could not be read."));
        reader.readAsDataURL(file);
      });
      const result = await post("pdf", {file:encoded});
      setNotes(file.name, result.pages);
    } else useText(file.name, await file.text());
  } catch(error) { report(error); }
  finally { e.target.value = ""; }
};
async function loadSample() {
  try { setNotes("Data structures · Sample", (await post("sample")).pages, true); }
  catch(error) { report(error); }
}
$("#sample").onclick = loadSample;
loadSample();
