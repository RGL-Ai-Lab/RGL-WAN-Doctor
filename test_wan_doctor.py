import unittest
from unittest.mock import patch
from wan_doctor import classify, sample

class Tests(unittest.TestCase):
    def case(self, local=True, hops=True, online=True, failures=0, routed=True, dns=True, upstream="192.0.2.2"):
        return classify("192.0.2.1",upstream,routed,local,[{1:"192.0.2.1",2:"192.0.2.2"}] if hops else [{}],[{"ok":online}],failures,dns)
    def test_online(self): self.assertEqual(self.case()["internet"],"ONLINE")
    def test_silent_gateway(self): self.assertEqual(self.case(hops=False)["upstream"],"UNCONFIRMED")
    def test_single_failure(self): self.assertEqual(self.case(online=False,failures=1)["internet"],"CHECKING")
    def test_confirmed_probe_failure(self): self.assertEqual(self.case(online=False,failures=2)["internet"],"PROBES_FAILED")
    def test_no_local_response(self): self.assertEqual(self.case(local=False,hops=False,online=False,failures=2)["router"],"UNREACHABLE")
    def test_dns(self): self.assertIn("name resolution",self.case(dns=False)["diagnosis"])
    def test_unknown_route(self): self.assertEqual(self.case(routed=False)["internet"],"UNKNOWN")
    def test_optional_upstream(self): self.assertEqual(self.case(hops=False,upstream=None)["upstream"],"UNCONFIRMED")
    def test_routing_fail_closed(self):
        with patch("wan_doctor.route",return_value=False),patch("wan_doctor.tcp") as probe:
            self.assertEqual(sample("192.0.2.1",None,["203.0.113.1"],443,"example.com")["internet"],"UNKNOWN")
            probe.assert_not_called()
    def test_repeat(self):
        with patch("wan_doctor.route",return_value=True),patch("wan_doctor.ping",return_value=True),patch("wan_doctor.trace",return_value={}),patch("wan_doctor.tcp",return_value={"ok":False}),patch("wan_doctor.dns",return_value=None),patch("wan_doctor.time.sleep"):
            self.assertEqual(sample("192.0.2.1",None,["203.0.113.1"],443,"example.com")["samples_failed"],2)

if __name__ == "__main__": unittest.main()
