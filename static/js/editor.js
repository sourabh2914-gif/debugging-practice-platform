require.config({ paths: { vs: "https://cdn.jsdelivr.net/npm/monaco-editor@0.45.0/min/vs" } });

let editor;
require(["vs/editor/editor.main"], function () {
  editor = monaco.editor.create(document.getElementById("editor"), {
    value: CODE,
    language: "python",
    theme: "vs-dark"
  });
});

function run() {
  fetch("/api/run", {
    method: "POST",
    headers: {"Content-Type":"application/json"},
    body: JSON.stringify({code: editor.getValue()})
  }).then(r=>r.json()).then(d=>{
    out.innerText = d.output || d.error;
  });
}

function submit() {
  fetch("/api/submit", {
    method: "POST",
    headers: {"Content-Type":"application/json"},
    body: JSON.stringify({problem_id: PID, code: editor.getValue()})
  }).then(r=>r.json()).then(d=>{
    out.innerText = d.status + "\n" + d.output;
  });
}
