"""Video Knowledge Library: immutable B2 raw DOCX archive with readable exports."""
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
DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _safe_name(value):
    value = re.sub(r"[^A-Za-z0-9._-]+", "_", str(value or "").strip())
    return value.strip("._")[:100] or "transcript"


def _read_docx_text(payload):
    doc = Document(BytesIO(payload))
    chunks = [p.text for p in doc.paragraphs if p.text.strip()]
    for table in doc.tables:
        for row in table.rows:
            chunks.append(" | ".join(cell.text for cell in row.cells))
    return "\n".join(chunks)


def _list_all(client, bucket):
    items = []
    paginator = client.get_paginator("list_objects_v2")
    for page in paginator.paginate(Bucket=bucket, Prefix=ROOT_PREFIX):
        items.extend(page.get("Contents", []))
    return sorted(items, key=lambda x: x.get("LastModified"), reverse=True)


def render_video_knowledge_library():
    st.title("📚 Video Knowledge Library")
    st.caption(
        "Raw transcripts are archived unchanged in Backblaze B2. The DOCX filename is used "
        "as the video title; retrieved text can be exported for ChatGPT analysis."
    )

    client, bucket = r2_client()
    if client is None:
        st.error("B2 connection is not configured. Add B2_KEY_ID, B2_APPLICATION_KEY, "
                 "B2_BUCKET and B2_ENDPOINT_URL in Streamlit Secrets.")
        return

    st.subheader("Upload original transcript")
    st.caption("The uploaded DOCX is stored byte-for-byte. Its filename becomes the title.")
    with st.form("vkl_upload_form", clear_on_submit=True):
        video_url = st.text_input("YouTube URL (optional)")
        language = st.text_input("Transcript language (e.g. Hindi, English, Bangla)")
        uploaded = st.file_uploader("Original transcript DOCX", type=["docx"])
        confirmed = st.checkbox("I confirm this is the complete raw transcript and must remain unchanged.")
        submit = st.form_submit_button("Save Raw Transcript", type="primary")

    if submit:
        if not uploaded:
            st.error("Please select a DOCX file.")
        elif not confirmed:
            st.error("Please confirm the raw transcript.")
        else:
            try:
                data = uploaded.getvalue()
                _read_docx_text(data)  # readability check; original bytes are not modified
                now = datetime.now(timezone.utc)
                filename = PurePosixPath(uploaded.name).name
                title = PurePosixPath(filename).stem
                key = (RAW_PREFIX + now.strftime("%Y%m%dT%H%M%SZ") + "_"
                       + uuid.uuid4().hex[:10] + "_" + _safe_name(title) + ".docx")
                client.put_object(
                    Bucket=bucket, Key=key, Body=data, ContentType=DOCX_MIME,
                    Metadata={
                        "video_title": title[:500],
                        "video_url": video_url[:1500],
                        "language": language[:100],
                        "uploaded_utc": now.isoformat(),
                        "source_filename": filename[:500],
                        "record_type": "raw_transcript",
                    },
                )
                st.success("Raw Transcript successfully saved to Backblaze B2.")
                st.write("Video title:", title)
                st.code(key)
            except Exception as exc:
                st.error(f"Upload failed: {exc}")

    st.divider()
    st.subheader("Retrieve, read and export from B2")
    try:
        all_objects = [x for x in _list_all(client, bucket) if not x["Key"].endswith("/")]
        # Include DOCX files anywhere under the library root, including manually
        # uploaded files in the root instead of the designated raw subfolder.
        objects = [x for x in all_objects if x["Key"].lower().endswith(".docx")]
        if not objects:
            st.warning("Video_Knowledge_Library/ ফোল্ডারের ভিতরে কোনো DOCX পাওয়া যায়নি।")
            if all_objects:
                st.write("এই Library folder-এ পাওয়া object key-গুলো:")
                st.code("\n".join(x["Key"] for x in all_objects[:100]))
            else:
                st.info("B2 connection সফল, কিন্তু Video_Knowledge_Library/ prefix-এ কোনো ফাইল পাওয়া যাচ্ছে না।")
                st.caption("ফাইলটি অন্য bucket, অন্য folder, অথবা folder name-এর uppercase/lowercase ভিন্ন হতে পারে।")
            return

        records = []
        for item in objects:
            key = item["Key"]
            try:
                meta = client.head_object(Bucket=bucket, Key=key).get("Metadata", {})
            except Exception:
                meta = {}
            source_filename = meta.get("source_filename") or PurePosixPath(key).name
            title = PurePosixPath(source_filename).stem
            records.append({
                "Video Title": title,
                "Filename": source_filename,
                "Language": meta.get("language", ""),
                "YouTube URL": meta.get("video_url", ""),
                "Uploaded (UTC)": meta.get("uploaded_utc", ""),
                "Size (KB)": round(item.get("Size", 0) / 1024, 1),
                "B2 Object Key": key,
            })

        st.dataframe(
            [{k: r[k] for k in ("Video Title", "Filename", "Language", "Uploaded (UTC)", "Size (KB)")}
             for r in records],
            use_container_width=True, hide_index=True,
        )
        labels = {
            f'{r["Video Title"]} — {r["Filename"]}': r
            for r in records
        }
        selected_label = st.selectbox("Select a B2 transcript", list(labels))
        selected = labels[selected_label]

        if st.button("Retrieve and Read from B2", type="primary"):
            obj = client.get_object(Bucket=bucket, Key=selected["B2 Object Key"])
            payload = obj["Body"].read()
            extracted = _read_docx_text(payload)
            st.session_state["vkl_payload"] = payload
            st.session_state["vkl_text"] = extracted
            st.session_state["vkl_name"] = selected_label
            st.session_state["vkl_record"] = selected

        if st.session_state.get("vkl_name") == selected_label:
            record = st.session_state["vkl_record"]
            raw_text = st.session_state["vkl_text"]
            st.success("B2 থেকে ফাইল সফলভাবে Retrieve ও Read করা হয়েছে।")
            st.write("**Video Title:**", record["Video Title"])
            st.write("**Source filename:**", record["Filename"])
            if record["YouTube URL"]:
                st.write("**YouTube URL:**", record["YouTube URL"])
            if record["Language"]:
                st.write("**Language:**", record["Language"])

            st.text_area("Transcript preview (read-only)", value=raw_text, height=420)
            header = (
                f'VIDEO TITLE: {record["Video Title"]}\n'
                f'SOURCE FILE: {record["Filename"]}\n'
                f'YOUTUBE URL: {record["YouTube URL"]}\n'
                f'LANGUAGE: {record["Language"]}\n'
                f'B2 OBJECT KEY: {record["B2 Object Key"]}\n'
                f'NOTE: Extracted copy for analysis. Original DOCX in B2 is unchanged.\n'
                + "=" * 72 + "\n\n"
            )
            st.download_button(
                "Download transcript as TXT (ChatGPT-ready)",
                data=(header + raw_text).encode("utf-8"),
                file_name=_safe_name(record["Video Title"]) + "_transcript.txt",
                mime="text/plain",
            )
            st.download_button(
                "Download original DOCX (unchanged)",
                data=st.session_state["vkl_payload"],
                file_name=record["Filename"],
                mime=DOCX_MIME,
            )
            st.caption(
                "ChatGPT-তে বিশ্লেষণের জন্য TXT বা DOCX ডাউনলোড করে এই চ্যাটে attach করুন। "
                "এই অ্যাপ B2 থেকে ফাইল পড়ে export করে; এটি নিজে থেকে ChatGPT-তে ফাইল পাঠায় না।"
            )
    except Exception as exc:
        st.error(f"B2 থেকে ফাইল list/read করা যায়নি: {exc}")


render_video_knowledge_library()
