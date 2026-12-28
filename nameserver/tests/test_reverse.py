"""Offline checks for the signed IPv6 reverse zone and router records."""

import ipaddress
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "configuration"
sys.path.insert(0, str(CONFIG))

import configure
import records
from zonefiles import load_declaration


class ReverseZoneTests(unittest.TestCase):
    def setUp(self):
        self.dns01 = json.loads((CONFIG / "dns01.json").read_text())
        self.authority = json.loads((CONFIG / "authoritative.json").read_text())
        self.declaration = load_declaration(CONFIG, ROOT / "zones")
        self.reverse = "f.f.0.1.0.8.9.6.0.a.2.ip6.arpa"

    def test_ptr_matches_router_addresses(self):
        zones = {zone["zone"]: zone["records"] for zone in self.declaration["zones"]}
        addresses = {
            ipaddress.ip_address(r["data"]["ipAddress"]).reverse_pointer: r["name"]
            for r in zones["as218822.net"] if r["type"] == "AAAA"
            and r["name"] in {"core.as218822.net", "gre-gateway.as218822.net"}
        }
        self.assertEqual(len(addresses), 2)
        self.assertEqual({r["name"]: r["data"]["ptrName"] for r in zones[self.reverse]}, addresses)

    def test_reverse_is_signed_without_dns01_access(self):
        client = Mock()
        client.post.return_value = {"token": "test"}
        with (
            patch.object(configure, "reconcile"),
            patch.object(configure, "reconcile_dns01") as grant,
            patch.object(configure, "ensure_primary_zones") as ensure,
            patch.object(configure, "reconcile_authoritative") as sign,
        ):
            configure.configure(client, {}, "test", self.dns01, self.authority)
        self.assertNotIn(self.reverse, grant.call_args.args[1]["zones"])
        self.assertEqual(ensure.call_args.args[2][self.reverse], "cluster-catalog.pmh.codes")
        self.assertIn(self.reverse, sign.call_args.args[1])

    def test_missing_catalog_prevents_standalone_creation(self):
        client = Mock()
        client.post.return_value = {"response": {"zones": []}}
        with self.assertRaisesRegex(RuntimeError, "catalog is unavailable"):
            configure.ensure_primary_zones(client, [self.reverse], self.authority["reverseZoneCatalogs"])
        client.post.assert_called_once_with("zones/list")

    def test_gateway_transport_does_not_advertise_https(self):
        ech = json.loads((CONFIG / "ech.json").read_text())
        zones = [zone["zone"] for zone in self.declaration["zones"]]
        with patch.object(records, "reconcile") as apply:
            records.reconcile_ech(None, ech, self.declaration, zones)
        owners = {r["name"] for zone in apply.call_args.args[1]["zones"] for r in zone["records"]}
        self.assertIn("as218822.net", owners)
        self.assertNotIn("gre-gateway.as218822.net", owners)


if __name__ == "__main__":
    unittest.main()
