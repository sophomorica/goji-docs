"""Checks for format 2 (teach-only) lessons. validate_package.py calls this; see LESSON_PACKAGES.md section 9."""
import json, os, random, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
CURR = os.path.dirname(os.path.dirname(HERE))
LESSONS = os.path.join(CURR, "assets", "lessons")
BUILD = os.path.join(CURR, "tools", "lesson_shell", "build.py")

# What passes, by kind of check. Same numbers as goji-computer backend/database/learning_rules.py.
CHECK_PASS = {"new_problems": (10, 8), "new_passage": (5, 4), "bank": (10, 8), "parent": (3, 3)}
PROOF_DAYS = 3
NEVER_SAY = re.compile(r"\b(wrong|incorrect|failed|failure|try again|oops)\b", re.I)
THREE_JS = re.compile(r"<script>/\* three[\s\S]*?</script>")
SIZES = ((1280, 720), (1024, 768), (375, 667))


def read(*p):
    with open(os.path.join(*p), encoding="utf-8") as f:
        return f.read()


def all_text(folder, name):
    out = ""
    for root, _, files in os.walk(os.path.join(CURR, folder)):
        out += "".join(read(root, f) for f in files if name(f))
    return out


def items_ok(items, where):
    msgs, longest, shortest = [], 0, 0
    for i, q in enumerate(items):
        at = f"{where} item {i + 1}"
        ch = q.get("choices", [])
        if len(ch) != 4 or len(set(ch)) != 4:
            msgs.append(f"{at}: needs 4 different choices")
        if q.get("answer") not in ch:
            msgs.append(f"{at}: answer is not a choice")
        if set(q.get("not_yet", {})) != set(ch) - {q.get("answer")}:
            msgs.append(f"{at}: every other choice needs its reason in not_yet")
        rest = [len(c) for c in ch if c != q.get("answer")]
        longest += len(q["answer"]) > max(rest)
        shortest += len(q["answer"]) < min(rest)
    n = len(items)
    # The Goji shows choices in the stored order, so neither length nor place may give the answer away.
    if longest > .4 * n or shortest > .4 * n:
        msgs.append(f"{where}: the answer is the longest choice {longest} times and the shortest {shortest} times out of {n}")
    places = [q["choices"].index(q["answer"]) for q in items if q["answer"] in q["choices"]]
    if any(places.count(p) > .4 * n for p in range(4)):
        msgs.append(f"{where}: the answer sits in one place too often {[places.count(p) for p in range(4)]}")
    return msgs


def repeated(what, *lists):
    return [f"{what} repeated: {x[:50]}" for xs in lists for x in sorted(set(xs)) if xs.count(x) > 1]


def check_file(L, d):
    k, C, msgs = L["check"]["kind"], json.loads(read(d, L["check"]["file"])), []
    if (C.get("skill"), C.get("kind")) != (L["skill"], k):
        msgs.append("check.json skill or kind differs from lesson.json")
    if NEVER_SAY.search(json.dumps(C)):
        msgs.append(f"check.json says {NEVER_SAY.search(json.dumps(C)).group(0)!r}")
    if k == "new_passage":
        P = C["passages"]
        if len(P) < PROOF_DAYS:
            msgs.append(f"{len(P)} passages: a child needs a new one on each of {PROOF_DAYS} proof days")
        for p in P:
            if len(p["items"]) != L["check"]["n_items"]:
                msgs.append(f"passage {p['id']}: needs {L['check']['n_items']} questions")
            text = " ".join(p["text"])
            for c in (c for q in p["items"] for c in q["choices"] if c.startswith("“")):
                if c.strip("“”") not in text:
                    msgs.append(f"passage {p['id']}: {c} is not word for word in the passage")
            # a child sees one passage at a time, so each must stand on its own
            msgs += items_ok(p["items"], f"passage {p['id']}")
        msgs += repeated("passage", [" ".join(p["text"]) for p in P], [p["id"] for p in P])
    elif k == "bank":
        n = L["check"]["n_items"]
        if sum(C["mix"].values()) != n:
            msgs.append("mix does not add up to n_items")
        for part, take in C["mix"].items():
            have = sum(q["part"] == part for q in C["items"])
            if have < take * PROOF_DAYS:
                msgs.append(f"bank part {part}: {have} items, {take * PROOF_DAYS} needed for {PROOF_DAYS} proof days")
        msgs += repeated("bank item", [q["prompt"] + q["answer"] for q in C["items"]], [q["id"] for q in C["items"]])
        msgs += items_ok(C["items"], "bank")
    elif k == "parent":
        if len(C["prompts"]) < PROOF_DAYS:
            msgs.append("too few prompts for the proof days")
        msgs += repeated("prompt", [p["text"] for p in C["prompts"]], [p["id"] for p in C["prompts"]])
    return msgs


