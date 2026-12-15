"""Run: streamlit run pixelguard/demo.py --server.address 127.0.0.1"""
from time import perf_counter
from PIL import ImageDraw
from pixelguard.site_fixtures import FAMILIES,CASES,POSITIVE
from pixelguard.site_benchmark import capture,compare


def inspect_scenario(family,case,width):
    from playwright.sync_api import sync_playwright
    t=perf_counter()
    with sync_playwright() as p:
        browser=p.chromium.launch()
        try:
            page=browser.new_page(viewport={"width":width,"height":420},device_scale_factor=1)
            reference=capture(page,family,"clean")
            current=capture(page,family,case)
            result=compare(reference,current)
        finally:
            browser.close()
    result["end_to_end_ms"]=(perf_counter()-t)*1000
    annotated=current[0].copy()
    draw=ImageDraw.Draw(annotated)
    for r in result["regions"]:
        x,y,w,h=(r[k] for k in ("x","y","width","height"))
        draw.rectangle((x,y,x+w-1,y+h-1),outline="#dc2626",width=2)
    return reference[0],current[0],annotated,result


def main():
    import streamlit as st
    st.set_page_config(page_title="PixelGuard AI",page_icon="🔍",layout="wide")
    st.caption("PIXELGUARD / VISUAL RELIABILITY LAB")
    st.title("See the change. Challenge the decision.")
    st.write("A local research prototype for evidence-aware UI regression triage.")
    st.sidebar.header("Experiment controls")
    family=st.sidebar.selectbox("Layout family",FAMILIES)
    case=st.sidebar.selectbox("Inject change",CASES,index=3)
    width=st.sidebar.radio("Viewport (CSS pixels)",(480,800),index=1)
    st.sidebar.caption("Only locally authored HTML is rendered; no external website is visited.")
    if st.sidebar.button("Capture and analyze",type="primary"):
        with st.spinner("Rendering both states in Chromium…"):
            st.session_state["inspection"]=(family,case,width,inspect_scenario(family,case,width))
    if "inspection" not in st.session_state:
        st.info("Choose a scenario and capture it to see measured browser evidence.")
        return
    family,case,width,(before,after,annotated,r)=st.session_state["inspection"]
    status="Suspected defect" if r["fusion"] is True else "Human review" if r["fusion"] is None else "No detected regression"
    st.subheader(f"{family.title()} · {case.replace('_',' ')} · {width}px")
    a,b,c=st.columns(3)
    a.metric("Fusion decision",status)
    b.metric("Changed pixels",f'{100*r["changed_fraction"]:.2f}%')
    c.metric("Cold browser run",f'{r["end_to_end_ms"]:.0f} ms')
    a,b,c=st.columns(3)
    a.image(before,caption="Approved reference",use_container_width=True)
    b.image(after,caption="Current browser capture",use_container_width=True)
    c.image(annotated,caption="Changed regions (not defect boxes)",use_container_width=True)
    st.subheader("Decision ablation")
    st.table([{"Method":"Pixel only","Decision":str(r["pixel"])},
              {"Method":"DOM only","Decision":str(r["dom"])},
              {"Method":"Fusion","Decision":status}])
    st.caption("Injected truth (for demonstration only): "+("defect" if case in POSITIVE else "non-defect"))
    st.subheader("Evidence")
    st.json({k:r[k] for k in ("geometry","evidence","unknown")})
    import json
    st.download_button("Export measured report",json.dumps(r,indent=2),"pixelguard-report.json","application/json")
    st.warning("This demo is not an accessibility audit or production monitoring system. A review is neither a pass nor a confirmed defect.")


if __name__=="__main__":
    main()
