import json

import pandas as pd
import streamlit as st

st.set_page_config(page_title="CSV Row Viewer", layout="wide")
st.title("CSV Row-by-Row Viewer with Enhanced Metadata Blocks")

# File uploader
uploaded_file = st.file_uploader("Upload your CSV file", type="csv")

if uploaded_file:
    df = pd.read_csv(uploaded_file)
    if "enhanced_metadata" not in df.columns:
        st.error("CSV must contain an 'enhanced_metadata' column with JSON strings.")
        st.stop()

    # Parse JSON metadata
    df["enhanced_metadata"] = df["enhanced_metadata"].apply(
        lambda x: json.loads(x) if isinstance(x, str) else x
    )

    # Session state for paging
    if "page_idx" not in st.session_state:
        st.session_state.page_idx = 0

    # Navigation controls
    col1, col2, col3 = st.columns([1, 2, 1])
    with col1:
        if st.button("⟵ Previous") and st.session_state.page_idx > 0:
            st.session_state.page_idx -= 1
    with col3:
        if st.button("Next ⟶") and st.session_state.page_idx < len(df) - 1:
            st.session_state.page_idx += 1

    # Sidebar jump
    st.sidebar.markdown("---")
    st.sidebar.write(f"Row {st.session_state.page_idx+1} of {len(df)}")
    idx = st.sidebar.slider("Go to row", 0, len(df) - 1, st.session_state.page_idx)
    st.session_state.page_idx = idx

    # Select current row
    row = df.iloc[st.session_state.page_idx]
    meta = row["enhanced_metadata"] or {}

    # Two-column layout
    left, right = st.columns(2)

    # Left: original text fields
    with left:
        st.header(row.get("headline", "No Headline"))
        if "lead" in row:
            st.subheader(row["lead"])
        st.write(row.get("content", "No Content"))

    # Right: enhanced metadata blocks
    with right:
        st.subheader("Enhanced Metadata")

        # IAB Category Block
        if "iab_category" in meta:
            cat = meta["iab_category"]
            st.markdown("**IAB Category**")
            st.markdown(f"- **Category:** {cat.get('category', '-')}  ")
            st.markdown(f"- **Reason:** {cat.get('reason', '-')}  ")
            st.markdown("---")

        # Primary Topic Block
        if "primary_topic" in meta:
            pt = meta["primary_topic"]
            st.markdown("**Primary Topic**")
            # Spatial details
            if "spatial" in pt:
                sp = pt["spatial"]
                with st.expander("Spatial Details"):
                    st.markdown(f"- **Address:** {sp.get('address', '-')}  ")
                    st.markdown(f"- **Reasoning:** {sp.get('reasoning', '-')}  ")
                    st.markdown(f"- **Sharpness:** {sp.get('sharpness', '-')}  ")
            st.markdown(f"**Summary:** {pt.get('summary', '-')}")

            # Temporal details
            if "temporal" in pt:
                tp = pt["temporal"]
                with st.expander("Temporal Details"):
                    st.markdown(f"- **Reasoning:** {tp.get('reasoning', '-')}  ")
                    st.markdown(f"- **Sharpness:** {tp.get('sharpness', '-')}  ")
                    period = tp.get("time_period", {})
                    st.markdown(
                        f"- **Time Period:** {period.get('start','-')} to {period.get('end','-')} "
                        f"(Confidence: {period.get('confidence','-')})"
                    )

            st.markdown(f"- **Search Intent:** {pt.get('search_intent', '-')}")

            # Tone analysis & bias detection
            ta = pt.get("tone_analysis", {})
            st.markdown(f"- **Tone:** {ta.get('tone','-')} — {ta.get('reasoning','-')}")
            bd = pt.get("bias_detection", {})
            st.markdown(
                f"- **Bias Detection:** Left Lean {bd.get('left_lean','-')}, "
                f"Right Lean {bd.get('right_lean','-')}"
            )

            # Topic modeling
            tm = pt.get("topic_modeling", {}).get("topics", [])
            if tm:
                with st.expander("Topic Modeling"):
                    for topic in tm:
                        st.markdown(
                            f"- {topic.get('topic_name','-')} (Weight: {topic.get('weight','-')})"
                        )

            # Readability, sentiment, virality, news classification
            rs = pt.get("readability_score", {})
            st.markdown(
                f"- **Readability Score:** {rs.get('score','-')} — {rs.get('reasoning','-')}"
            )
            sa = pt.get("sentiment_analysis", {})
            st.markdown(
                f"- **Sentiment Score:** {sa.get('score','-')} — {sa.get('reasoning','-')}"
            )
            vp = pt.get("virality_potential", {})
            st.markdown(
                f"- **Virality Potential:** {vp.get('score','-')} — {vp.get('reasoning','-')}"
            )
            nc = pt.get("news_classification", {})
            st.markdown(f"- **News Classification:** {nc.get('category','-')}")

            # Argumentation analysis
            aa = pt.get("argumentation_analysis", {}).get("components", [])
            if aa:
                with st.expander("Argumentation Analysis"):
                    for comp in aa:
                        st.markdown(
                            f"- **{comp.get('type','-')}:** {comp.get('text','-')}"
                        )
            st.markdown("---")

        # Entity Recognition Block
        if "entity_recognition" in meta:
            er = meta["entity_recognition"]
            st.markdown("**Entity Recognition**")
            ents = er.get("entities", [])
            for e in ents:
                st.markdown(
                    f"- **{e.get('name','-')}** ({e.get('type','-')}, weight {e.get('weight','-')}): "
                    f"{e.get('reasoning','-')}"
                )
            lsi = er.get("lsi_keywords", {}).get("keywords", [])
            pk = er.get("primary_keywords", {}).get("keywords", [])
            if lsi:
                st.markdown(f"- **LSI Keywords:** {', '.join(lsi)}")
            if pk:
                st.markdown(f"- **Primary Keywords:** {', '.join(pk)}")
            st.markdown("---")

        st.write("Navigate rows to see other entries.")
