from PyQt5.QtCore import QObject, pyqtSignal, QThread
import pyshark
import netifaces
import asyncio

class CaptureWorker(QThread):
    new_packet = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self, interface):
        super().__init__()
        self.interface = interface
        self.is_running = True
        self.capture = None

    def run(self):
        # pyshark 0.6+ is built on asyncio. 
        # Inside a QThread, we create a new event loop.
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            # Using sniff_continuously as an iterator
            # We initialize capture inside the loop's context
            self.capture = pyshark.LiveCapture(interface=self.interface)
            
            for packet in self.capture.sniff_continuously():
                if not self.is_running:
                    break
                
                try:
                    # Extract basic info safely
                    packet_info = {
                        "src": getattr(packet.ip, 'src', 'N/A') if hasattr(packet, 'ip') else 'N/A',
                        "dst": getattr(packet.ip, 'dst', 'N/A') if hasattr(packet, 'ip') else 'N/A',
                        "protocol": packet.highest_layer,
                        "length": packet.length
                    }
                    self.new_packet.emit(packet_info)
                except Exception:
                    continue
                    
        except Exception as e:
            self.error.emit(str(e))
        finally:
            if self.capture:
                try:
                    self.capture.close()
                except:
                    pass
            if 'loop' in locals() and loop:
                loop.close()

    def stop(self):
        self.is_running = False

class WiresharkManager(QObject):
    new_packet = pyqtSignal(dict)
    capture_error = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        self.worker = None

    def get_interfaces(self):
        """List available network interfaces."""
        try:
            # Filter and return list of names
            return netifaces.interfaces()
        except Exception:
            return []

    def start_capture(self, interface):
        """
        Start packet capture on the specified interface using a QThread worker.
        """
        if self.worker and self.worker.isRunning():
            return

        self.worker = CaptureWorker(interface)
        self.worker.new_packet.connect(self.new_packet.emit)
        self.worker.error.connect(self.capture_error.emit)
        self.worker.finished.connect(self.on_worker_finished)
        self.worker.start()

    def stop_capture(self):
        """Stop the running capture."""
        if self.worker:
            self.worker.stop()
            self.worker.wait() # Wait for thread to finish

    def on_worker_finished(self):
        self.worker = None
