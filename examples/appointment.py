"""Lex V2-shaped local appointment rescheduling simulation."""
SLOTS = {"A100": "2027-01-15 10:00"}
AVAILABLE = {"2027-01-16 09:00", "2027-01-16 11:00"}

def handler(event, context=None):
    intent = event["sessionState"]["intent"]
    slots = intent.get("slots") or {}
    def val(name):
        return ((slots.get(name) or {}).get("value") or {}).get("interpretedValue")
    def answer(action, message, state=None, slot=None):
        dialog = {"type": action}
        if slot: dialog["slotToElicit"] = slot
        outgoing = {**intent}
        if state: outgoing["state"] = state
        return {"sessionState": {"dialogAction": dialog, "intent": outgoing},
                "messages": [{"contentType": "PlainText", "content": message}]}
    for key in ("AppointmentId", "Date", "Time"):
        if not val(key): return answer("ElicitSlot", "Please provide " + key, slot=key)
    ident = val("AppointmentId")
    requested = val("Date") + " " + val("Time")
    if ident not in SLOTS: return answer("Close", "Appointment not found.", "Failed")
    if intent.get("confirmationState") == "Denied":
        return answer("Close", "No changes made.", "Failed")
    if intent.get("confirmationState") != "Confirmed":
        return answer("ConfirmIntent", "Confirm moving your appointment to " + requested + "?")
    if requested not in AVAILABLE: return answer("Close", "Requested demo slot is unavailable.", "Failed")
    SLOTS[ident] = requested
    return answer("Close", "Demo appointment rescheduled.", "Fulfilled")
