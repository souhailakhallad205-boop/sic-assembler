"""Header / Text / End record generation (30-byte Text records, gap aware)."""
from assembler.opcode_table import TEXT_RECORD_MAX


def generate_hte(prog_name, start_addr, prog_length, exec_addr, listing):
    h = f"H^{prog_name:<6}^{start_addr:06X}^{prog_length:06X}"
    records = [h]
    structured = [{"type": "H", "prog_name": f"{prog_name:<6}", "start": f"{start_addr:06X}",
                   "length": f"{prog_length:06X}", "raw": h}]

    state = {"start": None, "bytes": []}

    def flush():
        if state["bytes"]:
            n = len(state["bytes"])
            payload = "".join(state["bytes"])
            raw = f"T^{state['start']:06X}^{n:02X}^{payload}"
            records.append(raw)
            structured.append({"type": "T", "start": f"{state['start']:06X}", "byte_len": n,
                               "hex_len": f"{n:02X}", "payload": payload, "raw": raw})
        state["start"], state["bytes"] = None, []

    for entry in listing:
        # reserved storage ends the current record: nothing is emitted for the gap
        if entry["opcode"] in ("RESW", "RESB"):
            flush()
            continue
        code = entry["obj_code"]
        if not code:
            continue
        loc = entry["loc"]
        pieces = [code[i:i + 2] for i in range(0, len(code), 2)]

        # a non-contiguous address also forces a new record
        if state["bytes"] and loc != state["start"] + len(state["bytes"]):
            flush()

        if len(pieces) > TEXT_RECORD_MAX:
            # constant longer than one record: close the current one, then chunk it
            flush()
            for k in range(0, len(pieces), TEXT_RECORD_MAX):
                state["start"] = loc + k
                state["bytes"] = pieces[k:k + TEXT_RECORD_MAX]
                flush()
            continue

        if state["bytes"] and len(state["bytes"]) + len(pieces) > TEXT_RECORD_MAX:
            flush()
        if state["start"] is None:
            state["start"] = loc
        state["bytes"].extend(pieces)

    flush()
    e = f"E^{exec_addr:06X}"
    records.append(e)
    structured.append({"type": "E", "exec_addr": f"{exec_addr:06X}", "raw": e})
    return records, structured
