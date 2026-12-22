import unittest
from examples.appointment import handler, SLOTS
from examples.edge_recovery import Watchdog
class ExampleTests(unittest.TestCase):
    def test_watchdog(self):
        w = Watchdog()
        self.assertEqual([w.observe(False)["delay_seconds"] for _ in range(3)], [1,2,4])
        self.assertEqual(w.observe(False)["action"], "escalate")
        w.observe(True)
        self.assertEqual(w.observe(False)["delay_seconds"], 1)
    def test_missing(self):
        self.assertEqual(handler({"sessionState":{"intent":{"name":"Reschedule","slots":{}}}})
                        ["sessionState"]["dialogAction"]["slotToElicit"], "AppointmentId")
    def test_confirmation(self):
        SLOTS["A100"] = "2027-01-15 10:00"
        event = {"sessionState":{"intent":{"name":"Reschedule","slots":{
            k:{"value":{"interpretedValue":v}} for k,v in
            {"AppointmentId":"A100","Date":"2027-01-16","Time":"09:00"}.items()}}}}
        self.assertEqual(handler(event)["sessionState"]["dialogAction"]["type"], "ConfirmIntent")
        self.assertEqual(SLOTS["A100"], "2027-01-15 10:00")
        event["sessionState"]["intent"]["confirmationState"] = "Confirmed"
        self.assertEqual(handler(event)["sessionState"]["intent"]["state"], "Fulfilled")
        self.assertEqual(SLOTS["A100"], "2027-01-16 09:00")
