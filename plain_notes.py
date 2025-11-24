# plain_notes.py
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os, datetime, pathlib, uvicorn

app = FastAPI()

# Allow localhost browser to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET","POST","OPTIONS"],
    allow_headers=["*"],
)

BASE_SAVE_DIR = "Saved_Files"

# Serve a very small favicon/static if needed (we're embedding everything in the HTML)
# But keep a static mount in case you want to add assets later.
if not os.path.exists("static"):
    os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    # The whole UI is embedded here (HTML + CSS + JS)
    html = """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Notepad</title>
<style>
  :root{
    --left-start: rgb(95,146,153);
    --left-end:   rgb(171,209,200);
    --right-start: rgb(184,207,157);
    --right-end:  rgb(238,246,205);
    --editor-bg: #ffffff;
    --status-bg: #f3f4f6;
    --text-color: #111827;
  }
  html,body{height:100%; margin:0; font-family:system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial;}
  /* Make the app fill the entire browser window */
  body{
    margin:0;
    padding:0;
    width:100vw;
    height:100vh;
    background:#efefef;
    display:flex;
    align-items:center;
    justify-content:center;
    box-sizing:border-box;
  }

  /* Full-page app container */
  .app-wrap{
    width:100%;
    height:100%;
    max-width:100%;
    max-height:100%;
    display:flex;
    overflow:hidden;
    background:transparent;
    border-radius:12px;
    box-shadow:0 12px 40px rgba(0,0,0,0.12);
  }

  /* Dynamic responsive gradient sidebars */
  .side{
    width:clamp(80px, 12vw, 200px);    /* responsive width */
    flex:0 0 clamp(80px, 12vw, 200px); /* same value for flex-basis */
    display:block;
  }

  /* Left gradient */
  .left-side{
    background: linear-gradient(to bottom, var(--left-start), var(--left-end));
  }

  /* Right gradient */
  .right-side{
    background: linear-gradient(to bottom, var(--right-start), var(--right-end));
  }

  .left-side{
    background: linear-gradient(to bottom, var(--left-start), var(--left-end));
  }
  .right-side{
    background: linear-gradient(to bottom, var(--right-start), var(--right-end));
  }

  /* center editor area */
  .center{
    flex:1 1 auto;
    display:flex;
    flex-direction:column;
    background: var(--editor-bg);
  }

  /* top menu bar */
  .menubar{
    height:44px;
    display:flex;
    align-items:center;
    padding:0 12px;
    gap:8px;
    background:transparent;
  }
  .menubar button{
    border:0;
    background:transparent;
    padding:6px 10px;
    border-radius:6px;
    cursor:pointer;
    font-size:14px;
  }
  .menubar button:hover{ background: rgba(0,0,0,0.04); }

  /* editor */
  .editor {
    flex:1 1 auto;
    padding:18px;
  }
  textarea#note {
    width:100%;
    height:100%;
    resize:none;
    border:0;
    outline:0;
    font-size:16px;
    line-height:1.5;
    color:var(--text-color);
    background:transparent;
    font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial;
  }

  /* status */
  .status{
    height:34px;
    background: var(--status-bg);
    display:flex;
    align-items:center;
    justify-content:space-between;
    padding:0 12px;
    font-size:13px;
    color:#444;
    border-top:1px solid rgba(0,0,0,0.04);
  }

  /* small helpers */
  .muted{ color:#666; font-size:13px; }
  .grow{ flex:1 1 auto; }

  @media (max-width:900px){
    .app-wrap{ width:92vw; height:88vh; }
    .side{ display:none; }
  }
</style>
</head>
<body>
<div class="app-wrap" role="application" aria-label="Plain Notes">
  <div class="side left-side" aria-hidden="true"></div>

  <div class="center">
    <div class="menubar" role="toolbar">
      <button id="newBtn" title="New (Ctrl+N)">New</button>
      <button id="saveBtn" title="Save (Ctrl+S)">Save</button>
      <div class="grow"></div>
      <div class="muted">Plain Notes</div>
    </div>

    <div class="editor">
      <textarea id="note" placeholder="Start typing..."></textarea>
    </div>

    <div class="status" role="status">
      <div id="counters">Words: 0 | Chars: 0</div>
      <div class="muted" id="savedInfo">Not saved</div>
    </div>
  </div>

  <div class="side right-side" aria-hidden="true"></div>
</div>

<script>
(function(){
  const note = document.getElementById("note");
  const counters = document.getElementById("counters");
  const savedInfo = document.getElementById("savedInfo");
  const saveBtn = document.getElementById("saveBtn");
  const newBtn = document.getElementById("newBtn");

  let lastSavedText = "";
  let isSaving = false;

  function updateCounters(){
    const text = note.value;
    const chars = text.length;
    const words = text.trim() ? text.trim().split(/\\s+/).length : 0;
    counters.textContent = `Words: ${words} | Chars: ${chars}`;
    // mark unsaved
    if(text !== lastSavedText){
      savedInfo.textContent = "Unsaved";
    } else {
      savedInfo.textContent = "Saved";
    }
  }

  // Debounce typing updates
  let debounce;
  note.addEventListener("input", ()=> {
    clearTimeout(debounce);
    debounce = setTimeout(updateCounters, 150);
  });

  // Save function: asks filename, POST to /save
  async function doSave(proposedName){
    if(isSaving) return;
    const text = note.value;
    if(!text && !confirm("Text is empty. Save empty file?")) return false;

    let filename = proposedName;
    if(!filename){
      filename = prompt("Enter filename (without extension):", proposedName || "");
      if(filename === null) return false; // cancelled
    }
    filename = filename.trim();
    if(!filename) { alert("Filename required."); return false; }
    // Ensure .txt
    if(!filename.toLowerCase().endsWith(".txt")) filename = filename + ".txt";

    try {
      isSaving = true;
      const resp = await fetch("/save", {
        method:"POST",
        headers: {"Content-Type":"application/x-www-form-urlencoded"},
        body: new URLSearchParams({ filename, text })
      });
      const data = await resp.json();
      if(resp.ok && data.success){
        lastSavedText = text;
        savedInfo.textContent = `Saved: ${data.path}`;
        updateCounters();
        return true;
      } else {
        alert("Save failed: " + (data.error || "unknown"));
        return false;
      }
    } catch(err){
      alert("Save error: " + err);
      return false;
    } finally {
      isSaving = false;
    }
  }

  // New file behavior
  async function newFile(){
    if(note.value.trim() && note.value !== lastSavedText){
      const want = confirm("Discard current text? (You have unsaved changes)");
      if(!want) return;
    }
    note.value = "";
    lastSavedText = "";
    updateCounters();
    savedInfo.textContent = "Not saved";
  }

  // Bind buttons
  saveBtn.addEventListener("click", ()=> doSave());
  newBtn.addEventListener("click", newFile);

  // Keyboard shortcuts
  window.addEventListener("keydown", function(e){
    // Ctrl/Meta + S
    if((e.ctrlKey || e.metaKey) && (e.key === "s" || e.key === "S")){
      e.preventDefault();
      doSave();
    }
    // Ctrl/Meta + N
    if((e.ctrlKey || e.metaKey) && (e.key === "n" || e.key === "N")){
      e.preventDefault();
      newFile();
    }
    // Ctrl/Meta + W -> attempt to close tab (ask to save)
    if((e.ctrlKey || e.metaKey) && (e.key === "w" || e.key === "W")){
      e.preventDefault();
      // Ask to save if unsaved
      if(note.value.trim() && note.value !== lastSavedText){
        const r = confirm("You have unsaved changes. Save before closing?");
        if(r){
          doSave().then(ok=> {
            if(ok) window.close();
          });
        } else {
          window.close();
        }
      } else {
        window.close();
      }
    }
  });

  // Warn on unload if unsaved
  window.addEventListener("beforeunload", function(e){
    if(note.value.trim() && note.value !== lastSavedText){
      e.preventDefault();
      e.returnValue = "";
      return "";
    }
  });

  // Initialize counters on load
  updateCounters();
})();
</script>
</body>
</html>
    """
    return HTMLResponse(html)


