import asyncio
import threading
from pysnmp.hlapi.v3arch import (
    SnmpEngine, 
    CommunityData, 
    UdpTransportTarget, 
    ContextData, 
    ObjectType, 
    ObjectIdentity,
    get_cmd,
    walk_cmd
)

class SNMPManager:
    def __init__(self):
        self._lock = threading.Lock()

    def _run_async(self, coro):
        """Helper to run async code in a thread-safe way"""
        with self._lock:
            # Since this is likely called from a QThread, we should be able to 
            # manage the loop for this thread.
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                return loop.run_until_complete(coro)
            finally:
                # Give a tiny moment for any background tasks to settle
                # though pysnmp should be mostly clean after close_dispatcher()
                try:
                    # Run until any pending tasks are potentially handled 
                    # but don't hang.
                    pass 
                finally:
                    loop.close()

    def get_system_info(self, ip, community):
        """
        Récupère les infos système (Description, Uptime, Name).
        """
        # Netoyage des entrées
        ip = str(ip).strip()
        community = str(community).strip()

        async def _get():
            oids = [
                ObjectType(ObjectIdentity("1.3.6.1.2.1.1.1.0")), # sysDescr
                ObjectType(ObjectIdentity("1.3.6.1.2.1.1.3.0")), # sysUpTime
                ObjectType(ObjectIdentity("1.3.6.1.2.1.1.5.0"))  # sysName
            ]
            
            snmpEngine = SnmpEngine()
            try:
                # Format tuple (str, int) explicite
                target = await UdpTransportTarget.create((ip, 161))
                target.timeout = 2.0
                target.retries = 1
                
                errorIndication, errorStatus, errorIndex, varBinds = await get_cmd(
                    snmpEngine,
                    CommunityData(community, mpModel=1), # v2c
                    target,
                    ContextData(),
                    *oids
                )
                return errorIndication, errorStatus, errorIndex, varBinds
            finally:
                snmpEngine.close_dispatcher()
        
        results = {}
        names = ["sysDescr", "sysUpTime", "sysName"]
        
        try:
            res = self._run_async(_get())
            if not res:
                return {"error": "No response"}
                
            errorIndication, errorStatus, errorIndex, varBinds = res

            if errorIndication:
                return {"error": str(errorIndication)}
            elif errorStatus:
                return {"error": f"{errorStatus.prettyPrint()} at {errorIndex}"}
            else:
                for i, varBind in enumerate(varBinds):
                    results[names[i]] = varBind[1].prettyPrint()
                return results
        except Exception as e:
            return {"error": f"Exception: {str(e)}"}

    def get_interfaces(self, ip, community):
        """
        Parcourt la table ifTable pour obtenir les interfaces.
        """
        # Nettoyage des entrées
        ip = str(ip).strip()
        community = str(community).strip()

        async def _walk():
            interfaces = []
            snmpEngine = SnmpEngine()
            
            try:
                # Format tuple explicite
                target = await UdpTransportTarget.create((ip, 161))
                target.timeout = 2.0
                target.retries = 1
                
                # walk_cmd returns an AsyncGenerator in PySNMP 7.x
                async for (errorIndication, errorStatus, errorIndex, varBinds) in walk_cmd(
                    snmpEngine,
                    CommunityData(community, mpModel=1),
                    target,
                    ContextData(),
                    ObjectType(ObjectIdentity('1.3.6.1.2.1.2.2.1.2'))
                ):
                    if errorIndication or errorStatus:
                        break
                    else:
                        for varBind in varBinds:
                            name = varBind[1].prettyPrint()
                            interfaces.append({
                                "name": name,
                                "admin": "up",
                                "oper": "up"
                            })
            finally:
                snmpEngine.close_dispatcher()
            
            return interfaces
        
        try:
            return self._run_async(_walk()) or []
        except Exception as e:
            print(f"Erreur critique SNMP: {e}")
            return []