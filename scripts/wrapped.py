#!/usr/bin/env python3
"""Claude Wrapped: a pixel-art, Spotify-2026-flavored year in review for Claude.

Reads your local Claude Code data (~/.claude) and, optionally, a claude.ai data
export, then writes:
  wrapped.json              numbers and labels only (no prompts, no paths, no names)
  claude-wrapped-<year>.html   a self-contained animated player (open it in Chrome)

Python 3.8+, standard library only. Nothing leaves your machine.

  python3 wrapped.py                         # Claude Code data, current year
  python3 wrapped.py --export ~/Downloads/data-2026-12-07.zip
  python3 wrapped.py --year 2026 --strict    # drop every text-derived slide
  python3 wrapped.py --demo                  # fake data, to preview the look
"""
import argparse, base64, collections, datetime as dt, glob, hashlib, io, json, math, os, re, statistics, sys, zipfile, zlib

ALLOW_B64 = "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"

STOP = set("""a an the and or but if then so of to in on at by for with from up down out over under again further
once here there when where why how all any both each few more most other some such no nor not only own same than too very
s t can will just don should now i me my myself we our ours you your yours he him his she her it its they them their what
which who whom this that these those am is are was were be been being have has had having do does did doing would could
ought i'm you're he's she's it's we're they're i've you've we've they've i'd you'd he'd she'd we'd they'd i'll you'll
he'll she'll we'll they'll isn't aren't wasn't weren't hasn't haven't hadn't doesn't don't didn't won't wouldn't shan't
shouldn't can't cannot couldn't mustn't let's that's who's what's here's there's when's where's why's how's as into
through during before after above below between about against also just like get got im ok okay yes yeah""".split())

SWEARS = re.compile(r"\b(fuck\w*|shit\w*|wtf|wth|ffs|damn\w*|crap|bullshit|bloody|goddamn|stfu|omfg)\b")
SLANG = re.compile(r"\b(lol|lmao|lmfao|bro|bruh|rn|ngl|tbh|idk|pls|plz|ur|u|fr|lowkey|highkey|ong|deadass|yall|y'all|gonna|wanna|tryna|sus|cap|vibe|vibes|dude|fam|bestie)\b")
POLITE = re.compile(r"\b(please|pls|plz)\b")
THANKS = re.compile(r"\b(thanks|thank you|thank u|thx|ty|cheers|much appreciated)\b")
FORMAL = re.compile(r"(\bkind regards\b|\bbest regards\b|\bwould you (?:kindly|be able)\b|\bcould you please\b|\bi would like\b|\bdear\b|\bgood (?:morning|afternoon|evening)\b|\bhello claude\b|\bhi claude\b|\bmuch obliged\b|\bif you would\b)")
YES = {"continue", "go", "go on", "keep going", "proceed", "yes", "y", "yep", "yeah", "yup", "ok", "okay", "k", "kk", "do it",
       "sure", "next", "go ahead", "carry on", "resume", "sounds good", "perfect", "great", "nice", "cool", "approved", "lgtm",
       "yes please", "ok go", "ok continue", "yes continue", "continue please", "please continue", "go for it", "ship it", "send it"}
CLAUDE_PHRASES = [
    ("You're absolutely right!", re.compile(r"\byou(?:'|’)re (?:absolutely|totally|completely) right|\byou are (?:absolutely|totally|completely) right", re.I)),
    ("Perfect!", re.compile(r"(?:^|\n)\s*perfect[!.]", re.I)),
    ("Great question!", re.compile(r"\bgreat question\b", re.I)),
    ("I apologize", re.compile(r"\bi apologi[sz]e\b|\bmy apologies\b", re.I)),
    ("Excellent!", re.compile(r"(?:^|\n)\s*excellent[!.]", re.I)),
    ("I see the issue", re.compile(r"\bi see the (?:issue|problem)\b", re.I)),
    ("Good catch!", re.compile(r"\bgood catch\b", re.I)),
    ("Let me fix that", re.compile(r"\blet me fix (?:that|this)\b", re.I)),
]
GENRES = collections.OrderedDict([
    ("debugging", r"\b(error|errors|bug|bugs|fix|fixed|broken|crash\w*|traceback|exception|failing|fails|failed|doesn'?t work|not working|issue|wrong|undefined|segfault|stack ?trace|debug\w*)\b"),
    ("building", r"\b(add|build|create|implement|feature|set ?up|scaffold|generate|make (?:a|an|me)|component|prototype|app)\b"),
    ("writing", r"\b(write|draft|email|essay|rewrite|paragraph|tone|proofread|cover letter|caption|summar\w*|blog|letter|abstract)\b"),
    ("research", r"\b(research|search|compare|sources?|papers?|literature|look up|latest|find out|review of)\b"),
    ("learning", r"\b(explain|why|how does|what does|understand|teach|eli5|difference between|meaning of|what is)\b"),
    ("data", r"\b(data|csv|plot|chart|graph|analy[sz]\w*|dataframe|signal|statistic\w*|regression|spreadsheet|excel|matlab)\b"),
    ("design", r"\b(design|ui|ux|css|layout|colou?rs?|font|style|animation|pixel|logo|figma)\b"),
    ("refactoring", r"\b(refactor\w*|clean ?up|simplify|rename|restructure|tidy|reorgani[sz]e)\b"),
    ("devops", r"\b(deploy\w*|docker|server|pipeline|git|commit|merge|branch|install|ssh|aws|ci|vercel|build fails?)\b"),
    ("planning", r"\b(plan|planning|strategy|schedule|roadmap|ideas?|brainstorm|should i|decide|pros and cons|itinerary)\b"),
])
GENRE_RX = {k: re.compile(v) for k, v in GENRES.items()}
BUILTIN_SLASH = set("clear compact resume model init review cost help config memory mcp login logout doctor status permissions agents bug add-dir exit context rewind usage plan export hooks ide vim terminal-setup upgrade release-notes pr-comments security-review statusline todos output-style bashes".split())
BASH_ALLOW = set("git npm npx node python python3 pip pip3 ls cat grep rg find cd mkdir rm cp mv curl wget docker make cargo go pytest uv uvx bun yarn pnpm echo sed awk chmod ssh gh brew open kill ps head tail wc ffmpeg jq tsc eslint prettier matlab arduino-cli pio touch diff sort xargs tar unzip zip which env export source conda java javac gcc g++ clang cmake swift ruby rails deno ruff black mypy kubectl terraform aws gcloud sqlite3 psql vercel".split())
LANGS = {"py": "Python", "ts": "TypeScript", "tsx": "TypeScript", "js": "JavaScript", "jsx": "JavaScript", "mjs": "JavaScript",
         "cpp": "C++", "cc": "C++", "hpp": "C++", "h": "C/C++", "c": "C", "ino": "Arduino", "m": "MATLAB", "md": "Markdown",
         "html": "HTML", "css": "CSS", "scss": "CSS", "json": "JSON", "rs": "Rust", "go": "Go", "java": "Java", "swift": "Swift",
         "kt": "Kotlin", "rb": "Ruby", "sh": "Shell", "bash": "Shell", "zsh": "Shell", "yml": "YAML", "yaml": "YAML",
         "ipynb": "Notebooks", "sql": "SQL", "tex": "LaTeX", "vue": "Vue", "svelte": "Svelte", "php": "PHP", "cs": "C#",
         "toml": "TOML", "txt": "Text", "csv": "CSV", "r": "R", "lua": "Lua", "dart": "Dart", "zig": "Zig"}
