"""Download union membership series of the US Bureau of Labor Statistics (BLS) into archive/, through its public API.
    python3 scripts/fetch.py [--max-calls N] [--dry-run]        (standard library only)

Without a key the API allows about 25 calls a day per address, each for up to 25 series and 10 years. So the series are
split into batches and fixed windows of years, one reply per file (archive/<batch>-<first>-<last>.json, as received).
Only what is missing, or still open (it covers last year or later), is asked for: normally 3 calls a year.
Every reply is saved at once, so a run that hits the limit can be continued the next day.
archive/sources.json lists every file (series asked for, bytes, sha256, date).
"""
import argparse, datetime, hashlib, json, pathlib, sys, time, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets)"
URL = "https://api.bls.gov/publicAPI/v1/timeseries/data/"
FIPS = [f"{n:02d}" for n in range(1, 57) if n not in (3, 7, 11, 14, 43, 52)]  # the 50 states; DC (11) goes with the US
NATIONAL = ["LUU02" + s + "00" for s in (
    "044668", "031618", "048996", "031619", "048997",   # all: employed, members (number, %), represented (number, %)
    "044667", "031820", "049066", "031821", "049067",   # private sector, same order
    "028518", "049226", "049227", "049228", "049229",   # public sector, same order
    "049230", "049231", "049232",                       # federal government: employed, members (number, %)
    "049235", "049236", "049237",                       # state government
    "049240", "049241", "049242")] + ["LUU0204899611"]  # local government; District of Columbia, members %
BATCHES = {"national": NATIONAL,
           "states-a": ["LUU02048996" + f for f in FIPS[:25]],
           "states-b": ["LUU02048996" + f for f in FIPS[25:]]}
THIS_YEAR = datetime.date.today().year


def plan():
    """(batch, first year, last year) of every window up to last year, the most useful first."""
    out = [("national", y, y + 9) for y in range(1983, THIS_YEAR, 10)][::-1]
    out += [(b, y, y + 9) for y in list(range(2006, THIS_YEAR, 10))[::-1] for b in ("states-a", "states-b")]
    return out + [("states-a", 2000, 2005), ("states-b", 2000, 2005)]


ap = argparse.ArgumentParser()
ap.add_argument("--max-calls", type=int, default=12)
ap.add_argument("--dry-run", action="store_true")
args = ap.parse_args()
ARCHIVE.mkdir(exist_ok=True)
index = ARCHIVE / "sources.json"
files = {f["name"]: f for f in json.loads(index.read_text())["files"]} if index.exists() else {}
todo = [p for p in plan() if p[2] >= THIS_YEAR - 1 or not (ARCHIVE / f"{p[0]}-{p[1]}-{p[2]}.json").exists()]
if args.dry_run:
    sys.exit("\n".join(map(str, todo)))
calls = 0
for batch, first, last in todo:
    name = f"{batch}-{first}-{last}.json"
    body = json.dumps({"seriesid": BATCHES[batch], "startyear": str(first), "endyear": str(min(last, THIS_YEAR))}).encode()
    for attempt in range(1, 5):
        if calls >= args.max_calls:
            raise SystemExit(f"fetch: stopped after {calls} calls, before {name}; run again later to continue")
        calls += 1  # a call that times out may still count
        try:
            req = urllib.request.Request(URL, data=body, headers={"User-Agent": UA, "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=90) as r:
                raw = r.read()
            break
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            print(f"{name}: attempt {attempt}: {e}")
            if attempt == 4 or getattr(e, "code", None) in (403, 429):
                raise SystemExit(f"fetch: {name}: {e}")
            time.sleep(10 * attempt)
    reply = json.loads(raw)
    if reply.get("status") != "REQUEST_SUCCEEDED":  # for example, the daily limit is reached
        raise SystemExit(f"fetch: {name}: {reply.get('status')}: {reply.get('message')}")
    got = [s["seriesID"] for s in reply["Results"]["series"] if s["data"]]
    (ARCHIVE / name).write_bytes(raw)
    files[name] = {"name": name, "url": URL, "series": BATCHES[batch], "startyear": first, "endyear": min(last, THIS_YEAR),
                   "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest(), "retrieved": datetime.date.today().isoformat()}
    index.write_text(json.dumps({"userAgent": UA, "files": [files[k] for k in sorted(files)]}, indent=1) + "\n")
    print(f"{name}: {len(raw)} bytes, {len(got)} of {len(BATCHES[batch])} series with data; {reply.get('message')}")
    time.sleep(2)
print(f"{calls} calls")
