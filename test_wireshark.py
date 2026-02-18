
import pyshark
import asyncio

async def test_capture():
    print("Test de capture sur l'interface 'lo' (Loopback)...")
    try:
        # On teste sur 'lo' car c'est toujours présent
        capture = pyshark.LiveCapture(interface='lo')
        print("En attente de 3 paquets (faites un ping 127.0.0.1 dans un autre terminal si besoin)...")
        
        # On utilise sniff pour capturer un petit nombre pour le test
        packets = await capture.get_packets(packet_count=3, timeout=10)
        
        if len(packets) > 0:
            print(f"Succès ! {len(packets)} paquets reçus.")
            for i, packet in enumerate(packets):
                print(f"  Paquet {i+1}: {packet.highest_layer}")
        else:
            print("Aucun paquet reçu dans le délai imparti.")
            
        capture.close()
    except Exception as e:
        print(f"Erreur lors du test : {e}")

if __name__ == "__main__":
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(test_capture())
    finally:
        loop.close()
