"""Messages Wrapped: read Messages (chat.db) and Contacts into <workdir>/data/messages_<year>.jsonl. Local only, read-only.
Usage: python3 -I extract.py <workdir> <year>"""
import sqlite3, os, re, json, glob, sys, datetime
WORK = sys.argv[1]
YEAR = int(sys.argv[2])
HOME = os.path.expanduser("~")
APPLE = 978307200

def decode(blob):
    if not blob: return None
    i = blob.find(b"NSString")
    if i < 0: return None
    j = blob.find(b"+", i)
    if j < 0: return None
    j += 1; n = blob[j]
    if n == 0x81: n = int.from_bytes(blob[j+1:j+3], "little"); j += 3
    elif n == 0x82: n = int.from_bytes(blob[j+1:j+5], "little"); j += 5
    else: j += 1
    return blob[j:j+n].decode("utf-8", "ignore")

def norm(h):
    if not h: return ""
    if "@" in h: return h.lower().strip()
    d = re.sub(r"\D", "", h)
    return d[-10:] if len(d) >= 10 else d

def contacts():
    names = {}
    for p in glob.glob(HOME + "/Library/Application Support/AddressBook/**/AddressBook-v22.abcddb", recursive=True):
        try:
            c = sqlite3.connect(f"file:{p}?mode=ro", uri=True)
            rec = {r[0]: " ".join(x for x in r[1:3] if x) or (r[3] or "") for r in
                   c.execute("select Z_PK,ZFIRSTNAME,ZLASTNAME,ZORGANIZATION from ZABCDRECORD")}
            for owner, num in c.execute("select ZOWNER,ZFULLNUMBER from ZABCDPHONENUMBER"):
                if rec.get(owner): names[norm(num)] = rec[owner]
            for owner, em in c.execute("select ZOWNER,ZADDRESS from ZABCDEMAILADDRESS"):
                if rec.get(owner) and em: names[norm(em)] = rec[owner]
        except Exception as e:
            print("contacts skip", p, e, file=sys.stderr)
    return names

def main():
    names = contacts()
    db = sqlite3.connect(f"file:{HOME}/Library/Messages/chat.db?mode=ro", uri=True)
    lo = (int(datetime.datetime(YEAR, 1, 1).timestamp()) - APPLE) * 10**9
    hi = (int(datetime.datetime(YEAR + 1, 1, 1).timestamp()) - APPLE) * 10**9
    members = {}
    for chat, h in db.execute("select chj.chat_id,h.id from chat_handle_join chj join handle h on h.rowid=chj.handle_id"):
        members.setdefault(chat, set()).add(norm(h))
    chats = {r[0]: r[1:] for r in db.execute("select rowid,display_name,chat_identifier,style from chat")}
    def who(h): return names.get(norm(h)) or h or "?"
    q = """select m.guid,m.is_from_me,m.text,m.attributedBody,m.date,m.associated_message_type,m.associated_message_guid,
                  h.id,cmj.chat_id,m.cache_has_attachments
           from message m join chat_message_join cmj on cmj.message_id=m.rowid
           left join handle h on h.rowid=m.handle_id where m.date>=? and m.date<? order by m.date"""
    n = 0
    os.makedirs(f"{WORK}/data", exist_ok=True)
    with open(f"{WORK}/data/messages_{YEAR}.jsonl", "w") as f:
        for guid, me, t, ab, d, amt, aguid, h, chat, att in db.execute(q, (lo, hi)):
            t = t or decode(ab) or ""
            dn, ident, style = chats.get(chat, ("", "", 45))
            group = style == 43
            mem = sorted(who(x) for x in members.get(chat, []))
            name = (dn or ", ".join(mem[:4])) if group else who(ident)
            f.write(json.dumps({
                "guid": guid, "ts": d / 1e9 + APPLE, "me": bool(me), "text": t.replace("￼", "").strip(),
                "att": bool(att), "tap": amt or 0, "tap_of": (aguid or "").split("/")[-1].replace("bp:", "").replace("p:0/", ""),
                "sender": "me" if me else who(h), "chat": chat, "chat_name": name, "group": group, "n_members": len(mem),
            }, ensure_ascii=False) + "\n")
            n += 1
    print("wrote", n, "rows;", len(names), "contact handles")
main()
