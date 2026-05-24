import os
import sys
import json
import re
import io
import time
import base64
import requests
from urllib.parse import quote_plus, urlparse
from colorama import Fore, Back, Style, init

init(autoreset=True)

GPTUNNEL_API_KEY = "shds-xKBsmG38aqVbZM6X5s4nLwUcvnV"
GPTUNNEL_BASE_URL = "https://gptunnel.ru/v1/chat/completions"
MODEL_NAME = "gemini-3-flash"

USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
HEADERS = {"User-Agent": USER_AGENT}

SOCIAL_PLATFORMS = {
    "GitHub": "https://github.com/{}",
    "Twitter/X": "https://x.com/{}",
    "Instagram": "https://www.instagram.com/{}/",
    "Reddit": "https://www.reddit.com/user/{}",
    "TikTok": "https://www.tiktok.com/@{}",
    "YouTube": "https://www.youtube.com/@{}",
    "Telegram": "https://t.me/{}",
    "VK": "https://vk.com/{}",
    "Facebook": "https://www.facebook.com/{}",
    "Pinterest": "https://www.pinterest.com/{}/",
    "Medium": "https://medium.com/@{}",
    "GitLab": "https://gitlab.com/{}",
    "Steam": "https://steamcommunity.com/id/{}",
    "Twitch": "https://www.twitch.tv/{}",
    "Spotify": "https://open.spotify.com/user/{}",
    "DeviantArt": "https://www.deviantart.com/{}",
    "Flickr": "https://www.flickr.com/people/{}",
    "Keybase": "https://keybase.io/{}",
    "HackerNews": "https://news.ycombinator.com/user?id={}",
    "ProductHunt": "https://www.producthunt.com/@{}",
    "Behance": "https://www.behance.net/{}",
    "Dribbble": "https://dribbble.com/{}",
    "SoundCloud": "https://soundcloud.com/{}",
    "Vimeo": "https://vimeo.com/{}",
    "Quora": "https://www.quora.com/profile/{}",
}

DORK_TEMPLATES = [
    'site:linkedin.com "{q}"',
    'site:facebook.com "{q}"',
    'site:vk.com "{q}"',
    'site:twitter.com OR site:x.com "{q}"',
    'site:pastebin.com "{q}"',
    'site:github.com "{q}"',
    'intext:"{q}" filetype:pdf',
    'intext:"{q}" filetype:doc OR filetype:docx',
    'intext:"{q}" filetype:xls OR filetype:xlsx',
    'intext:"{q}" intext:"email" OR intext:"phone"',
    '"{q}" inurl:profile',
    '"{q}" inurl:resume OR inurl:cv',
    'intitle:"index of" "{q}"',
    '"{q}" "@gmail.com" OR "@yahoo.com" OR "@outlook.com"',
    '"{q}" intext:"password" OR intext:"login"',
]


def banner():
    art = r"""
 ██╗  ██╗██████╗  █████╗ ██╗  ██╗███████╗███╗   ██╗ ██████╗ ███████╗██╗███╗   ██╗████████╗
 ██║ ██╔╝██╔══██╗██╔══██╗██║ ██╔╝██╔════╝████╗  ██║██╔═══██╗██╔════╝██║████╗  ██║╚══██╔══╝
 █████╔╝ ██████╔╝███████║█████╔╝ █████╗  ██╔██╗ ██║██║   ██║███████╗██║██╔██╗ ██║   ██║
 ██╔═██╗ ██╔══██╗██╔══██║██╔═██╗ ██╔══╝  ██║╚██╗██║██║   ██║╚════██║██║██║╚██╗██║   ██║
 ██║  ██╗██║  ██║██║  ██║██║  ██╗███████╗██║ ╚████║╚██████╔╝███████║██║██║ ╚████║   ██║
 ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚═╝  ╚═══╝ ╚═════╝ ╚══════╝╚═╝╚═╝  ╚═══╝   ╚═╝
"""
    print(Fore.CYAN + Style.BRIGHT + art)
    print(Fore.MAGENTA + Style.BRIGHT + "          ╔══════════════════════════════════════════════════════════╗")
    print(Fore.MAGENTA + Style.BRIGHT + "          ║" + Fore.YELLOW + "         KRAKEN OSINT  ::  Deep Recon Framework         " + Fore.MAGENTA + "  ║")
    print(Fore.MAGENTA + Style.BRIGHT + "          ║" + Fore.GREEN  + "         Powered by gemini-3-flash via gptunnel         " + Fore.MAGENTA + "  ║")
    print(Fore.MAGENTA + Style.BRIGHT + "          ╚══════════════════════════════════════════════════════════╝")
    print()