def structural(lid):
    d, msgs = os.path.join(LESSONS, lid), []
    L, html = json.loads(read(d, "lesson.json")), read(d, "index.html")
    need = ("id title subject band grade_hint skill va_sol objectives comes_after duration_min stages completion "
            "module_id teach practice check version entry").split()
    msgs += [f"lesson.json missing {k}" for k in need if k not in L]
    if msgs:
        return msgs
    if L["id"] != lid:
        msgs.append("lesson.json id differs from the folder")
    if L["stages"] != ["teach"] or L["completion"] != "goji-module-finished":
        msgs.append("a format 2 lesson has stages [\"teach\"] and completion goji-module-finished")
    skills = all_text("skills", lambda f: f.endswith(".md"))
    msgs += [f"skill {s} is not in skills/" for s in {L["skill"], *L["va_sol"], *L["comes_after"]} if f"| {s} |" not in skills]
    if L["skill"] not in L["va_sol"]:
        msgs.append("skill is not in va_sol")
    objectives = all_text("subjects", lambda f: f == "OBJECTIVES.md")
    msgs += [f"objective {o} not found" for o in L["objectives"] if f"`{o}`" not in objectives]
    if not os.path.isfile(os.path.join(CURR, "subjects", L["subject"], "lessons", lid + ".md")):
        msgs.append("no lesson plan with this id")
    if not L["practice"]:
        msgs.append("needs at least one practice")
    c = L["check"]
    if (c.get("n_items"), c.get("pass")) != CHECK_PASS.get(c.get("kind")):
        msgs.append(f"check numbers do not match the rules for {c.get('kind')}")
    if L["subject"] in ("reading", "writing") and len(L.get("parent_questions", [])) != 3:
        msgs.append("a reading or writing lesson needs three parent questions")
    if "file" in c:
        msgs += check_file(L, d)
    elif "source" not in c:
        msgs.append("check needs a file or a source")
    if os.path.isfile(os.path.join(d, "lesson.src.html")):
        if subprocess.run([sys.executable, BUILD, "--check", lid], stdout=subprocess.DEVNULL).returncode:
            msgs.append("index.html is out of date: run tools/lesson_shell/build.py")
    # the library is not ours to read; everything around it is
    own = THREE_JS.sub("", html)
    if NEVER_SAY.search(own):
        msgs.append(f"the lesson says {NEVER_SAY.search(own).group(0)!r}")
    kb = len(html.encode()) // 1024
    if kb > (1500 if own != html else 300):
        msgs.append(f"index.html is {kb} KB")
    if re.search(r"""(src|href)\s*=\s*["']https?:|@font-face|\bfetch\s*\(|XMLHttpRequest|localStorage|sessionStorage""", own):
        msgs.append("index.html loads or stores something")
    return msgs


LOOK = """()=>{
  const bad=[],W=document.documentElement;
  if(W.scrollWidth>innerWidth+1)bad.push('scrolls sideways');
  if(/\\[object|undefined|NaN/.test(document.body.innerText))bad.push('broken text on screen');
  for(const e of document.querySelectorAll('body *')){
    const s=getComputedStyle(e),r=e.getBoundingClientRect();
    if(s.visibility==='hidden'||!r.width||/^(SCRIPT|STYLE)$/.test(e.tagName)||e.closest('svg'))continue;
    const own=[...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim());
    if(own&&parseFloat(s.fontSize)<16)bad.push('text under 16px: '+e.textContent.trim().slice(0,30));
    if(own&&e.scrollWidth>e.clientWidth+2&&s.display!=='inline')bad.push('text does not fit: '+e.textContent.trim().slice(0,30));
    if(e.tagName==='BUTTON'&&(r.width<44||r.height<44))bad.push('small button: '+e.textContent.trim().slice(0,30));
  }
  return {bad,tall:W.scrollHeight>innerHeight+1};
}"""
STATE = "()=>({done:__goji.state().finished,beat:__goji.beat(),acts:__goji.actions()})"