TOOL_CODE = {"Bash": "BSH", "Edit": "EDT", "MultiEdit": "EDT", "Read": "RED", "Grep": "GRP", "Glob": "GLB", "Write": "WRT",
             "Task": "AGT", "Agent": "AGT", "WebSearch": "WEB", "WebFetch": "WEB", "TodoWrite": "TDO", "NotebookEdit": "NBK", "MCP": "MCP"}
GENRE_CODE = {"debugging": "DBG", "building": "BLD", "writing": "WRT", "research": "RSC", "learning": "LRN", "data": "DAT",
              "design": "DSN", "refactoring": "RFC", "devops": "OPS", "planning": "PLN"}
STATUS_CODE = {"married": "MAR", "long_distance": "LDR", "love_triangle": "TRI", "open_relationship": "OPN", "situationship": "SIT", "talking_stage": "TLK"}

# USD per million tokens: (input, 5m cache write, 1h cache write, cache read, output). Source: platform.claude.com/docs/en/about-claude/pricing (Dec 2026)
PRICES = {
    "Fable 5.2": (8, 10, 16, .2, 40), "Mythos 5.2": (8, 10, 16, .2, 40), "Fable 5.1": (10, 12.5, 20, .25, 50), "Mythos 5.1": (10, 12.5, 20, .25, 50),
    "Fable 5": (10, 12.5, 20, 1, 50), "Mythos 5": (10, 12.5, 20, 1, 50), "Opus 5.5": (4, 5, 8, .2, 20), "Opus 5": (5, 6.25, 10, .5, 25),
    "Opus 4.8": (5, 6.25, 10, .5, 25), "Opus 4.7": (5, 6.25, 10, .5, 25), "Opus 4.6": (5, 6.25, 10, .5, 25), "Opus 4.5": (5, 6.25, 10, .5, 25),
    "Opus 4.1": (15, 18.75, 30, 1.5, 75), "Opus 4": (15, 18.75, 30, 1.5, 75), "Sonnet 5.5": (2, 2.5, 4, .1, 10), "Sonnet 5": (2, 2.5, 4, .2, 10),
    "Sonnet 4.6": (3, 3.75, 6, .3, 15), "Sonnet 4.5": (3, 3.75, 6, .3, 15), "Sonnet 4": (3, 3.75, 6, .3, 15), "Haiku 5.5": (.1, .125, .2, .01, .5),
    "Haiku 4.5": (1, 1.25, 2, .1, 5),
}
FAMILY_DEFAULT = {"Fable": "Fable 5.2", "Mythos": "Mythos 5.2", "Opus": "Opus 5.5", "Sonnet": "Sonnet 5.5", "Haiku": "Haiku 5.5"}
# Anthropic's published Claude Code numbers (code.claude.com/docs/en/costs): ~$13 average per developer per active day,
# under $30 per active day for 90% of users. A log-normal through those two points (sigma at its max, 1.28) gives mu = 1.746.
SPEND_MU, SPEND_SIGMA = 1.746, 1.28


def price_for(name):
    if not name:
        return PRICES["Sonnet 5.5"]
    if name in PRICES:
        return PRICES[name]
    return PRICES[FAMILY_DEFAULT.get(name.split()[0], "Sonnet 5.5")]


def scrub_text(t, limit=180):
    t = re.sub(r"```.*?```", " [code] ", t or "", flags=re.S)
    t = re.sub(r"\[(?:Pasted text|Pasted image|Image)[^\]]*\]", " [pasted] ", t)
    t = re.sub(r"https?://\S+", "[link]", t)
    t = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[email]", t)
    t = re.sub(r"(?:~|\.{1,2})?/(?:[\w.-]+/)+[\w.-]*", "[path]", t)
    t = re.sub(r"\b\d{6,}\b", "[number]", t)
    t = re.sub(r"<[^>]{1,80}>", " ", t)
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) > limit:
        t = t[:limit].rsplit(" ", 1)[0] + "..."
    return t


WORD = re.compile(r"[A-Za-z0-9][A-Za-z0-9'’]*")
TOK = re.compile(r"[a-z]+(?:'[a-z]+)?")


def load_allow():
    try:
        return set(zlib.decompress(base64.b64decode(ALLOW_B64)).decode().split("\n"))
    except Exception:
        return set()