@app.post("/save")
async def save_endpoint(filename: str = Form(...), text: str = Form(...)):
    # sanitize filename: allow letters, numbers, dot, _, -, no path separators
    safe = "".join(c for c in filename.strip() if (c.isalnum() or c in "._-"))
    if not safe:
        safe = "note.txt"
    if not safe.lower().endswith(".txt"):
        safe = safe + ".txt"

    # Folder only uses DATE, no timestamp
    today = datetime.datetime.now().strftime("%Y-%m-%d")
    save_dir = os.path.join(BASE_SAVE_DIR, today)

    try:
        os.makedirs(save_dir, exist_ok=True)
    except Exception as e:
        return JSONResponse({"success": False, "error": f"Could not create directory: {e}"}, status_code=500)

    save_path = os.path.join(save_dir, safe)

    try:
        with open(save_path, "w", encoding="utf-8") as f:
            f.write(text)
    except Exception as e:
        return JSONResponse({"success": False, "error": f"Could not write file: {e}"}, status_code=500)

    return JSONResponse({"success": True, "path": f"{save_dir}/{safe}"})

@app.get("/list-files")
async def list_files():
    root = pathlib.Path(BASE_SAVE_DIR)
    if not root.exists():
        return JSONResponse({"dates": []})

    result = {}

    # Loop through each date folder
    for date_folder in sorted(root.iterdir()):
        if date_folder.is_dir():
            files = [f.name for f in date_folder.iterdir() if f.is_file()]
            result[date_folder.name] = files

    return JSONResponse(result)

@app.get("/health", response_class=PlainTextResponse)
async def health():
    return "ok"

@app.get("/open")
async def open_file(date: str, filename: str):
    path = os.path.join(BASE_SAVE_DIR, date, filename)
    if not os.path.exists(path):
        return JSONResponse({"success": False, "error": "File not found"}, status_code=404)

    try:
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        return JSONResponse({"success": True, "content": content})
    except Exception as e:
        return JSONResponse({"success": False, "error": str(e)}, status_code=500)


if __name__ == "__main__":
    # For local testing without Docker: uvicorn app:app --reload
    uvicorn.run("plain_notes:app", host="0.0.0.0", port=8080, log_level="info")
