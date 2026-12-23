"""Video Knowledge Library page for immutable raw DOCX transcripts stored in Backblaze B2."""
from datetime import datetime, timezone
from io import BytesIO
from pathlib import PurePosixPath
import re
import uuid

import streamlit as st
from docx import Document

from storage import r2_client

ROOT_PREFIX = "Video_Knowledge_Library/"
RAW_PREFIX = ROOT_PREFIX + "01_Raw_Transcripts/"


def _safe_name(value):
    value = re.sub(r"[^A-Za-z0-9._-]+", "_", str(value or "").strip())
    return value.strip("._")[:100] or "transcript"


def _read_docx_text(payload):
    doc = Document(BytesIO(payload))
    chunks = [p.text for p in doc.paragraphs if p.text]
    for table in doc.tables:
        for row in table.rows:
            chunks.append(" | ".join(cell.text for cell in row.cells))
    return "\n".join(chunks)


def render_video_knowledge_library():
    st.title("📚 Video Knowledge Library")
    st.caption(
        "Raw video transcript archive for Technical Points Engine and Trading Strategy research. "
        "Original DOCX files are stored unchanged in Backblaze B2."
    )

    client, bucket = r2_client()
    if client is None:
        st.error(
            "Backblaze B2 connection is not configured. Add B2_KEY_ID, "
            "B2_APPLICATION_KEY, B2_BUCKET and B2_ENDPOINT_URL to Streamlit Secrets."
        )
        st.info(
            "Use the existing bucket. The app stores raw files under "
            "Video_Knowledge_Library/01_Raw_Transcripts/."
        )
        return

    st.subheader("Upload a raw transcript")
    st.caption("Upload the original DOCX. This page does not edit or replace the uploaded file.")
    with st.form("vkl_upload_form", clear_on_submit=True):
        title = st.text_input("Video title", placeholder="Video title")
        video_url = st.text_input("YouTube URL (optional)")
        language = st.text_input("Transcript language", placeholder="Hindi / English / Bangla")
        uploaded = st.file_uploader("Original transcript DOCX", type=["docx"])
        confirmed = st.checkbox("I confirm this is the complete raw transcript and should be archived unchanged.")
        submit = st.form_submit_button("Save Raw Transcript", type="primary")

    if submit:
        if not uploaded:
            st.error("Please select a DOCX file.")
        elif not confirmed:
            st.error("Please confirm that this is the complete raw transcript.")
        else:
            try:
                data = uploaded.getvalue()
                # Validate DOCX readability without changing the source bytes.
                _read_docx_text(data)
                now = datetime.now(timezone.utc)
                base = _safe_name(title or PurePosixPath(uploaded.name).stem)
                key = (
                    RAW_PREFIX
                    + now.strftime("%Y%m%dT%H%M%SZ")
                    + "_"
                    + uuid.uuid4().hex[:10]
                    + "_"
                    + base
                    + ".docx"
                )
                metadata = {
                    "video_title": (title or uploaded.name)[:500],
                    "video_url": video_url[:1500],
                    "language": language[:100],
                    "uploaded_utc": now.isoformat(),
                    "source_filename": uploaded.name[:500],
                    "record_type": "raw_transcript",
                }
                client.put_object(
                    Bucket=bucket,
                    Key=key,
                    Body=data,
                    ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    Metadata=metadata,
                )
                st.success("Raw Transcript archived successfully.")
                st.code(key)
                st.caption("A unique object key is used; existing raw files are never overwritten.")
            except Exception as exc:
                st.error(f"Upload failed: {exc}")

    st.divider()
    st.subheader("Stored Raw Transcripts")
    try:
        response = client.list_objects_v2(Bucket=bucket, Prefix=RAW_PREFIX)
        objects = response.get("Contents", [])
        objects.sort(key=lambda item: item.get("LastModified"), reverse=True)
        if not objects:
            st.info("No Raw Transcript DOCX files found in this folder yet.")
            return

        rows = []
        for item in objects:
            key = item["Key"]
            if key.endswith("/"):
                continue
            try:
                head = client.head_object(Bucket=bucket, Key=key)
                meta = head.get("Metadata", {})
            except Exception:
                meta = {}
            rows.append({
                "Video Title": meta.get("video_title") or PurePosixPath(key).name,
                "Language": meta.get("language", ""),
                "Uploaded (UTC)": meta.get("uploaded_utc", ""),
                "File Size (KB)": round(item.get("Size", 0) / 1024, 1),
                "B2 Object Key": key,
            })

        if not rows:
            st.info("No transcript files found.")
            return

        st.dataframe(rows, use_container_width=True, hide_index=True)
        labels = {f'{r["Video Title"]} — {r["B2 Object Key"].split("/")[-1]}': r for r in rows}
        selected_label = st.selectbox("Select a transcript to retrieve", list(labels))
        selected = labels[selected_label]
        if st.button("Retrieve and Read Selected Transcript"):
            obj = client.get_object(Bucket=bucket, Key=selected["B2 Object Key"])
            payload = obj["Body"].read()
            text = _read_docx_text(payload)
            st.session_state["vkl_selected_raw_docx"] = payload
            st.session_state["vkl_selected_raw_text"] = text
            st.session_state["vkl_selected_raw_name"] = selected_label
        if st.session_state.get("vkl_selected_raw_name") == selected_label:
            st.text_area(
                "Retrieved transcript text (read-only preview)",
                value=st.session_state.get("vkl_selected_raw_text", ""),
                height=360,
            )
            st.download_button(
                "Download original DOCX",
                data=st.session_state.get("vkl_selected_raw_docx", b""),
                file_name=PurePosixPath(selected["B2 Object Key"]).name,
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
            st.caption(
                "The preview is extracted for reading. The archived DOCX remains unchanged. "
                "To analyse it in ChatGPT, use the download/export workflow and provide the retrieved content."
            )
    except Exception as exc:
        st.error(f"Could not list or read B2 objects: {exc}")


render_video_knowledge_library()
