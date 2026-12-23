"""Build data/union-membership.csv and data/union-membership-by-state.csv from archive/.
    python3 scripts/build.py        (standard library only)

Stops if a series, state or year is missing, a value or footnote is new, a rate doesn't match its two numbers, or the
sectors don't add up. What the BLS API doesn't have (some private-sector figures before 2000) stays blank, never 0.
"""
import csv, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
FIELDS = ["employed_thousands", "members_thousands", "members_percent", "represented_thousands", "represented_percent"]
SECTORS = {  # BLS series, in the order of FIELDS
    "all": ("044668", "031618", "048996", "031619", "048997"),
    "private": ("044667", "031820", "049066", "031821", "049067"),
    "public": ("028518", "049226", "049227", "049228", "049229"),
    "federal government": ("049230", "049231", "049232"),
    "state government": ("049235", "049236", "049237"),
    "local government": ("049240", "049241", "049242")}
FIRST = {"all": 1983, "private": 1983, "public": 1983}  # the three levels of government start in 2000
STATES = dict(p.split(":") for p in (
    "01:Alabama|02:Alaska|04:Arizona|05:Arkansas|06:California|08:Colorado|09:Connecticut|10:Delaware|"
    "11:District of Columbia|12:Florida|13:Georgia|15:Hawaii|16:Idaho|17:Illinois|18:Indiana|19:Iowa|20:Kansas|"
    "21:Kentucky|22:Louisiana|23:Maine|24:Maryland|25:Massachusetts|26:Michigan|27:Minnesota|28:Mississippi|"
    "29:Missouri|30:Montana|31:Nebraska|32:Nevada|33:New Hampshire|34:New Jersey|35:New Mexico|36:New York|"
    "37:North Carolina|38:North Dakota|39:Ohio|40:Oklahoma|41:Oregon|42:Pennsylvania|44:Rhode Island|"
    "45:South Carolina|46:South Dakota|47:Tennessee|48:Texas|49:Utah|50:Vermont|51:Virginia|53:Washington|"
    "54:West Virginia|55:Wisconsin|56:Wyoming").split("|"))
CODES = ("AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH "
         "OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY").split()
NOTES = ("1983-99 estimates exclude agricultural workers", "Annual estimates for 2025 are 11-month averages that exclude October")


def check(ok, msg):
    if not ok:
        raise SystemExit(f"build: {msg}")


values, no_farm = {}, set()  # (series without LUU02, year): text of the number
for path in sorted((ROOT / "archive").glob("*-*-*.json")):
    reply = json.loads(path.read_text())
    check(reply["status"] == "REQUEST_SUCCEEDED", f"{path.name}: {reply['status']}")
    for s in reply["Results"]["series"]:
        for d in s["data"]:
            key = s["seriesID"].removeprefix("LUU02"), int(d["year"])
            check(d["period"] == "A01" and re.fullmatch(r"\d+(\.\d)?", d["value"]), f"{path.name}: odd value {key} {d}")
            check(key not in values, f"{path.name}: repeated {key}")
            values[key] = d["value"]
            notes = [f["text"] for f in d["footnotes"] if f]
            check(all(n.startswith(NOTES) for n in notes), f"{path.name}: new footnote {key}: {notes}")
            if any(n.startswith(NOTES[0]) for n in notes):
                no_farm.add(key)

last = max(y for _, y in values)
check(last >= 2025, f"the newest year is {last}")
national = []
for year in range(1983, last + 1):
    rows = {}
    for sector, series in SECTORS.items():
        if year < FIRST.get(sector, 2000):
            continue
        r = dict.fromkeys(FIELDS, "")
        r.update({f: values.get((s + "00", year), "") for f, s in zip(FIELDS, series)})
        farm = sector == "all" or year >= 2000
        check(all(r[f] for f in FIELDS[:3]), f"{sector} {year}: missing number")
        check(sector not in FIRST or all(r[f] for f in FIELDS[3:]) or (sector != "all" and year < 2000), f"{sector} {year}: no represented")
        check(farm == ((series[2] + "00", year) not in no_farm), f"{sector} {year}: the farm-worker footnote changed")
        for what in ("members", "represented"):
            if r[f"{what}_percent"]:
                rate = 100 * int(r[f"{what}_thousands"]) / int(r["employed_thousands"])
                check(abs(rate - float(r[f"{what}_percent"])) < 0.06, f"{sector} {year}: {what} rate should be {rate:.2f}")
        check(not r["represented_percent"] or int(r["represented_thousands"]) >= int(r["members_thousands"]), f"{sector} {year}: represented below members")
        rows[sector] = r
        national.append({"year": year, "sector": sector, **r, "includes_farm_workers": str(farm).lower()})
    if year >= 2000:
        for f in ("employed_thousands", "members_thousands"):
            n = {k: int(v[f]) for k, v in rows.items()}
            check(abs(n["private"] + n["public"] - n["all"]) <= 3, f"{year}: private and public {f} don't add up")
            check(abs(sum(n[f"{g} government"] for g in ("federal", "state", "local")) - n["public"]) <= 3, f"{year}: government {f} doesn't add up")

check(len(STATES) == len(CODES) == 51, "state list")
have = [y for y in range(2000, last + 1) if all(("048996" + f, y) in values for f in STATES)]
# BLS has states from 2000; the archive may start in 2006 (see fetch.py), but never with a gap after that
check(have and have[0] in (2000, 2006) and have == list(range(have[0], last + 1)), f"states: complete years are {have}")
states = [{"year": y, "state": name, "state_code": code, "members_percent": values["048996" + f, y]}
          for y in have for (f, name), code in zip(STATES.items(), CODES)]

for name, data in (("union-membership", national), ("union-membership-by-state", states)):
    with open(ROOT / "data" / f"{name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(data)
    print(f"data/{name}.csv: {len(data)} rows, {data[0]['year']}-{data[-1]['year']}")
