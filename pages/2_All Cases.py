import os
import base64
import importlib
import streamlit as st
import streamlit.components.v1 as components
import pandas as pd
from sqlmodel import Session, select

from pages.helper import db_queries, emailer
from pages.helper.data_models import RegisteredCases

# Ensure newly added query functions are refreshed even if Streamlit was already running
try:
    importlib.reload(db_queries)
except Exception:
    pass

PAGE_SIZE = 10


def _fetch_full_registered_case(case_id: str):
    """Safely fetch full RegisteredCases row with inline fallback."""
    try:
        if hasattr(db_queries, "get_registered_case_full"):
            return db_queries.get_registered_case_full(case_id)
    except Exception:
        pass
    try:
        with Session(db_queries.engine) as session:
            return session.exec(
                select(RegisteredCases).where(RegisteredCases.id == case_id)
            ).first()
    except Exception:
        return None


def generate_flyer_html(case_obj, image_path: str = None) -> str:
    """Generate a clean, printable official police-style Missing Person Notice HTML."""
    img_b64 = ""
    if image_path and os.path.exists(image_path):
        try:
            with open(image_path, "rb") as f:
                img_b64 = base64.b64encode(f.read()).decode("utf-8")
        except Exception:
            pass

    img_tag = (
        f'<img src="data:image/jpeg;base64,{img_b64}" style="width:190px; height:230px; object-fit:cover; border:3px solid #b71c1c; border-radius:8px;" />'
        if img_b64
        else '<div style="width:190px; height:230px; border:2px dashed #999; display:flex; align-items:center; justify-content:center; color:#777; font-size:13px; text-align:center;">No Photo Available</div>'
    )

    status_str = "FOUND" if case_obj.status == "F" else "ACTIVE SEARCH"
    status_bg = "#27ae60" if case_obj.status == "F" else "#b71c1c"

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>MISSING PERSON - {case_obj.name}</title>
<style>
    @media print {{
        body {{ margin: 0; padding: 0; background: #fff; }}
        .no-print {{ display: none; }}
        .poster {{ box-shadow: none !important; border: 3px solid #b71c1c !important; }}
    }}
    body {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif;
        background: #f4f6f8;
        padding: 16px;
        color: #222;
        margin: 0;
    }}
    .poster {{
        max-width: 620px;
        margin: 0 auto;
        background: #ffffff;
        border: 4px solid #b71c1c;
        border-radius: 12px;
        box-shadow: 0 4px 18px rgba(0,0,0,0.12);
        overflow: hidden;
    }}
    .header {{
        background: #b71c1c;
        color: #ffffff;
        text-align: center;
        padding: 16px 12px;
    }}
    .header h1 {{
        margin: 0;
        font-size: 28px;
        letter-spacing: 2px;
        text-transform: uppercase;
        font-weight: 800;
    }}
    .header p {{
        margin: 4px 0 0 0;
        font-size: 13px;
        letter-spacing: 1px;
        opacity: 0.9;
    }}
    .content {{
        padding: 20px;
    }}
    .photo-row {{
        display: flex;
        gap: 18px;
        align-items: center;
        margin-bottom: 16px;
        border-bottom: 2px solid #eee;
        padding-bottom: 16px;
    }}
    .info-table {{
        width: 100%;
        border-collapse: collapse;
        font-size: 14px;
    }}
    .info-table td {{
        padding: 7px 8px;
        border-bottom: 1px solid #f0f0f0;
    }}
    .info-table td.label {{
        font-weight: 700;
        color: #555;
        width: 34%;
    }}
    .info-table td.value {{
        color: #111;
    }}
    .alert-box {{
        background: #fff8e1;
        border-left: 4px solid #ffa000;
        padding: 12px 14px;
        margin-top: 14px;
        font-size: 13.5px;
        line-height: 1.4;
    }}
    .footer {{
        background: #263238;
        color: #ffffff;
        text-align: center;
        padding: 12px;
        font-size: 12px;
    }}
</style>
</head>
<body>
<div class="poster">
    <div class="header">
        <h1>MISSING PERSON</h1>
        <p>OFFICIAL LAW ENFORCEMENT & PUBLIC ASSISTANCE NOTICE</p>
    </div>
    <div class="content">
        <div class="photo-row">
            <div>{img_tag}</div>
            <div style="flex:1;">
                <h2 style="margin:0 0 6px 0; color:#b71c1c; font-size:24px;">{case_obj.name}</h2>
                <p style="margin:3px 0; font-size:15px;"><strong>Age:</strong> {case_obj.age or 'Unknown'}</p>
                <p style="margin:3px 0; font-size:15px;"><strong>City:</strong> {case_obj.city or 'N/A'}</p>
                <p style="margin:3px 0; font-size:15px;"><strong>Status:</strong> <span style="background:{status_bg}; color:#fff; padding:2px 8px; border-radius:10px; font-size:12px; font-weight:600;">{status_str}</span></p>
            </div>
        </div>
        <table class="info-table">
            <tr><td class="label">Father's Name:</td><td class="value">{case_obj.father_name or 'N/A'}</td></tr>
            <tr><td class="label">Last Seen At:</td><td class="value">{case_obj.last_seen or 'N/A'}</td></tr>
            <tr><td class="label">Home Address:</td><td class="value">{case_obj.address or 'N/A'}</td></tr>
            <tr><td class="label">Identifying Marks:</td><td class="value">{case_obj.birth_marks or 'None reported'}</td></tr>
            <tr><td class="label">Description / Clothes:</td><td class="value">{case_obj.description or 'None reported'}</td></tr>
            <tr><td class="label">Date Reported:</td><td class="value">{str(case_obj.submitted_on)[:10] if case_obj.submitted_on else 'N/A'}</td></tr>
        </table>
        <div class="alert-box">
            <strong>IF SIGHTED OR IN POSSESSION OF INFORMATION:</strong><br>
            Please contact complainant/family immediately at: <strong>{case_obj.complainant_mobile or 'Local Police Station'}</strong> or dial National Emergency Helpline <strong>112 / 100</strong>.
        </div>
    </div>
    <div class="footer">
        Case Reference ID: <strong>{case_obj.id}</strong> &nbsp;|&nbsp; Missing Person Identification System
    </div>
</div>
</body>
</html>"""
    return html


def _reset_page(key: str):
    """Reset pagination when filters change."""
    st.session_state[key] = 0


# ── Case viewers ─────────────────────────────────────────────────────────────


def case_viewer(case, is_admin: bool = False):
    case = list(case)
    case_id = case.pop(0)  # index 0 → id

    matched_with_id = ""
    try:
        matched_with_id = case.pop(-1) or ""  # last item → matched_with
        matched_with_id = matched_with_id.replace("{", "").replace("}", "").strip()
    except Exception:
        matched_with_id = ""

    matched_with_details = None
    if matched_with_id:
        matched_with_details = db_queries.get_public_case_detail(matched_with_id)

    # remaining: [name, age, status, last_seen]
    data_col, image_col, matched_col = st.columns([3, 1, 2])

    status_value = None
    for label, value in zip(["Name", "Age", "Status", "Last Seen"], case):
        if value == "F":
            status_value = "F"
            value = "Found"
        elif value == "NF":
            value = "Not Found"
        data_col.write(f"**{label}:** {value}")

    try:
        image_col.image(
            "./resources/" + str(case_id) + ".jpg",
            width=120,
            use_container_width=False,
        )
    except Exception:
        image_col.caption("No image")

    if matched_with_details:
        matched_col.write(f"**Location:** {matched_with_details[0][0]}")
        matched_col.write(f"**Submitted By:** {matched_with_details[0][1]}")
        matched_col.write(f"**Mobile:** {matched_with_details[0][2]}")
        matched_col.write(f"**Birth Marks:** {matched_with_details[0][3]}")

    # ── Printable Missing Person Flyer / Notice ──────────────────────────────
    with st.expander("📄 Generate Missing Person Notice / Flyer"):
        full_case = _fetch_full_registered_case(case_id)
        if full_case:
            img_path = f"./resources/{case_id}.jpg"
            flyer_html = generate_flyer_html(full_case, img_path)

            col_dl, col_note = st.columns([1, 2])
            with col_dl:
                st.download_button(
                    label="💾 Download Notice (HTML)",
                    data=flyer_html,
                    file_name=f"MISSING_{full_case.name.replace(' ', '_')}_{case_id[:8]}.html",
                    mime="text/html",
                    key=f"flyer_dl_{case_id}",
                    type="primary",
                )
            with col_note:
                st.caption(
                    "Open downloaded file in any browser and press `Cmd+P` / `Ctrl+P` to print or save as PDF."
                )

            components.html(flyer_html, height=500, scrolling=True)

    # Admin: resend notification email for Found cases
    if is_admin and status_value == "F":
        if st.button("📧 Send Notification Email", key=f"email_{case_id}"):
            case_detail_rows = db_queries.get_registered_case_detail(case_id)
            if case_detail_rows:
                sent = emailer.send_match_notification(case_id, case_detail_rows[0])
                if sent:
                    complainant_email = (
                        case_detail_rows[0][2] if len(case_detail_rows[0]) > 2 else None
                    )
                    st.success(
                        f"✅ Email sent to {complainant_email or 'configured address'}."
                    )
                else:
                    st.warning("⚠️ Email could not be sent. Check SMTP configuration.")

    # Admin: Edit / Delete
    if is_admin:
        with st.expander("✏️ Edit / Delete"):
            with st.form(key=f"edit_{case_id}"):
                new_name = st.text_input("Name", value=case[0] if case else "")
                new_last_seen = st.text_input(
                    "Last Seen", value=case[3] if len(case) > 3 else ""
                )
                save_btn = st.form_submit_button("💾 Save Changes")
                if save_btn:
                    db_queries.update_registered_case(
                        case_id, {"name": new_name, "last_seen": new_last_seen}
                    )
                    st.success("Updated!")
                    st.rerun()

            confirm = st.checkbox(
                "I confirm I want to permanently delete this case",
                key=f"del_confirm_{case_id}",
            )
            if st.button("🗑️ Delete Case", key=f"del_{case_id}", type="primary"):
                if confirm:
                    db_queries.delete_registered_case(case_id)
                    st.success("Case deleted!")
                    st.rerun()
                else:
                    st.warning("Please tick the confirmation box first.")

    st.write("---")


def public_case_viewer(case: list) -> None:
    case = list(case)
    case_id = str(case.pop(0))

    data_col, image_col, _ = st.columns(3)
    for label, value in zip(
        ["Status", "Location", "Mobile", "Birth Marks", "Submitted on", "Submitted by"],
        case,
    ):
        if label == "Status":
            value = "Found" if value == "F" else "Not Found"
        data_col.write(f"**{label}:** {value}")

    try:
        image_col.image(
            "./resources/" + case_id + ".jpg",
            width=120,
            use_container_width=False,
        )
    except Exception:
        image_col.caption("No image")

    st.write("---")


# ── Pagination helper ─────────────────────────────────────────────────────────


def paginate(items: list, page_key: str):
    """Return the current page slice and render Prev / Next controls."""
    total = len(items)
    total_pages = max(1, (total + PAGE_SIZE - 1) // PAGE_SIZE)
    page = st.session_state.get(page_key, 0)
    page = max(0, min(page, total_pages - 1))
    st.session_state[page_key] = page

    paginated = items[page * PAGE_SIZE : (page + 1) * PAGE_SIZE]

    def render_controls():
        col_prev, col_info, col_next = st.columns([1, 3, 1])
        if col_prev.button("◀ Prev", disabled=page == 0, key=f"{page_key}_prev"):
            st.session_state[page_key] = page - 1
            st.rerun()
        col_info.markdown(
            f"<div style='text-align:center; padding-top:6px'>Page {page + 1} of {total_pages} &nbsp;·&nbsp; {total} record(s)</div>",
            unsafe_allow_html=True,
        )
        if col_next.button(
            "Next ▶", disabled=page >= total_pages - 1, key=f"{page_key}_next"
        ):
            st.session_state[page_key] = page + 1
            st.rerun()

    return paginated, render_controls


# ── Main page ─────────────────────────────────────────────────────────────────

if "login_status" not in st.session_state:
    st.write("You don't have access to this page")

elif st.session_state["login_status"]:
    user = st.session_state.user
    is_admin = st.session_state.get("role", "").lower() == "admin"

    st.title("View Submitted Cases")

    # ── Filters ──────────────────────────────────────────────────────────────
    filter_col, search_col, date_col = st.columns([2, 3, 2])

    status = filter_col.selectbox(
        "Filter by Status",
        options=["All", "Not Found", "Found", "Public Cases"],
        on_change=_reset_page,
        args=("page_reg",),
    )

    search_name = search_col.text_input(
        "🔍 Search by Name",
        placeholder="Type a name to filter…",
        on_change=_reset_page,
        args=("page_reg",),
    )

    date_filter = date_col.date_input("Filter by Date (on or after)", value=None)

    st.write("---")

    # ── Public Cases view ────────────────────────────────────────────────────
    if status == "Public Cases":
        cases_data = list(db_queries.fetch_public_cases(False, status))

        if search_name:
            cases_data = [
                c for c in cases_data if search_name.lower() in str(c).lower()
            ]

        if date_filter:
            # submitted_on is at index 5 (0-indexed) in public case tuples
            cases_data = [
                c for c in cases_data if c[5] and str(c[5])[:10] >= str(date_filter)
            ]

        if cases_data:
            df = pd.DataFrame(
                cases_data,
                columns=[
                    "ID",
                    "Status",
                    "Location",
                    "Mobile",
                    "Birth Marks",
                    "Submitted On",
                    "Submitted By",
                ],
            )
            df["Status"] = (
                df["Status"].map({"F": "Found", "NF": "Not Found"}).fillna(df["Status"])
            )
            st.download_button(
                "📥 Download as CSV",
                data=df.to_csv(index=False),
                file_name="public_cases.csv",
                mime="text/csv",
            )

        if not cases_data:
            st.info("No public cases found.")
        else:
            paginated, render_controls = paginate(cases_data, "page_pub")
            for case in paginated:
                public_case_viewer(case)
            render_controls()

    # ── Registered Cases view ─────────────────────────────────────────────────
    else:
        cases_data = list(db_queries.fetch_registered_cases(user, status, is_admin=is_admin))

        if search_name:
            cases_data = [
                c for c in cases_data if search_name.lower() in str(c[1]).lower()
            ]

        if date_filter:
            # Filter registered cases by submitted_on; requires a separate query
            # Use DB-level filtering: re-query with date constraint
            from sqlmodel import Session, select, func
            from pages.helper.db_queries import engine
            from pages.helper.data_models import RegisteredCases
            import datetime

            date_dt = datetime.datetime.combine(date_filter, datetime.time.min)
            with Session(engine) as session:
                q = (
                    select(
                        RegisteredCases.id,
                        RegisteredCases.name,
                        RegisteredCases.age,
                        RegisteredCases.status,
                        RegisteredCases.last_seen,
                        RegisteredCases.matched_with,
                    )
                    .where(RegisteredCases.submitted_on >= date_dt)
                )
                if not is_admin and user:
                    q = q.where(func.lower(RegisteredCases.submitted_by) == user.lower())
                if status != "All":
                    status_filter = "F" if status == "Found" else "NF"
                    q = q.where(RegisteredCases.status == status_filter)
                cases_data = list(session.exec(q).all())

            if search_name:
                cases_data = [
                    c for c in cases_data if search_name.lower() in str(c[1]).lower()
                ]

        if cases_data:
            df = pd.DataFrame(
                cases_data,
                columns=["ID", "Name", "Age", "Status", "Last Seen", "Matched With"],
            )
            df["Status"] = (
                df["Status"].map({"F": "Found", "NF": "Not Found"}).fillna(df["Status"])
            )
            st.download_button(
                "📥 Download as CSV",
                data=df.to_csv(index=False),
                file_name="registered_cases.csv",
                mime="text/csv",
            )

        if not cases_data:
            st.info("No cases found.")
        else:
            paginated, render_controls = paginate(cases_data, "page_reg")
            for case in paginated:
                case_viewer(case, is_admin=is_admin)
            render_controls()

else:
    st.write("You don't have access to this page")
