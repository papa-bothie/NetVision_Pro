
import asyncio
from pysnmp.hlapi.v3arch import (
    SnmpEngine, 
    CommunityData, 
    UdpTransportTarget, 
    ContextData, 
    ObjectType, 
    ObjectIdentity,
    get_cmd
)

async def test():
    print("Starting SNMP test...")
    ip = "127.0.0.1"
    community = "public"
    
    oids = [
        ObjectType(ObjectIdentity("1.3.6.1.2.1.1.5.0"))  # sysName
    ]
    
    snmpEngine = SnmpEngine()
    try:
        # Try tuple inside create
        print(f"Testing tuple inside create for {ip}...")
        target = await UdpTransportTarget.create((ip, 161))
        target.timeout = 3.0
        target.retries = 1
        
        errorIndication, errorStatus, errorIndex, varBinds = await get_cmd(
            snmpEngine,
            CommunityData(community, mpModel=1),
            target,
            ContextData(),
            *oids
        )

        if errorIndication:
            print(f"Result: {errorIndication}")
        else:
            for varBind in varBinds:
                print(f"Result: {varBind[0].prettyPrint()} = {varBind[1].prettyPrint()}")
    except Exception as e:
        print(f"Exception: {e}")
    finally:
        snmpEngine.close_dispatcher()

if __name__ == "__main__":
    asyncio.run(test())
