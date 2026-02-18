import requests
import os
import re
import json

class NagiosManager:
    def __init__(self, base_url="http://localhost/nagios/cgi-bin/status.json", status_file="/var/lib/nagios/status.dat"):
        self.base_url = base_url
        self.status_file = status_file

    def get_status(self):
        """Fetch status from JSON API or fallback to status.dat"""
        try:
            response = requests.get(self.base_url, timeout=2)
            if response.status_code == 200:
                return self._parse_json(response.json())
        except Exception:
            pass
            
        return self.parse_status_dat()

    def _parse_json(self, data):
        """Convert Nagios JSON to a unified format"""
        # Adapt this based on the actual Nagios JSON structure
        # (Assuming it returns a list of hosts and services)
        hosts = []
        services = []
        # Mock logic to transform Nagios JSON if needed
        return {"hosts": hosts, "services": services}

    def parse_status_dat(self):
        """Simple parser for Nagios status.dat file"""
        if not os.path.exists(self.status_file):
            return {"error": "status.dat not found", "hosts": [], "services": []}

        results = {"hosts": [], "services": []}
        try:
            with open(self.status_file, 'r') as f:
                content = f.read()
                
            # Basic parsing of blocks
            host_blocks = re.findall(r'hoststatus \{([\s\S]*?)\}', content)
            for block in host_blocks:
                host_name = re.search(r'host_name=(.*)', block)
                status = re.search(r'current_state=(\d+)', block)
                if host_name and status:
                    results["hosts"].append({
                        "name": host_name.group(1).strip(),
                        "status": "UP" if status.group(1) == "0" else "DOWN"
                    })

            service_blocks = re.findall(r'servicestatus \{([\s\S]*?)\}', content)
            for block in service_blocks:
                host_name = re.search(r'host_name=(.*)', block)
                service_desc = re.search(r'service_description=(.*)', block)
                status = re.search(r'current_state=(\d+)', block)
                if host_name and service_desc and status:
                    state_map = {"0": "OK", "1": "WARNING", "2": "CRITICAL", "3": "UNKNOWN"}
                    results["services"].append({
                        "host": host_name.group(1).strip(),
                        "description": service_desc.group(1).strip(),
                        "status": state_map.get(status.group(1), "UNKNOWN")
                    })
        except Exception as e:
            return {"error": str(e), "hosts": [], "services": []}
            
        return results