def play(lid):
    from playwright.sync_api import sync_playwright
    d = os.path.join(LESSONS, lid)
    L, shell, msgs = json.loads(read(d, "lesson.json")), os.path.isfile(os.path.join(d, "lesson.src.html")), []
    url = "file://" + os.path.join(d, "index.html")
    with sync_playwright() as pw:
        b = pw.chromium.launch()

        def open_page(size, **kw):
            pg = b.new_page(viewport=dict(zip(("width", "height"), size)), **kw)
            pg.on("pageerror", lambda e: msgs.append(f"page error: {e}"))
            pg.on("console", lambda m: msgs.append(f"console: {m.text[:120]}")
                  if m.type in ("error", "warning") and "GPU stall" not in m.text else None)
            pg.on("request", lambda r: msgs.append(f"network: {r.url[:80]}")
                  if not r.url.startswith(("file:", "data:", "blob:", "about:")) else None)
            pg.add_init_script("window.SENT=[];addEventListener('message',e=>SENT.push(e.data))")
            pg.goto(url)
            return pg

        def look(pg, at, size):
            r = pg.evaluate(LOOK)
            msgs.extend(f"{size[0]}px {at}: {m}" for m in r["bad"])
            if shell and size[0] == 1280 and r["tall"]:
                msgs.append(f"{at}: does not fit 1280x720 without scrolling")

        def to_end(pg, size, wait=0, clicks=1):
            """Follow the tap that moves the lesson on. Returns the number of taps."""
            for n in range(120):
                s = pg.evaluate(STATE)
                look(pg, s["beat"], size)
                if s["done"]:
                    return n
                want = next((a for a in s["acts"] if a["expected"]), None)
                for _ in range(40 if not want else 0):  # an animation may be running
                    pg.wait_for_timeout(100)
                    want = next((a for a in pg.evaluate(STATE)["acts"] if a["expected"]), None)
                    if want:
                        break
                if not want:
                    msgs.append(f"{size[0]}px {s['beat']}: stuck, no tap moves on")
                    return n
                tap(pg, want, clicks)
                pg.wait_for_timeout(wait)
            msgs.append(f"{size[0]}px: not finished after 120 taps")

        def tap(pg, a, clicks=1):
            # scroll first: on a phone the button can be below the fold
            pg.evaluate("y=>scrollBy(0,y-innerHeight/2)", a["y"])
            now = next((x for x in pg.evaluate(STATE)["acts"] if x["label"] == a["label"] and x["expected"] == a["expected"]), a)
            pg.mouse.click(now["x"], now["y"], click_count=clicks)

        cues, wait = set(), 0 if shell else 150
        for size in SIZES:
            pg = open_page(size)
            to_end(pg, size, wait)
            pg.wait_for_timeout(100)
            sent = [m for m in pg.evaluate("SENT") if isinstance(m, dict)]
            ends = [m for m in sent if m.get("type") == "goji-module-finished"]
            if len(ends) != 1 or ends[0].get("id") != L["module_id"]:
                msgs.append(f"{size[0]}px: finished message sent {len(ends)} times, or with another id")
            if shell:
                cues |= set(pg.evaluate("__goji.cuesUsed()"))
            pg.close()
        if shell:  # a child who double-clicks everything still gets there
            pg = open_page(SIZES[0])
            to_end(pg, SIZES[0], 0, 2)
            pg.close()
        # A child taps anything. No order of taps may break the lesson, trap the child or skip a beat.
        for seed in range(12 if shell else 1):
            rnd, pg = random.Random(seed), open_page(SIZES[0])
            here, taps = None, 0
            for _ in range(400):
                s = pg.evaluate(STATE)
                if s["done"]:
                    break
                # wander for a while in every beat, then take the tap that moves on
                here, taps = s["beat"], taps + 1 if s["beat"] == here else 0
                other = [a for a in s["acts"] if not a["expected"]]
                want = [a for a in s["acts"] if a["expected"]]
                pick = other if other and (taps < 15 or not want) and rnd.random() < .8 else want or other
                if pick:
                    tap(pg, rnd.choice(pick))
                pg.wait_for_timeout(wait)
                look(pg, s["beat"], SIZES[0])
            to_end(pg, SIZES[0], wait)
            beats = [m["beat"] for m in pg.evaluate("SENT") if isinstance(m, dict) and m.get("type") == "goji-module-beat"]
            if beats[:pg.evaluate("__goji.state().beats")] != list(range(pg.evaluate("__goji.state().beats"))):
                msgs.append(f"beats came out of order: {beats}")
            if shell:
                cues |= set(pg.evaluate("__goji.cuesUsed()"))
                unused = set(pg.evaluate("__goji.cues()")) - cues
            pg.close()
        if shell and unused:
            msgs.append(f"lines no child can reach: {sorted(unused)}")
        # The way the Goji runs it: a sandboxed frame with no origin, motion turned off by the player.
        pg = b.new_page(viewport={"width": 1280, "height": 720})
        pg.on("pageerror", lambda e: msgs.append(f"in a sandbox: {e}"))
        pg.set_content("<body style='margin:0'><script>window.SENT=[];addEventListener('message',e=>SENT.push(e.data.type))</script>"
                       "<iframe sandbox='allow-scripts' style='border:0;width:1280px;height:720px'></iframe>")
        pg.evaluate("h=>{const f=document.querySelector('iframe');f.onload=()=>f.contentWindow.postMessage({type:'player.config',reduced_motion:true},'*');f.srcdoc=h}", read(d, "index.html"))
        pg.wait_for_timeout(800)
        fr = pg.frames[1]
        for _ in range(120):
            s = fr.evaluate(STATE)
            if s["done"]:
                break
            want = next((a for a in s["acts"] if a["expected"]), None)
            if want:
                fr.evaluate("y=>scrollBy(0,y-innerHeight/2)", want["y"])
                want = next((a for a in fr.evaluate(STATE)["acts"] if a["expected"]), want)
                pg.mouse.click(want["x"], want["y"])
            pg.wait_for_timeout(wait or 20)
        pg.wait_for_timeout(100)
        sent = pg.evaluate("SENT")
        for t in (["lesson.ready"] if shell else []) + ["goji-module-finished"]:
            if sent.count(t) != 1:
                msgs.append(f"in a sandbox: {t} arrived {sent.count(t)} times")
        if shell and not fr.evaluate("document.documentElement.classList.contains('still')"):
            msgs.append("player.config reduced_motion was ignored")
        b.close()
    return list(dict.fromkeys(msgs))