def menu():
    print(Fore.CYAN + Style.BRIGHT + "  ┌──────────────────────────────────────────────────────────────┐")
    print(Fore.CYAN + Style.BRIGHT + "  │ " + Fore.WHITE + "[" + Fore.GREEN + "1" + Fore.WHITE + "] " + Fore.LIGHTWHITE_EX + "Person Recon         " + Fore.WHITE + "— full intel on a person          " + Fore.CYAN + " │")
    print(Fore.CYAN + Style.BRIGHT + "  │ " + Fore.WHITE + "[" + Fore.GREEN + "2" + Fore.WHITE + "] " + Fore.LIGHTWHITE_EX + "Username Hunter      " + Fore.WHITE + "— search across 25+ platforms     " + Fore.CYAN + " │")
    print(Fore.CYAN + Style.BRIGHT + "  │ " + Fore.WHITE + "[" + Fore.GREEN + "3" + Fore.WHITE + "] " + Fore.LIGHTWHITE_EX + "EXIF Extractor       " + Fore.WHITE + "— pull metadata from a photo URL  " + Fore.CYAN + " │")
    print(Fore.CYAN + Style.BRIGHT + "  │ " + Fore.WHITE + "[" + Fore.GREEN + "4" + Fore.WHITE + "] " + Fore.LIGHTWHITE_EX + "Google Dorks         " + Fore.WHITE + "— generate and run advanced dorks " + Fore.CYAN + " │")
    print(Fore.CYAN + Style.BRIGHT + "  │ " + Fore.WHITE + "[" + Fore.GREEN + "5" + Fore.WHITE + "] " + Fore.LIGHTWHITE_EX + "Wayback Machine      " + Fore.WHITE + "— retrieve historical snapshots   " + Fore.CYAN + " │")
    print(Fore.CYAN + Style.BRIGHT + "  │ " + Fore.WHITE + "[" + Fore.GREEN + "6" + Fore.WHITE + "] " + Fore.LIGHTWHITE_EX + "DDG Search           " + Fore.WHITE + "— DuckDuckGo direct query         " + Fore.CYAN + " │")
    print(Fore.CYAN + Style.BRIGHT + "  │ " + Fore.WHITE + "[" + Fore.GREEN + "7" + Fore.WHITE + "] " + Fore.LIGHTWHITE_EX + "Google Search        " + Fore.WHITE + "— Google direct query             " + Fore.CYAN + " │")
    print(Fore.CYAN + Style.BRIGHT + "  │ " + Fore.WHITE + "[" + Fore.GREEN + "8" + Fore.WHITE + "] " + Fore.LIGHTWHITE_EX + "Agent Mode (chat)    " + Fore.WHITE + "— talk to KrakenOSINT AI agent    " + Fore.CYAN + " │")
    print(Fore.CYAN + Style.BRIGHT + "  │ " + Fore.WHITE + "[" + Fore.RED   + "0" + Fore.WHITE + "] " + Fore.LIGHTWHITE_EX + "Exit                                                     " + Fore.CYAN + " │")
    print(Fore.CYAN + Style.BRIGHT + "  └──────────────────────────────────────────────────────────────┘")


def info(msg):
    print(Fore.BLUE + Style.BRIGHT + "[" + Fore.CYAN + "*" + Fore.BLUE + "] " + Fore.WHITE + msg)


def ok(msg):
    print(Fore.GREEN + Style.BRIGHT + "[" + Fore.LIGHTGREEN_EX + "+" + Fore.GREEN + "] " + Fore.WHITE + msg)


def warn(msg):
    print(Fore.YELLOW + Style.BRIGHT + "[" + Fore.LIGHTYELLOW_EX + "!" + Fore.YELLOW + "] " + Fore.WHITE + msg)


def err(msg):
    print(Fore.RED + Style.BRIGHT + "[" + Fore.LIGHTRED_EX + "-" + Fore.RED + "] " + Fore.WHITE + msg)


def section(title):
    print()
    print(Fore.MAGENTA + Style.BRIGHT + "═══[ " + Fore.LIGHTMAGENTA_EX + title + Fore.MAGENTA + " ]" + "═" * (60 - len(title)))


