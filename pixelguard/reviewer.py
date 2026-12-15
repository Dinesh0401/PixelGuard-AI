"""Local reviewer UI; open an extracted reviewer packet, not the study root."""
import argparse
import json
from pathlib import Path
from pixelguard.study_collection import read_rows

def load_packet(folder):
    root=Path(folder).resolve()
    rows=read_rows(root/"labels.jsonl")
    seen=set()
    for r in rows:
        if not isinstance(r["id"],str) or not r["id"] or r["id"] in seen:
            raise ValueError("unique pair IDs required")
        seen.add(r["id"])
        if not isinstance(r["expected_change"],str):
            raise ValueError("expected change must be text")
        for k in ("before","after"):
            p=(root/r[k]).resolve()
            if not p.is_relative_to(root) or not p.is_file():
                raise ValueError("invalid screenshot path")
        if r.get("defect") is not None:
            raise ValueError("start from an unlabeled reviewer packet")
    if not rows:
        raise ValueError("empty packet")
    return root,rows

def export_labels(rows,answers):
    ids={r["id"] for r in rows}
    if set(answers)!=ids or any(type(v) is not bool for v in answers.values()):
        raise ValueError("complete every pair before exporting")
    return "".join(json.dumps({"id":r["id"],"defect":answers[r["id"]]})+"\n" for r in rows)

def main():
    import streamlit as st
    p=argparse.ArgumentParser()
    p.add_argument("packet")
    args=p.parse_args()
    root,rows=load_packet(args.packet)
    st.set_page_config(page_title="Blinded visual review",layout="wide")
    st.title("Independent visual review")
    st.caption("Assess the expected behavior, not merely whether pixels differ. No model outputs are provided.")
    if "answers" not in st.session_state:
        st.session_state.answers={}
    answers=st.session_state.answers
    index=st.number_input("Pair number",min_value=1,max_value=len(rows),step=1)
    row=rows[index-1]
    st.write(row["expected_change"])
    a,b=st.columns(2)
    a.image(str(root/row["before"]),caption="Reference",use_container_width=True)
    b.image(str(root/row["after"]),caption="Candidate",use_container_width=True)
    choice=st.radio("Independent decision",("Not answered","No defect","Defect"),index=0 if row["id"] not in answers else 2 if answers[row["id"]] else 1,key="answer-"+row["id"])
    if choice=="Not answered":
        answers.pop(row["id"],None)
    else:
        answers[row["id"]]=choice=="Defect"
    st.progress(len(answers)/len(rows),text=f"{len(answers)} / {len(rows)} completed")
    if len(answers)==len(rows):
        st.download_button("Export labels",export_labels(rows,answers),"labels.jsonl","application/x-ndjson")
    st.caption("Responses are stored in the local Streamlit session until exported. Keep the packet and labels private.")

if __name__=="__main__":
    main()
