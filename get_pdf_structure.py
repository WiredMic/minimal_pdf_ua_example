#!/usr/bin/env python3
import sys
from pdfminer.pdfparser import PDFParser
from pdfminer.pdfdocument import PDFDocument
from pdfminer.pdfpage import PDFPage
from pdfminer.pdftypes import resolve1


def decode(v):
    if isinstance(v, bytes):
        try:
            return v.decode("utf-8")
        except UnicodeDecodeError:
            return v.decode("latin-1")
    if hasattr(v, "name"):
        return v.name
    return str(v)


def get_mcids(kids):
    mcids = []
    if kids is None:
        return mcids
    if not isinstance(kids, list):
        kids = [kids]
    for k in kids:
        k = resolve1(k)
        if isinstance(k, int):
            mcids.append(k)
        elif isinstance(k, dict):
            t = decode(k.get("Type", b""))
            if t == "MCR":
                mcid = k.get("MCID")
                if mcid is not None:
                    mcids.append(int(mcid))
    return mcids


def walk(node, indent=0):
    node = resolve1(node)
    if not isinstance(node, dict):
        return ""

    s = node.get("S")
    alt = node.get("Alt")
    tag = decode(s) if s else "(no tag)"

    kids = node.get("K")
    if not isinstance(kids, list):
        kids = [kids] if kids is not None else []

    mcids = get_mcids(kids)

    line = "  " * indent + tag
    if mcids:
        line += f"  [MCID: {', '.join(str(m) for m in mcids)}]"
    if alt:
        line += f"  [Alt: {decode(alt)}]"

    lines = [line]
    for k in kids:
        k = resolve1(k)
        if isinstance(k, int):
            continue
        if isinstance(k, dict) and decode(k.get("Type", b"")) == "MCR":
            continue
        lines.append(walk(k, indent + 1))

    return "\n".join(lines)


with open(sys.argv[1], "rb") as f:
    parser = PDFParser(f)
    doc = PDFDocument(parser)

    if "StructTreeRoot" not in doc.catalog:
        print("No structure tree — PDF is not tagged.", file=sys.stderr)
        sys.exit(1)

    # Write structure tree
    tree = walk(resolve1(doc.catalog["StructTreeRoot"]))
    with open("pdf_structure.txt", "w") as out:
        out.write(tree + "\n")

    # Write raw content streams, one section per page
    with open("pdf_raw.txt", "w") as out:
        for page_num, page in enumerate(PDFPage.create_pages(doc), start=1):
            out.write(f"=== Page {page_num} ===\n")
            data = resolve1(page.contents)
            if isinstance(data, list):
                raw = b"".join(resolve1(d).get_data() for d in data)
            else:
                raw = data.get_data()
            out.write(raw.decode("latin-1"))
            out.write("\n\n")

print("Written: pdf_structure.txt, pdf_raw.txt")