def to_local(ts, tz):
    if ts is None:
        return None
    try:
        if isinstance(ts, (int, float)):
            d = dt.datetime.fromtimestamp(ts / 1000 if ts > 1e11 else ts, dt.timezone.utc)
        else:
            s = str(ts).replace("Z", "+00:00")
            d = dt.datetime.fromisoformat(s)
            if d.tzinfo is None:
                d = d.replace(tzinfo=dt.timezone.utc)
        return d.astimezone(tz)
    except Exception:
        return None


def clean_prompt(text):
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"\[(?:Pasted text|Image|Pasted image)[^\]]*\]", " ", text)
    text = re.sub(r"<[^>]{1,80}>", " ", text)
    text = re.sub(r"https?://\S+", " ", text)
    text = re.sub(r"(?:~|\.{0,2})?/[\w./-]+", " ", text)
    return text


def split_ident(s):
    out = set()
    for part in re.split(r"[^A-Za-z0-9]+", s or ""):
        if not part:
            continue
        for w in re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?![a-z])|\d+", part):
            if len(w) >= 3:
                out.add(w.lower())
        if len(part) >= 3:
            out.add(part.lower())
    return out


def text_of(content):
    """Return (text, n_images, is_tool_result) for a message content field."""
    if isinstance(content, str):
        return content, 0, False
    if not isinstance(content, list):
        return "", 0, False
    parts, imgs, tool_res = [], 0, False
    for c in content:
        if not isinstance(c, dict):
            continue
        t = c.get("type")
        if t == "text":
            parts.append(c.get("text") or "")
        elif t == "image":
            imgs += 1
        elif t == "tool_result":
            tool_res = True
    return "\n".join(parts), imgs, tool_res


def pretty_model(m):
    m = (m or "").lower()
    if not m or "synthetic" in m:
        return None
    fam = re.search(r"(opus|sonnet|haiku|fable|mythos)", m)
    if not fam:
        return None
    name = fam.group(1).title()
    v = re.search(fam.group(1) + r"-(\d+)(?:[-.](\d))?(?!\d)", m)
    if not v:
        v = re.search(r"claude-(\d)(?:[-.](\d))?-", m)
    ver = ""
    if v:
        ver = v.group(1) + ("." + v.group(2) if v.group(2) else "")
    return (name + " " + ver).strip()