def ddg_search(query, max_results=10):
    try:
        url = "https://html.duckduckgo.com/html/"
        r = requests.post(url, data={"q": query}, headers=HEADERS, timeout=20)
        results = []
        for m in re.finditer(r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>', r.text, re.DOTALL):
            link = m.group(1)
            title = re.sub(r"<[^>]+>", "", m.group(2)).strip()
            if link.startswith("//duckduckgo.com/l/?uddg="):
                from urllib.parse import unquote
                link = unquote(link.split("uddg=")[1].split("&")[0])
            results.append({"title": title, "url": link})
            if len(results) >= max_results:
                break
        return results
    except Exception as e:
        return [{"error": str(e)}]


def google_search(query, max_results=10):
    try:
        url = f"https://www.google.com/search?q={quote_plus(query)}&num={max_results}"
        r = requests.get(url, headers=HEADERS, timeout=20)
        results = []
        for m in re.finditer(r'<a href="(/url\?q=[^"]+|https?://[^"]+)"[^>]*><h3[^>]*>(.*?)</h3>', r.text, re.DOTALL):
            link = m.group(1)
            if link.startswith("/url?q="):
                from urllib.parse import unquote
                link = unquote(link.split("/url?q=")[1].split("&")[0])
            if "google.com" in link:
                continue
            title = re.sub(r"<[^>]+>", "", m.group(2)).strip()
            results.append({"title": title, "url": link})
            if len(results) >= max_results:
                break
        if not results:
            return ddg_search(query, max_results)
        return results
    except Exception as e:
        return [{"error": str(e)}]


def extract_exif(image_source):
    try:
        from PIL import Image, ExifTags
    except ImportError:
        return {"error": "Pillow not installed. Run: pip install Pillow"}
    try:
        if image_source.startswith("http"):
            r = requests.get(image_source, headers=HEADERS, timeout=30)
            img = Image.open(io.BytesIO(r.content))
        else:
            img = Image.open(image_source)
        raw = img._getexif()
        if not raw:
            return {"info": "No EXIF metadata found", "format": img.format, "size": img.size, "mode": img.mode}
        data = {}
        for tag, value in raw.items():
            name = ExifTags.TAGS.get(tag, tag)
            if name == "GPSInfo":
                gps = {}
                for t, v in value.items():
                    gps[ExifTags.GPSTAGS.get(t, t)] = str(v)
                data["GPSInfo"] = gps
                try:
                    lat = gps.get("GPSLatitude")
                    lon = gps.get("GPSLongitude")
                    if lat and lon:
                        data["GPS_GoogleMaps"] = f"https://www.google.com/maps?q={lat},{lon}"
                except Exception:
                    pass
            else:
                try:
                    data[str(name)] = str(value)
                except Exception:
                    data[str(name)] = repr(value)
        return data
    except Exception as e:
        return {"error": str(e)}


def wayback_machine(target_url, limit=20):
    try:
        api = f"https://web.archive.org/cdx/search/cdx?url={quote_plus(target_url)}&output=json&limit={limit}&collapse=digest"
        r = requests.get(api, headers=HEADERS, timeout=30)
        rows = r.json()
        if not rows or len(rows) < 2:
            return {"info": "No snapshots found"}
        cols = rows[0]
        snapshots = []
        for row in rows[1:]:
            entry = dict(zip(cols, row))
            entry["snapshot_url"] = f"https://web.archive.org/web/{entry.get('timestamp')}/{entry.get('original')}"
            snapshots.append(entry)
        return {"target": target_url, "count": len(snapshots), "snapshots": snapshots}
    except Exception as e:
        return {"error": str(e)}


def google_dorks(target, run=True):
    dorks = [d.format(q=target) for d in DORK_TEMPLATES]
    out = {"target": target, "dorks": dorks, "results": {}}
    if run:
        for d in dorks[:6]:
            out["results"][d] = ddg_search(d, max_results=5)
            time.sleep(0.6)
    return out


def username_hunter(username):
    found = []
    not_found = []
    for platform, tpl in SOCIAL_PLATFORMS.items():
        url = tpl.format(username)
        try:
            r = requests.get(url, headers=HEADERS, timeout=12, allow_redirects=True)
            status = r.status_code
            text_lower = r.text.lower() if r.text else ""
            negative = any(k in text_lower for k in [
                "page not found", "user not found", "doesn't exist", "isn't available",
                "no existe", "404", "sorry, this page", "not available", "couldn't find"
            ])
            if status == 200 and not negative:
                found.append({"platform": platform, "url": url})
            else:
                not_found.append({"platform": platform, "url": url, "status": status})
        except Exception as e:
            not_found.append({"platform": platform, "url": url, "error": str(e)})
    return {"username": username, "found": found, "checked": len(SOCIAL_PLATFORMS)}


def person_recon(target):
    section("Person Recon: " + target)
    info("Running username hunter")
    uh = username_hunter(target)
    ok(f"Found {len(uh['found'])} hits across {uh['checked']} platforms")
    for hit in uh["found"]:
        print(Fore.LIGHTGREEN_EX + "    ► " + Fore.WHITE + hit["platform"].ljust(15) + " " + Fore.CYAN + hit["url"])
    info("Generating dorks")
    dr = google_dorks(target, run=True)
    for d, results in dr["results"].items():
        print(Fore.LIGHTYELLOW_EX + "  ⚡ " + Fore.WHITE + d)
        for r in results[:3]:
            if "url" in r:
                print(Fore.LIGHTBLACK_EX + "      " + r.get("title", "")[:70])
                print(Fore.CYAN + "      " + r.get("url", ""))
    info("Querying Wayback for any profile pages found")
    wb_results = {}
    for hit in uh["found"][:5]:
        wb_results[hit["platform"]] = wayback_machine(hit["url"], limit=5)
    return {"username_hunter": uh, "dorks": dr, "wayback": wb_results}


TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "ddg_search",
            "description": "Search DuckDuckGo and return result links and titles.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                    "max_results": {"type": "integer", "default": 10}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "google_search",
            "description": "Search Google and return result links and titles.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "max_results": {"type": "integer", "default": 10}
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "extract_exif",
            "description": "Extract EXIF metadata (including GPS) from an image URL or local path.",
            "parameters": {
                "type": "object",
                "properties": {"image_source": {"type": "string"}},
                "required": ["image_source"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "wayback_machine",
            "description": "Get historical snapshots for a URL from the Internet Archive Wayback Machine.",
            "parameters": {
                "type": "object",
                "properties": {
                    "target_url": {"type": "string"},
                    "limit": {"type": "integer", "default": 20}
                },
                "required": ["target_url"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "google_dorks",
            "description": "Generate and execute a set of Google dorks for OSINT on a target string.",
            "parameters": {
                "type": "object",
                "properties": {
                    "target": {"type": "string"},
                    "run": {"type": "boolean", "default": True}
                },
                "required": ["target"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "username_hunter",
            "description": "Check 25+ social platforms for the existence of a username.",
            "parameters": {
                "type": "object",
                "properties": {"username": {"type": "string"}},
                "required": ["username"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "person_recon",
            "description": "Run a full OSINT recon pipeline on a person (username/name): platform hunter, Google dorks, wayback.",
            "parameters": {
                "type": "object",
                "properties": {"target": {"type": "string"}},
                "required": ["target"]
            }
        }
    }
]

TOOL_IMPL = {
    "ddg_search": ddg_search,
    "google_search": google_search,
    "extract_exif": extract_exif,
    "wayback_machine": wayback_machine,
    "google_dorks": google_dorks,
    "username_hunter": username_hunter,
    "person_recon": person_recon,
}


SYSTEM_PROMPT = (
    "You are KrakenOSINT, an elite OSINT reconnaissance assistant. "
    "You orchestrate tools to gather open-source intelligence on people, usernames, domains, "
    "and images. Always prefer calling tools to verify claims. Be concise, structured, and "
    "report findings as a clean bullet list with URLs. If a target is named, use person_recon "
    "or username_hunter, then enrich with ddg_search, google_search, google_dorks, "
    "wayback_machine, and extract_exif as needed. Never fabricate results — only report what "
    "the tools return."
)


def llm_call(messages, tools=TOOLS):
    payload = {
        "model": MODEL_NAME,
        "messages": messages,
        "tools": tools,
        "tool_choice": "auto",
        "temperature": 0.3,
    }
    headers = {
        "Authorization": f"Bearer {GPTUNNEL_API_KEY}",
        "Content-Type": "application/json",
    }
    r = requests.post(GPTUNNEL_BASE_URL, headers=headers, json=payload, timeout=120)
    if r.status_code != 200:
        return {"error": f"HTTP {r.status_code}: {r.text[:400]}"}
    try:
        return r.json()
    except Exception as e:
        return {"error": str(e), "raw": r.text[:400]}


def run_tool(name, args):
    fn = TOOL_IMPL.get(name)
    if not fn:
        return {"error": f"Unknown tool: {name}"}
    try:
        return fn(**args)
    except TypeError as e:
        return {"error": f"Bad args for {name}: {e}"}
    except Exception as e:
        return {"error": str(e)}


def agent_loop(user_input, max_iters=8):
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user_input},
    ]
    for it in range(max_iters):
        info(f"Agent step {it+1}")
        resp = llm_call(messages)
        if "error" in resp:
            err(f"LLM error: {resp['error']}")
            return
        choice = resp.get("choices", [{}])[0]
        msg = choice.get("message", {})
        messages.append(msg)
        tool_calls = msg.get("tool_calls") or []
        if not tool_calls:
            content = msg.get("content", "")
            section("KrakenOSINT Report")
            print(Fore.LIGHTWHITE_EX + content)
            return
        for tc in tool_calls:
            fn = tc.get("function", {})
            name = fn.get("name")
            try:
                args = json.loads(fn.get("arguments", "{}") or "{}")
            except Exception:
                args = {}
            info(f"→ tool: {Fore.LIGHTCYAN_EX}{name}{Style.RESET_ALL} args={args}")
            result = run_tool(name, args)
            preview = json.dumps(result, ensure_ascii=False)[:300]
            print(Fore.LIGHTBLACK_EX + "    " + preview + ("..." if len(preview) >= 300 else ""))
            messages.append({
                "role": "tool",
                "tool_call_id": tc.get("id", name),
                "name": name,
                "content": json.dumps(result, ensure_ascii=False)[:12000],
            })
    warn("Reached max agent iterations")


def prompt(text):
    return input(Fore.LIGHTGREEN_EX + Style.BRIGHT + "  ❯ " + Fore.WHITE + text + " " + Fore.CYAN).strip()


def pretty_print_json(data):
    print(Fore.LIGHTWHITE_EX + json.dumps(data, indent=2, ensure_ascii=False))


def main():
    banner()
    while True:
        menu()
        choice = prompt("select option:")
        if choice == "1":
            t = prompt("target (name or username):")
            if t:
                result = person_recon(t)
                section("Raw JSON")
                pretty_print_json(result)
        elif choice == "2":
            u = prompt("username:")
            if u:
                section("Username Hunter")
                res = username_hunter(u)
                ok(f"{len(res['found'])} / {res['checked']} hits")
                for h in res["found"]:
                    print(Fore.LIGHTGREEN_EX + "  ► " + Fore.WHITE + h["platform"].ljust(14) + Fore.CYAN + h["url"])
        elif choice == "3":
            src = prompt("image url or path:")
            if src:
                section("EXIF Extractor")
                data = extract_exif(src)
                pretty_print_json(data)
        elif choice == "4":
            t = prompt("dork target:")
            if t:
                section("Google Dorks")
                d = google_dorks(t, run=True)
                for k, v in d["results"].items():
                    print(Fore.LIGHTYELLOW_EX + "  ⚡ " + Fore.WHITE + k)
                    for r in v[:5]:
                        if "url" in r:
                            print(Fore.LIGHTBLACK_EX + "     " + r.get("title", "")[:70])
                            print(Fore.CYAN + "     " + r.get("url", ""))
        elif choice == "5":
            u = prompt("url:")
            if u:
                section("Wayback Machine")
                data = wayback_machine(u, limit=15)
                pretty_print_json(data)
        elif choice == "6":
            q = prompt("ddg query:")
            if q:
                section("DDG Search")
                for r in ddg_search(q, 12):
                    print(Fore.LIGHTGREEN_EX + "  • " + Fore.WHITE + r.get("title", "")[:80])
                    print(Fore.CYAN + "    " + r.get("url", ""))
        elif choice == "7":
            q = prompt("google query:")
            if q:
                section("Google Search")
                for r in google_search(q, 12):
                    print(Fore.LIGHTGREEN_EX + "  • " + Fore.WHITE + r.get("title", "")[:80])
                    print(Fore.CYAN + "    " + r.get("url", ""))
        elif choice == "8":
            section("Agent Mode")
            info("Type your OSINT mission. Empty line to return to menu.")
            while True:
                q = prompt("agent ❯")
                if not q:
                    break
                agent_loop(q)
        elif choice == "0":
            ok("Bye.")
            sys.exit(0)
        else:
            warn("Invalid option")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print()
        err("Interrupted")
        sys.exit(1)
