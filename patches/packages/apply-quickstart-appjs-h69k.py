#!/usr/bin/env python3
"""Apply the H69K QuickStart minified app.js menu cleanup.

The feed ships app.js as a single minified line, so this deterministic
post-patch removes the extra Network Setup entry and the RAID/S.M.A.R.T.
menu items that no longer have controllers or pages on H69K.
"""
import hashlib
import pathlib
import sys

EXPECTED_INPUT_SHA256 = "c55b5cff26691c597eefe43fec5b58510019181f44f6b523b18b6d056f06a2ce"
EXPECTED_OUTPUT_SHA256 = "789f55388e11af5e228a8f01d379c4508e905f169a838401da69d0b587409809"

REMOVALS = [
    ',{id:"network",zh:"网络向导",en:"Network setup",detail:"网络配置",detailEn:"Network configuration",glyph:"network",path:"/network",kind:"builtin",tone:"teal"}',
    '_a,{icon:"devices","data-connection-wizard":"",onClick:O[0]||(O[0]=K=>ve.$emit("navigate","/network"))},{icon:pe(()=>[G(Mi,{color:"currentColor"})]),default:pe(()=>[ue(a(c("网络向导","Network setup")),1)]),_:1}),G(',
    'RAID管理"),href:"/cgi-bin/luci/admin/nas/raid"},{label:"S.M.A.R.T.",href:"/cgi-bin/luci/admin/nas/smart"},{label:o(t)("磁盘管理"),href:"/cgi-bin/luci/admin/system/diskman"},{label:o(t)("',
    'Mh,a(o(t)("RAID管理")),1)]),h[1]||(h[1]=e("div",null,[e("a",{href:"/cgi-bin/luci/admin/nas/smart"},"S.M.A.R.T.")],-1)),e("div",null,[e("a",Eh,a(o(t)("磁盘管理")),1)]),e("div",null,[e("a",'
]


def main() -> int:
    if len(sys.argv) != 2:
        print(f"usage: {sys.argv[0]} <path/to/app.js>", file=sys.stderr)
        return 2
    path = pathlib.Path(sys.argv[1])
    data = path.read_text(encoding="utf-8")
    digest = hashlib.sha256(data.encode()).hexdigest()
    if digest == EXPECTED_OUTPUT_SHA256:
        print("already patched")
        return 0
    if digest != EXPECTED_INPUT_SHA256:
        print(f"unexpected app.js sha256: {digest}", file=sys.stderr)
        return 1
    for snippet in REMOVALS:
        if data.count(snippet) != 1:
            print(f"expected exactly one occurrence of: {snippet[:80]!r}", file=sys.stderr)
            return 1
        data = data.replace(snippet, "", 1)
    out_digest = hashlib.sha256(data.encode()).hexdigest()
    if out_digest != EXPECTED_OUTPUT_SHA256:
        print(f"post-patch sha256 mismatch: {out_digest}", file=sys.stderr)
        return 1
    path.write_text(data, encoding="utf-8")
    print("patched", path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