class Collector:
    def __init__(self, year, tz):
        self.year, self.tz = year, tz
        self.prompts = []            # (datetime, text, source, session_key, project_key)
        self.slash = collections.Counter()
        self.assistant_text = []     # list of str
        self.tools = collections.Counter()
        self.models = collections.Counter()
        self.tok_in = self.tok_out = self.tok_cache = 0
        self.lines_written = 0
        self.files = set()
        self.langs = collections.Counter()
        self.bash = collections.Counter()
        self.rmrf = 0
        self.interrupts = 0
        self.rejects = 0
        self.images = 0
        self.subagents = 0
        self.web = 0
        self.deny = set()
        self.projects = set()
        self.code_sessions = set()
        self.chat_convs = 0
        self.tx_window = [None, None]
        self.hist_window = [None, None]
        self.chat_window = [None, None]
        self.seen_uuid = set()
        self.seen_msg = set()
        self.cost = 0.0
        self.tx_days = set()
        self.surface = collections.Counter()

    def in_year(self, d):
        return d is not None and d.year == self.year

    @staticmethod
    def widen(win, d):
        if win[0] is None or d < win[0]:
            win[0] = d
        if win[1] is None or d > win[1]:
            win[1] = d

    # ---------- Claude Code ----------
    def read_history(self, path):
        if not os.path.isfile(path):
            return 0
        n = 0
        with open(path, encoding="utf-8", errors="ignore") as f:
            for line in f:
                try:
                    e = json.loads(line)
                except Exception:
                    continue
                d = to_local(e.get("timestamp"), self.tz)
                txt = e.get("display") or ""
                proj = e.get("project") or ""
                self.deny |= split_ident(proj)
                if not self.in_year(d):
                    continue
                pc = e.get("pastedContents") or {}
                if isinstance(pc, dict):
                    for v in pc.values():
                        if isinstance(v, dict) and v.get("type") == "image":
                            self.images += 1
                s = txt.strip()
                if s.startswith("/"):
                    name = s[1:].split()[0].lower() if len(s) > 1 else ""
                    self.slash[name if name in BUILTIN_SLASH else "custom"] += 1
                    continue
                if not s:
                    continue
                self.widen(self.hist_window, d)
                self.projects.add(proj)
                sid = e.get("sessionId")
                self.prompts.append((d, txt, "code", sid, proj))
                n += 1
        return n

    def read_transcripts(self, root):
        files = glob.glob(os.path.join(root, "**", "*.jsonl"), recursive=True)
        tx_prompts = []
        for fp in files:
            try:
                fh = open(fp, encoding="utf-8", errors="ignore")
            except Exception:
                continue
            with fh:
                for line in fh:
                    try:
                        e = json.loads(line)
                    except Exception:
                        continue
                    if not isinstance(e, dict):
                        continue
                    u = e.get("uuid")
                    if u:
                        if u in self.seen_uuid:
                            continue
                        self.seen_uuid.add(u)
                    cwd = e.get("cwd")
                    if cwd:
                        self.deny |= split_ident(cwd)
                    if e.get("gitBranch"):
                        self.deny |= split_ident(e.get("gitBranch"))
                    d = to_local(e.get("timestamp"), self.tz)
                    if not self.in_year(d):
                        continue
                    typ = e.get("type")
                    msg = e.get("message") or {}
                    if typ == "user":
                        content = msg.get("content")
                        text, imgs, is_tool = text_of(content)
                        self.images += imgs
                        if isinstance(content, list):
                            for c in content:
                                if isinstance(c, dict) and c.get("type") == "tool_result":
                                    rc = c.get("content")
                                    rt = rc if isinstance(rc, str) else text_of(rc)[0]
                                    if "doesn't want to proceed" in (rt or "") or "user rejected" in (rt or "").lower():
                                        self.rejects += 1
                        if "[Request interrupted by user" in text:
                            self.interrupts += 1
                            continue
                        if is_tool or e.get("isMeta") or e.get("isSidechain") or e.get("isCompactSummary"):
                            continue
                        st = text.strip()
                        m = re.search(r"<command-name>/?([\w-]+)</command-name>", st)
                        if m:
                            tx_prompts.append(("slash", d, m.group(1).lower(), e.get("sessionId"), cwd))
                            continue
                        if not st or st.startswith("<local-command") or st.startswith("Caveat:") or st.startswith("<system-reminder") or st.startswith("This session is being continued"):
                            continue
                        tx_prompts.append(("prompt", d, text, e.get("sessionId"), cwd))
                        self.widen(self.tx_window, d)
                        if e.get("sessionId"):
                            self.code_sessions.add(e.get("sessionId"))
                    elif typ == "assistant":
                        self.widen(self.tx_window, d)
                        mid = msg.get("id")
                        model = pretty_model(msg.get("model"))
                        usage = msg.get("usage") or {}
                        key = (mid, e.get("requestId"))
                        if mid and key not in self.seen_msg:
                            self.seen_msg.add(key)
                            if model:
                                self.models[model] += 1
                            ti, cr, to = int(usage.get("input_tokens") or 0), int(usage.get("cache_read_input_tokens") or 0), int(usage.get("output_tokens") or 0)
                            cc = usage.get("cache_creation") or {}
                            c5, c1 = int(cc.get("ephemeral_5m_input_tokens") or 0), int(cc.get("ephemeral_1h_input_tokens") or 0)
                            if not (c5 or c1):
                                c5 = int(usage.get("cache_creation_input_tokens") or 0)
                            self.tok_in += ti + c5 + c1
                            self.tok_cache += cr
                            self.tok_out += to
                            pr = price_for(model)
                            if model == "Haiku 5.5" and ti + cr + c5 + c1 > 100000:
                                pr = (.5, .625, 1, .05, 2.5)
                            self.cost += (ti * pr[0] + c5 * pr[1] + c1 * pr[2] + cr * pr[3] + to * pr[4]) / 1e6
                            self.tx_days.add(d.date())
                        elif not mid and model:
                            self.models[model] += 1
                        for c in msg.get("content") or []:
                            if not isinstance(c, dict):
                                continue
                            if c.get("type") == "text":
                                self.assistant_text.append(c.get("text") or "")
                            elif c.get("type") == "tool_use":
                                self.tool_use(c.get("name") or "", c.get("input") or {})
        # merge transcript prompts with history prompts (history is canonical when it overlaps)
        have = collections.defaultdict(list)
        for d, t, src, sid, proj in self.prompts:
            have[t.strip()[:60]].append(d)
        for kind, d, t, sid, cwd in tx_prompts:
            if kind == "slash":
                if self.hist_window[0] is None or not (self.hist_window[0] <= d <= self.hist_window[1]):
                    self.slash[t if t in BUILTIN_SLASH else "custom"] += 1
                continue
            k = t.strip()[:60]
            if any(abs((d - x).total_seconds()) < 120 for x in have.get(k, [])):
                continue
            self.prompts.append((d, t, "code", sid, cwd or ""))
            self.projects.add(cwd or "")
        return len(files)

    def tool_use(self, name, inp):
        if name.startswith("mcp__"):
            name = "MCP"
        if name == "Agent":
            name = "Task"
        self.tools[name] += 1
        if name == "Task":
            self.subagents += 1
        if name in ("WebSearch", "WebFetch"):
            self.web += 1
        fp = inp.get("file_path") or inp.get("notebook_path")
        if fp:
            self.files.add(fp)
            self.deny |= split_ident(fp)
        if name in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
            if fp:
                ext = os.path.splitext(fp)[1].lstrip(".").lower()
                if ext:
                    self.langs[LANGS.get(ext, ext.upper()[:6])] += 1
            if name == "Edit":
                self.lines_written += (inp.get("new_string") or "").count("\n") + 1
            elif name == "Write":
                self.lines_written += (inp.get("content") or "").count("\n") + 1
            elif name == "MultiEdit":
                for ed in inp.get("edits") or []:
                    self.lines_written += (ed.get("new_string") or "").count("\n") + 1
            elif name == "NotebookEdit":
                self.lines_written += (inp.get("new_source") or "").count("\n") + 1
        if name == "Bash":
            cmd = inp.get("command") or ""
            if re.search(r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f|\brm\s+-[a-zA-Z]*f[a-zA-Z]*r", cmd):
                self.rmrf += 1
            for seg in re.split(r"&&|\|\||;|\|", cmd):
                toks = seg.strip().split()
                while toks and (re.match(r"^\w+=", toks[0]) or toks[0] in ("sudo", "time", "nohup", "env")):
                    toks = toks[1:]
                if toks:
                    c = os.path.basename(toks[0])
                    if c in BASH_ALLOW and c != "cd":
                        self.bash[c] += 1
                        break

    # ---------- claude.ai export ----------
    def read_export(self, path):
        data = None
        try:
            if path.lower().endswith(".zip"):
                with zipfile.ZipFile(path) as z:
                    names = [n for n in z.namelist() if n.endswith("conversations.json")]
                    if names:
                        data = json.loads(z.read(names[0]).decode("utf-8", "ignore"))
            elif os.path.isdir(path):
                p = os.path.join(path, "conversations.json")
                data = json.load(open(p, encoding="utf-8"))
            else:
                data = json.load(open(path, encoding="utf-8"))
        except Exception as ex:
            print("  ! could not read export %s: %s" % (path, ex), file=sys.stderr)
            return 0
        if not isinstance(data, list):
            return 0
        n = 0
        for conv in data:
            if not isinstance(conv, dict):
                continue
            name = conv.get("name") or ""
            for w in split_ident(name):
                pass  # titles are only used through the capitalization check below
            msgs = conv.get("chat_messages") or []
            cd = to_local(conv.get("created_at"), self.tz)
            counted = False
            for m in msgs:
                d = to_local(m.get("created_at"), self.tz) or cd
                if not self.in_year(d):
                    continue
                text = m.get("text") or ""
                if not text and isinstance(m.get("content"), list):
                    text = text_of(m.get("content"))[0]
                for f in (m.get("attachments") or []) + (m.get("files") or []):
                    fn = (f.get("file_name") or "").lower() if isinstance(f, dict) else ""
                    if fn.endswith((".png", ".jpg", ".jpeg", ".webp", ".gif", ".heic")) or (isinstance(f, dict) and f.get("file_kind") == "image"):
                        self.images += 1
                if m.get("sender") == "human":
                    if not text.strip():
                        continue
                    self.prompts.append((d, text, "chat", conv.get("uuid"), "chat"))
                    self.widen(self.chat_window, d)
                    n += 1
                    if not counted:
                        self.chat_convs += 1
                        counted = True
                elif m.get("sender") == "assistant":
                    self.assistant_text.append(text)
            mdl = pretty_model(conv.get("model") or "")
            if mdl and counted:
                self.models[mdl] += 1
        return n


def compute(col, strict=False, real_age=None, show_first=True):
    year, tz = col.year, col.tz
    allow = load_allow()
    P = sorted(col.prompts, key=lambda x: x[0])
    if not P:
        return None
    N = len(P)
    days = sorted({p[0].date() for p in P})
    per_month = [0] * 12
    per_hour = [0] * 24
    per_wd = [0] * 7
    per_day = collections.Counter()
    for d, *_ in P:
        per_month[d.month - 1] += 1
        per_hour[d.hour] += 1
        per_wd[d.weekday()] += 1
        per_day[d.date()] += 1
    # streak
    best = cur = 1
    for a, b in zip(days, days[1:]):
        cur = cur + 1 if (b - a).days == 1 else 1
        best = max(best, cur)
    # sessions: explicit ids, else bursts per project with 30 min gaps
    sessions = set()
    last = {}
    burst_sizes = collections.Counter()
    for d, t, src, sid, proj in P:
        if sid:
            key = (src, sid)
        else:
            lp = last.get((src, proj))
            if lp and (d - lp[0]).total_seconds() < 1800:
                key = lp[1]
            else:
                key = (src, proj, d.isoformat())
            last[(src, proj)] = (d, key)
        sessions.add(key)
        burst_sizes[key] += 1
    sizes = sorted(burst_sizes.values())
    median_session = statistics.median(sizes) if sizes else 0
    # active hours
    secs = 0
    for a, b in zip(P, P[1:]):
        gap = (b[0] - a[0]).total_seconds()
        secs += gap if 0 <= gap <= 1200 else 180
    hours = round(secs / 3600)
    # text features
    words_in = 0
    please = thanks = formal = slang = swears = caps = lower = questions = yes = cont = 0
    longest = 0
    genre = collections.Counter()
    capital_seen = collections.Counter()
    lower_seen = collections.Counter()
    ngram = collections.Counter()
    ngram_days = collections.defaultdict(set)
    ngram_first = {}
    for d, text, src, sid, proj in P:
        ct = clean_prompt(text)
        low = ct.lower()
        ws = WORD.findall(ct)
        nw = len(ws)
        words_in += nw
        longest = max(longest, nw)
        please += len(POLITE.findall(low))
        thanks += len(THANKS.findall(low))
        formal += len(FORMAL.findall(low))
        slang += len(SLANG.findall(low))
        swears += len(SWEARS.findall(low))
        letters = [c for c in ct if c.isalpha()]
        if len(letters) >= 8 and sum(c.isupper() for c in letters) / len(letters) > 0.8:
            caps += 1
        if nw >= 3 and not any(c.isupper() for c in letters):
            lower += 1
        if "?" in ct:
            questions += 1
        s = re.sub(r"[^a-z' ]", "", low).strip()
        if s in YES:
            yes += 1
        if s.startswith("continue"):
            cont += 1
        hits = [g for g, rx in GENRE_RX.items() if rx.search(low)]
        for g in hits:
            genre[g] += 1.0 / len(hits)
        # capitalization evidence for proper nouns (skip sentence starts)
        for m in re.finditer(r"(?<![.!?]\s)(?<!^)\b([A-Za-z][a-z']+)\b", ct):
            w = m.group(1)
            (capital_seen if w[0].isupper() else lower_seen)[w.lower()] += 1
        toks = TOK.findall(low)
        seen = set()
        for n in (2, 3):
            for i in range(len(toks) - n + 1):
                g = tuple(toks[i:i + n])
                if g in seen:
                    continue
                seen.add(g)
                ngram[g] += 1
                ngram_days[g].add(d.date())
                if g not in ngram_first:
                    ngram_first[g] = d
    proper = {w for w in capital_seen if capital_seen[w] >= 2 and capital_seen[w] >= 0.4 * (capital_seen[w] + lower_seen[w])}
    deny = col.deny | proper

    def safe_tok(w):
        return w in allow and w not in deny and len(w) <= 12

    catch = []
    if not strict and allow:
        cands = []
        for g, c in ngram.items():
            if c < 5 or len(ngram_days[g]) < 3:
                continue
            if not all(safe_tok(w) for w in g):
                continue
            if all(w in STOP for w in g):
                continue
            if len(g) == 3 and (g[0] in STOP and g[2] in STOP):
                continue
            if g[-1] in ("the", "a", "an", "to", "of", "and", "or", "for", "with", "in", "on", "my", "your", "is", "that", "this", "it"):
                continue
            score = c * (1.5 if len(g) == 3 else 1.0)
            cands.append((score, c, g))
        cands.sort(reverse=True)
        chosen = []
        for score, c, g in cands:
            ph = " ".join(g)
            if any(ph in x[0] or x[0] in ph for x in chosen):
                continue
            chosen.append((ph, c, ngram_first[g]))
            if len(chosen) == 3:
                break
        catch = [{"p": ph, "n": c, "first": f.strftime("%b %-d") if os.name != "nt" else f.strftime("%b %d")} for ph, c, f in chosen]

    # first prompt
    d0, t0 = P[0][0], P[0][1]
    first_text = scrub_text(t0) if (show_first and not strict) else ""
    # Claude's phrases
    cph = []
    for label, rx in CLAUDE_PHRASES:
        n = sum(len(rx.findall(t)) for t in col.assistant_text)
        if n:
            cph.append({"p": label, "n": n})
    cph.sort(key=lambda x: -x["n"])
    words_out = sum(len(WORD.findall(t)) for t in col.assistant_text)

    # genres
    gtot = sum(genre.values()) or 1
    genres = [{"name": g, "pct": round(100 * v / gtot)} for g, v in genre.most_common(5)]

    # prompting age
    rate = lambda x: x / max(1, N)
    avg_len = words_in / max(1, N)
    age = 31
    age += 70 * min(0.6, rate(please + thanks))
    age += 120 * min(0.25, rate(formal))
    age -= 60 * min(0.5, rate(slang))
    age -= 12 * rate(lower)
    age -= 40 * min(0.3, rate(swears))
    age += 6 * max(-1, min(2, (avg_len - 18) / 18))
    age = int(max(11, min(89, round(age))))
    reasons = sorted([
        {"k": "please", "n": please, "w": rate(please) * 70},
        {"k": "thanks", "n": thanks, "w": rate(thanks) * 70},
        {"k": "formal", "n": formal, "w": rate(formal) * 120},
        {"k": "slang", "n": slang, "w": rate(slang) * 60},
        {"k": "lowercase", "n": lower, "w": rate(lower) * 12},
        {"k": "swears", "n": swears, "w": rate(swears) * 40},
    ], key=lambda r: -r["w"])
    reasons = [{"k": r["k"], "n": r["n"]} for r in reasons if r["n"] > 0][:3]

    # surfaces / models
    code_n = sum(1 for p in P if p[2] == "code")
    chat_n = N - code_n
    models = [{"name": m, "n": c, "pct": round(100 * c / max(1, sum(col.models.values())))} for m, c in col.models.most_common(4)]
    active_span = (days[-1] - days[0]).days + 1
    active_ratio = len(days) / max(1, active_span)
    if len(days) < 21:
        status = "talking_stage"
    elif active_ratio >= 0.6:
        status = "married"
    elif min(code_n, chat_n) >= 0.3 * N or (len(models) >= 2 and models[1]["pct"] >= 30):
        status = "love_triangle"
    elif len([p for p in col.projects if p and p != "chat"]) >= 12:
        status = "open_relationship"
    elif median_session <= 4:
        status = "situationship"
    else:
        status = "long_distance"
    if min(code_n, chat_n) >= 0.3 * N:
        tri = ["Claude Code", "the Claude app", round(100 * code_n / N)]
    elif len(models) >= 2:
        tri = [models[0]["name"], models[1]["name"], models[0]["pct"]]
    else:
        tri = None

    peak = max(range(24), key=lambda h: per_hour[h])
    night = round(100 * sum(per_hour[0:5]) / N)
    morning = round(100 * sum(per_hour[5:9]) / N)
    weekend = round(100 * (per_wd[5] + per_wd[6]) / N)
    busiest = per_day.most_common(1)[0]
    tools = [{"name": k, "n": v} for k, v in col.tools.most_common(6)]
    top_tool = tools[0]["name"] if tools else None
    top_genre = genres[0]["name"] if genres else "building"

    sup = []
    def cand(key, value, score, label):
        if score >= 1:
            sup.append({"key": key, "v": label, "s": round(score, 2)})
    cand("night_owl", night, night / 10, "%d%% of prompts after midnight" % night)
    cand("early_bird", morning, morning / 15, "%d%% of prompts before 9 AM" % morning)
    cand("weekend_warrior", weekend, weekend / 33, "%d%% of prompts on weekends" % weekend)
    cand("interrupter", col.interrupts, col.interrupts / 20, "cut Claude off %s times" % f"{col.interrupts:,}")
    cand("yes_man", yes, yes / 25, "replied 'ok/continue/yes' %s times" % f"{yes:,}")
    cand("novelist", longest, longest / 300, "one prompt was %s words" % f"{longest:,}")
    cand("polite", please + thanks, (please + thanks) / 40, "%s pleases and thank-yous" % f"{please + thanks:,}")
    cand("rage", caps + swears, (caps + swears) / 10, "%s all-caps or swear-y prompts" % f"{caps + swears:,}")
    cand("goblin", col.images, col.images / 25, "%s screenshots pasted" % f"{col.images:,}")
    cand("clear", col.slash.get("clear", 0), col.slash.get("clear", 0) / 20, "/clear'd %s times" % f"{col.slash.get('clear', 0):,}")
    cand("streak", best, best / 10, "%d-day streak" % best)
    cand("manager", col.subagents, col.subagents / 20, "%s subagents spawned" % f"{col.subagents:,}")
    cand("demolition", col.rmrf, col.rmrf / 5, "let Claude run rm -rf %d times" % col.rmrf)
    sup.sort(key=lambda x: -x["s"])
    sup = sup[:5]

    twin = {"code": "%02dH-%s-%s" % (peak, GENRE_CODE.get(top_genre, "GEN"), STATUS_CODE[status]), "hour": peak, "tool": top_tool, "genre": top_genre}

    spend = None
    if col.cost > 0 and col.tx_days:
        per_day = col.cost / len(col.tx_days)
        z = (math.log(max(per_day, .01)) - SPEND_MU) / SPEND_SIGMA
        top = 100 * (1 - .5 * (1 + math.erf(z / math.sqrt(2))))
        spend = {"usd": round(col.cost, 2), "days": len(col.tx_days), "per_day": round(per_day, 2), "top_pct": round(top, 2),
                 "basis": "vs Anthropic's published Claude Code averages: $13/active day mean, 90% under $30 (log-normal fit)"}
    twin_age = None
    ref_age = real_age or age
    for k in range(40):
        cand = 17 + int(hashlib.md5(("%s-%d-%d" % (peak, ref_age, k)).encode()).hexdigest(), 16) % 55
        if abs(cand - ref_age) >= 15:
            twin_age = cand
            break
    out = {
        "v": 1, "year": year, "generated": dt.date.today().isoformat(), "strict": bool(strict),
        "windows": {
            "prompts": [days[0].isoformat(), days[-1].isoformat()],
            "code_history": [col.hist_window[0].date().isoformat(), col.hist_window[1].date().isoformat()] if col.hist_window[0] else None,
            "code_transcripts": [col.tx_window[0].date().isoformat(), col.tx_window[1].date().isoformat()] if col.tx_window[0] else None,
            "chat": [col.chat_window[0].date().isoformat(), col.chat_window[1].date().isoformat()] if col.chat_window[0] else None,
        },
        "totals": {"prompts": N, "code_prompts": code_n, "chat_prompts": chat_n, "sessions": len(sessions), "days": len(days),
                   "hours": hours, "words_in": words_in, "words_out": words_out,
                   "projects": len([p for p in col.projects if p and p != "chat"]), "chats": col.chat_convs},
        "first": {"date": d0.date().isoformat(), "time": d0.strftime("%H:%M"), "text": first_text, "words": len(WORD.findall(clean_prompt(t0)))},
        "per_month": per_month, "per_hour": per_hour, "per_weekday": per_wd,
        "peak_hour": peak, "night_pct": night, "morning_pct": morning, "weekend_pct": weekend,
        "busiest_day": {"date": busiest[0].isoformat(), "prompts": busiest[1]},
        "streak": best,
        "status": {"key": status, "active_pct": round(100 * active_ratio), "median_session": median_session, "triangle": tri,
                   "projects": len([p for p in col.projects if p and p != "chat"])},
        "age": {"value": age, "reasons": reasons, "real": real_age},
        "genres": genres,
        "catchphrases": catch,
        "claude_phrases": cph[:4],
        "tools": tools,
        "models": models,
        "habits": {"interrupts": col.interrupts, "yes": yes, "continues": cont, "clears": col.slash.get("clear", 0),
                   "compacts": col.slash.get("compact", 0), "slash": sum(col.slash.values()), "rejects": col.rejects,
                   "images": col.images, "please": please, "thanks": thanks, "caps": caps, "swears": swears,
                   "questions": questions, "longest_prompt": longest, "rmrf": col.rmrf},
        "spend": spend,
        "code": {"lines": col.lines_written, "files": len(col.files), "tool_calls": sum(col.tools.values()),
                 "tokens_in": col.tok_in, "tokens_out": col.tok_out, "cache_read": col.tok_cache,
                 "subagents": col.subagents, "web": col.web,
                 "langs": [{"name": k, "n": v} for k, v in col.langs.most_common(5)],
                 "bash": [{"name": k, "n": v} for k, v in col.bash.most_common(5)]},
        "superlatives": sup,
        "twin": dict(twin, age=twin_age),
    }
    return out


def demo_data(year):
    """Plausible fake numbers so anyone can preview the player."""
    return {
        "v": 1, "year": year, "generated": dt.date.today().isoformat(), "strict": False, "demo": True,
        "windows": {"prompts": ["%d-01-02" % year, "%d-12-06" % year], "code_history": ["%d-01-02" % year, "%d-12-06" % year],
                    "code_transcripts": ["%d-01-02" % year, "%d-12-06" % year], "chat": ["%d-01-04" % year, "%d-12-06" % year]},
        "totals": {"prompts": 4815, "code_prompts": 3120, "chat_prompts": 1695, "sessions": 303, "days": 168, "hours": 612,
                   "words_in": 312402, "words_out": 4120551, "projects": 23, "chats": 410},
        "first": {"date": "%d-01-02" % year, "time": "01:12", "text": "can you help me make a pixel art cover for my reel but make it not look like a 2009 flash game", "words": 21},
        "per_month": [212, 260, 301, 288, 340, 377, 352, 410, 498, 612, 581, 384],
        "per_hour": [210, 120, 60, 22, 8, 5, 18, 40, 95, 170, 230, 240, 190, 210, 260, 280, 250, 220, 180, 230, 300, 360, 420, 344],
        "per_weekday": [760, 790, 740, 720, 650, 610, 545],
        "peak_hour": 22, "night_pct": 9, "morning_pct": 3, "weekend_pct": 24,
        "busiest_day": {"date": "%d-10-14" % year, "prompts": 212}, "streak": 23,
        "status": {"key": "married", "active_pct": 81, "median_session": 11, "triangle": ["Claude Code", "the Claude app", 65], "projects": 23},
        "age": {"value": 19, "reasons": [{"k": "lowercase", "n": 3904}, {"k": "slang", "n": 611}, {"k": "swears", "n": 142}], "real": 24},
        "genres": [{"name": "debugging", "pct": 34}, {"name": "building", "pct": 27}, {"name": "data", "pct": 16}, {"name": "writing", "pct": 13}, {"name": "learning", "pct": 10}],
        "catchphrases": [{"p": "help me", "n": 192, "first": "Jan 2"}, {"p": "make sure", "n": 109, "first": "Jan 9"}, {"p": "right now", "n": 94, "first": "Feb 1"}],
        "claude_phrases": [{"p": "You're absolutely right!", "n": 87}, {"p": "Perfect!", "n": 412}, {"p": "I see the issue", "n": 133}],
        "tools": [{"name": "Bash", "n": 4120}, {"name": "Edit", "n": 3311}, {"name": "Read", "n": 2904}, {"name": "Grep", "n": 1203}, {"name": "Write", "n": 640}, {"name": "Task", "n": 188}],
        "models": [{"name": "Opus 4.6", "n": 7211, "pct": 64}, {"name": "Sonnet 4.6", "n": 4011, "pct": 36}],
        "habits": {"interrupts": 212, "yes": 418, "continues": 341, "clears": 88, "compacts": 41, "slash": 220, "rejects": 64, "images": 233,
                   "please": 61, "thanks": 40, "caps": 31, "swears": 142, "questions": 1203, "longest_prompt": 1847, "rmrf": 12},
        "code": {"lines": 48210, "files": 1204, "tool_calls": 12366, "tokens_in": 51200000, "tokens_out": 6800000, "cache_read": 1210000000,
                 "subagents": 188, "web": 301, "langs": [{"name": "Python", "n": 1201}, {"name": "TypeScript", "n": 810}, {"name": "C++", "n": 402}],
                 "bash": [{"name": "git", "n": 1310}, {"name": "python3", "n": 902}, {"name": "npm", "n": 611}]},
        "superlatives": [{"key": "yes_man", "v": "replied 'ok/continue/yes' 418 times", "s": 16.7},
                         {"key": "novelist", "v": "one prompt was 1,847 words", "s": 6.2},
                         {"key": "rage", "v": "173 all-caps or swear-y prompts", "s": 17.3},
                         {"key": "goblin", "v": "233 screenshots pasted", "s": 9.3},
                         {"key": "interrupter", "v": "cut Claude off 212 times", "s": 10.6}],
        "twin": {"code": "22H-DBG-MAR", "hour": 22, "tool": "Bash", "genre": "debugging", "age": 47},
        "spend": {"usd": 4812.4, "days": 31, "per_day": 155.24, "top_pct": 0.53, "basis": "demo"},
    }


def find_template(explicit=None):
    here = os.path.dirname(os.path.abspath(__file__))
    for p in [explicit, os.path.join(here, "..", "assets", "player.html"), os.path.join(here, "player.html")]:
        if p and os.path.isfile(p):
            return p
    return None


def write_html(data, out_dir, template=None):
    tp = find_template(template)
    if not tp:
        print("  ! player.html template not found; wrote JSON only", file=sys.stderr)
        return None
    html = open(tp, encoding="utf-8").read()
    payload = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    html = html.replace("/*__WRAPPED_DATA__*/null", payload, 1)
    path = os.path.join(out_dir, "claude-wrapped-%d.html" % data["year"])
    open(path, "w", encoding="utf-8").write(html)
    return path


def main():
    ap = argparse.ArgumentParser(description="Claude Wrapped: pixel year-in-review")
    ap.add_argument("--year", type=int, default=dt.date.today().year)
    ap.add_argument("--claude-dir", default=os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"))
    ap.add_argument("--export", action="append", default=[], help="claude.ai export .zip, folder, or conversations.json (repeatable)")
    ap.add_argument("--no-code", action="store_true", help="ignore local Claude Code data")
    ap.add_argument("--strict", action="store_true", help="drop the catchphrase slide and first prompt (no text-derived content at all)")
    ap.add_argument("--age", type=int, default=None, help="your real age, so the prompting-age slide can show the gap")
    ap.add_argument("--hide-first", action="store_true", help="don't show the text of your first prompt of the year")
    ap.add_argument("--out", default=None, help="output folder (default ./claude-wrapped-<year>)")
    ap.add_argument("--template", default=None)
    ap.add_argument("--demo", action="store_true", help="write fake data to preview the player")
    ap.add_argument("--from-json", default=None, help="rebuild the HTML from an edited wrapped.json")
    a = ap.parse_args()
    out_dir = a.out or os.path.abspath("claude-wrapped-%d" % a.year)
    os.makedirs(out_dir, exist_ok=True)
    tz = dt.datetime.now().astimezone().tzinfo

    if a.from_json:
        data = json.load(open(a.from_json, encoding="utf-8"))
    elif a.demo:
        data = demo_data(a.year)
    else:
        col = Collector(a.year, tz)
        if not a.no_code:
            h = col.read_history(os.path.join(a.claude_dir, "history.jsonl"))
            nf = col.read_transcripts(os.path.join(a.claude_dir, "projects"))
            print("Claude Code: %d prompts in history.jsonl, %d transcript files" % (h, nf))
        for e in a.export:
            n = col.read_export(os.path.expanduser(e))
            print("claude.ai export: %d messages from %s" % (n, e))
        data = compute(col, strict=a.strict, real_age=a.age, show_first=not a.hide_first)
        if not data:
            print("No prompts found for %d. Check --claude-dir or pass --export." % a.year, file=sys.stderr)
            sys.exit(1)
    if a.age:
        data.setdefault("age", {})["real"] = a.age
    jp = os.path.join(out_dir, "wrapped.json")
    json.dump(data, open(jp, "w", encoding="utf-8"), indent=1)
    hp = write_html(data, out_dir, a.template)

    t = data["totals"]
    print("\n%d prompts · %d sessions · %d days · status: %s · twin code %s" % (
        t["prompts"], t["sessions"], t["days"], data["status"]["key"], data["twin"]["code"]))
    w = data.get("windows", {})
    if w.get("code_transcripts"):
        a0, a1 = w["code_transcripts"]
        span = (dt.date.fromisoformat(a1) - dt.date.fromisoformat(a0)).days
        if span < 100:
            print("Note: Claude Code transcripts only cover %s to %s (it deletes them after 30 days by default)." % (a0, a1))
            print("      Tool, token and model stats cover that window only. Raise cleanupPeriodDays in ~/.claude/settings.json for next year.")
    print("\nText-derived items (review before you post; edit wrapped.json then rerun with --from-json):")
    for c in data.get("catchphrases", []):
        print("  catchphrase: \"%s\" x%d" % (c["p"], c["n"]))
    if data.get("first", {}).get("text"):
        print("  first prompt (shown in full on the intro slide): \"%s\"" % data["first"]["text"])
    if data.get("spend"):
        sp = data["spend"]
        print("  token spend: ~$%s API-equivalent over %d Claude Code days, about top %s%% (estimate)" % (f"{sp['usd']:,.0f}", sp["days"], sp["top_pct"]))
    print("\nWrote %s" % jp)
    if hp:
        print("Wrote %s  (open in Chrome; press R to record an MP4)" % hp)


if __name__ == "__main__":
    main()
