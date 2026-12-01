"""Synthetic Helios tool catalogs: sizes 10/50/200, distractors, degraded variant."""
import copy
CORE = [
    ("send_email","Send an email message to recipients with subject and body",["to","subject","body"],"Send an email message to the recipients with a subject line about the project update"),
    ("archive_email","Archive an email message into a folder for storage",["message_id","folder"],"Archive this email message into a folder for long term storage"),
    ("create_calendar_event","Create a calendar event with start time and attendees",["title","start","attendees"],"Create a calendar event with a start time and invited attendees tomorrow"),
    ("upload_file","Upload a file from local storage into the workspace destination",["path","destination"],"Upload a file from local storage into the workspace destination"),
    ("search_documents","Search documents in the workspace by keywords",["query"],"Search the documents in the workspace using these contract keywords"),
    ("translate_text","Translate text from one language to another language",["text","target_language"],"Translate this text from English into another target language"),
    ("create_invoice","Create an invoice for a customer with line items",["customer","items"],"Create an invoice for the customer including all the line items"),
    ("refund_payment","Refund a payment back to the original payment method",["payment_id"],"Refund this payment back to the original payment method used"),
    ("schedule_meeting","Schedule a meeting and invite participants at a time",["participants","time"],"Schedule a meeting at a set time and invite all the participants"),
    ("export_report","Export a report as a downloadable file in a format",["report_id","format"],"Export the report in the chosen format as a downloadable file"),
]
DISTRACTORS = [
    ("send_email_draft","Save a draft email message without sending it",["to","body"]),
    ("send_email_template","Send an email using a saved template message",["template_id","to"]),
    ("archive_email_rule","Create a rule that automatically archives email messages",["rule"]),
    ("create_calendar_reminder","Create a calendar reminder notification for an event",["event_id"]),
    ("upload_folder","Upload an entire folder of files to the workspace",["folder_path"]),
    ("search_files","Search files in the workspace by file name",["filename"]),
    ("translate_document","Translate an entire document file into another language",["document_id","target_language"]),
    ("create_receipt","Create a receipt document for a completed purchase",["purchase_id"]),
    ("refund_request","Submit a request asking for a payment refund review",["payment_id","reason"]),
    ("export_csv","Export tabular data as a CSV spreadsheet file",["data_id"]),
    ("send_sms_message","Send a short text message to a phone recipient",["phone","body"]),
    ("archive_document","Archive a document file into a storage folder",["document_id","folder"]),
    ("delete_calendar_event","Delete a calendar event and notify its attendees",["event_id"]),
    ("download_file","Download a file from the workspace to local storage",["file_id"]),
    ("search_email","Search email messages in the mailbox by keywords",["query"]),
    ("summarize_text","Summarize a long text passage into a shorter text",["text"]),
    ("pay_invoice","Pay an outstanding invoice amount for a customer",["invoice_id"]),
    ("charge_payment","Charge a payment to a saved payment method",["amount","method"]),
    ("cancel_meeting","Cancel a scheduled meeting and notify participants",["meeting_id"]),
    ("import_report","Import report data from an uploaded file into a report",["file_id"]),
]
def _tool(name, desc, params):
    return {"name": name, "description": desc, "params": list(params)}
def build_catalog(size, degraded=False):
    if size not in (10,50,200):
        raise ValueError("size must be 10, 50 or 200")
    core = [_tool(n,d,p) for n,d,p,_ in CORE]
    if size >= 50:
        # Distractors precede core tools: with stable score-sorted ranking, an
        # exact score tie resolves in catalog order — a real, stated hazard of
        # near-name catalogs, not hidden magic.
        tools = [_tool(n,d,p) for n,d,p in DISTRACTORS] + core
    else:
        tools = core
    filler_needed = size - len(tools)
    for i in range(filler_needed):
        tools.append(_tool(f"helios_tool_{i+1:03d}", f"Perform Helios workspace operation number {i+1} for general management", ["input"]))
    if degraded:
        tools = copy.deepcopy(tools)
        for t in tools:
            # vague one-word description: first noun-ish word of name
            t["description"] = t["name"].split("_")[-1].capitalize() + "."
    return tools
def queries():
    return [{"query": q, "correct_tool": n} for n,_,_,q in CORE]
