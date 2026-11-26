import os
import streamlit as st

from pages.helper import db_queries, match_algo, train_model
from pages.helper import emailer

DEFAULT_DISTANCE_THRESHOLD = 3.0


def confidence_from_distance(distance: float, threshold: float = 3.0) -> float:
    """Convert a KNN distance to a 0–100 confidence percentage based on the threshold."""
    if threshold <= 0:
        return 0.0
    return max(0.0, min(100.0, (1.0 - distance / (threshold * 1.15)) * 100))


def case_viewer(
    registered_case_id: str,
    public_case_id: str,
    confidence: float = None,
    distance: float = None,
):
    try:
        reg_details_list = db_queries.get_registered_case_detail(registered_case_id)
        if not reg_details_list:
            return
        case_details = reg_details_list[0]

        pub_details_list = db_queries.get_public_case_detail(public_case_id)
        pub_details = pub_details_list[0] if pub_details_list else None

        # Container card
        st.markdown(
            f"""
            <div style="background:#f8f9fa; border:1.5px solid #d0d7de; border-radius:12px; padding:1.2rem; margin-top:1rem; margin-bottom:1rem;">
                <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #e1e4e8; padding-bottom:8px; margin-bottom:12px;">
                    <span style="font-weight:700; font-size:1.15rem; color:#1a237e;">🎯 Matched Case: {case_details[0]}</span>
                    <span style="background:#27ae60; color:white; padding:4px 12px; border-radius:12px; font-size:0.85rem; font-weight:600;">Status: Found</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_reg, col_match, col_pub = st.columns([4, 3, 4])

        with col_reg:
            st.markdown("##### 👤 Registered Missing Person")
            reg_img_path = f"./resources/{registered_case_id}.jpg"
            if os.path.exists(reg_img_path):
                st.image(reg_img_path, width=160)
            else:
                st.caption("No registered image found")

            st.write(f"**Name:** {case_details[0]}")
            st.write(f"**Age:** {case_details[3] or 'N/A'}")
            st.write(f"**Last Seen:** {case_details[4] or 'N/A'}")
            st.write(f"**Complainant Mobile:** {case_details[1] or 'N/A'}")
            if case_details[5]:
                st.write(f"**Birth Marks:** {case_details[5]}")

        with col_match:
            st.markdown("##### ⚡ AI Verification")
            if confidence is not None:
                st.metric("Match Confidence", f"{confidence:.1f}%")
                st.progress(min(1.0, confidence / 100))
            if distance is not None:
                st.caption(f"KNN Euclidean Distance: `{distance:.3f}`")

            st.write("---")
            st.success("✅ Database updated: Case flipped to **Found**")

        with col_pub:
            st.markdown("##### 👁️ Public Citizen Sighting")
            pub_img_path = f"./resources/{public_case_id}.jpg"
            if os.path.exists(pub_img_path):
                st.image(pub_img_path, width=160)
            else:
                st.caption("No sighting image found")

            if pub_details:
                st.write(f"**Sighted Location:** {pub_details[0] or 'N/A'}")
                st.write(f"**Submitted By:** {pub_details[1] or 'Anonymous'}")
                st.write(f"**Reporter Mobile:** {pub_details[2] or 'N/A'}")
                if pub_details[3]:
                    st.write(f"**Features / Notes:** {pub_details[3]}")

        db_queries.update_found_status(registered_case_id, public_case_id)

        # Send email to complainant if configured
        sent = emailer.send_match_notification(registered_case_id, case_details)
        if sent:
            st.info(f"📧 Notification sent to {case_details[2]}")

    except Exception as e:
        import traceback

        traceback.print_exc()
        st.error(f"❌ Error rendering match: {str(e)}")


if "login_status" not in st.session_state:
    st.write("You don't have access to this page")

elif st.session_state["login_status"]:
    user = st.session_state.user
    is_admin = st.session_state.get("role", "").lower() == "admin"

    st.title("Check for AI Match")

    if not is_admin:
        st.info("🔒 Only Admins can trigger the matching process.")
    else:
        st.write("Compare open missing person cases against crowdsourced citizen sightings using K-Nearest Neighbors facial mesh comparison.")

        col_slider, col_btn = st.columns([3, 1])

        with col_slider:
            threshold = st.slider(
                "Matching Sensitivity (KNN Distance Threshold)",
                min_value=0.5,
                max_value=5.0,
                value=3.0,
                step=0.1,
                help="Lower values enforce stricter geometric matching. Higher values allow matching across differing angles and lighting.",
            )
            if threshold < 2.0:
                st.caption("🔒 **Strict Match Mode:** High confidence, minimizes false positives.")
            elif threshold <= 3.5:
                st.caption("⚖️ **Balanced Mode:** Recommended default for diverse photo angles.")
            else:
                st.caption("🔍 **Exploratory Mode:** Catches low-res, angled, or partial faces.")

        with col_btn:
            st.write("")
            st.write("")
            refresh_bt = st.button("🔄 Match Cases", type="primary", use_container_width=True)

        st.write("---")

        if refresh_bt:
            with st.spinner("Training model & comparing 1,404-dimensional facial vectors..."):
                train_result = train_model.train(user, is_admin=is_admin)
                matched_ids = match_algo.match(distance_threshold=threshold)

                if matched_ids["status"]:
                    if not matched_ids["result"]:
                        st.info("ℹ️ No sightings matched the current sensitivity threshold. Try adjusting the slider.")
                    else:
                        match_count = sum(len(v) for v in matched_ids["result"].values())
                        st.success(f"🎉 Found {match_count} confirmed match(es)!")

                        for matched_id, submitted_cases in matched_ids["result"].items():
                            for submitted_case in submitted_cases:
                                if isinstance(submitted_case, tuple):
                                    submitted_case_id, dist = submitted_case
                                    conf = confidence_from_distance(dist, threshold=threshold)
                                else:
                                    submitted_case_id = submitted_case
                                    dist = None
                                    conf = None

                                case_viewer(matched_id, submitted_case_id, conf, dist)
                else:
                    st.info(f"ℹ️ {matched_ids.get('message', 'No open cases or sightings available to match.')}")

        st.write("")
        with st.expander("🛠️ Demo Reset: Reset Cases to 'Not Found'"):
            st.caption("Use this button during live demos to reset case statuses back to **Not Found** so you can re-run and demonstrate the AI matching pipeline.")
            if st.button("Reset All Cases to Active (NF)", key="reset_demo_statuses"):
                from sqlmodel import Session, select
                from pages.helper.data_models import RegisteredCases, PublicSubmissions

                with Session(db_queries.engine) as session:
                    for c in session.exec(select(RegisteredCases)).all():
                        c.status = "NF"
                        c.matched_with = ""
                        session.add(c)
                    for s in session.exec(select(PublicSubmissions)).all():
                        s.status = "NF"
                        session.add(s)
                    session.commit()
                st.success("✅ Case statuses reset to 'Not Found'! You can run matching again.")
                st.rerun()

else:
    st.write("You don't have access to this page")
