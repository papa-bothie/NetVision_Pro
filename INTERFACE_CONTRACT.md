# PACTE D'INTERFACE ET DE DONNÉES (PHASE 0)
Ce document définit strictement les formats de données échangés entre la couche logique (Managers) et l'interface graphique (UI).
Tout module DOIT respecter ces formats de retour pour garantir l'intégration.

---

## 1. MODULE SNMP (Responsable : [Nom du Collègue])
**Fichier :** `src/core/snmp_manager.py`
**Classe :** `SNMPManager`

### Fonction : `get_device_info(ip_address, community)`
* **Description :** Récupère les infos statiques lors de la découverte.
* **Retour attendu (Dictionnaire) :**
    ```python
    {
        "status": "online",          # "online" ou "offline"
        "sys_descr": "Cisco Router 2900...",
        "uptime": "24 days, 3:02:12",
        "location": "Salle Serveur 2"
    }
    ```

### Fonction : `get_resources(ip_address, community)`
* **Description :** Appelé périodiquement pour les graphiques.
* **Retour attendu (Dictionnaire) :**
    ```python
    {
        "cpu_usage": 45.2,           # Float (pourcentage)
        "ram_usage": 68.0,           # Float (pourcentage)
        "disk_usage": 12.5,          # Float (pourcentage)
        "interfaces": [
            {"name": "eth0", "status": "up", "in_traffic": 1024, "out_traffic": 2048},
            {"name": "eth1", "status": "down", "in_traffic": 0, "out_traffic": 0}
        ]
    }
    ```

---

## 2. MODULE NAGIOS (Responsable : [Nom du Collègue])
**Fichier :** `src/core/nagios_manager.py`
**Classe :** `NagiosManager`

### Fonction : `get_system_health()`
* **Description :** Résumé pour le Dashboard principal.
* **Retour attendu (Dictionnaire) :**
    ```python
    {
        "total_hosts": 15,
        "hosts_down": 1,
        "services_critical": 3,
        "services_warning": 2
    }
    ```

### Fonction : `get_alerts()`
* **Description :** Liste détaillée pour l'onglet Nagios.
* **Retour attendu (Liste de Dictionnaires) :**
    ```python
    [
        {
            "host_name": "Web-Server-01",
            "service_name": "Apache HTTP",
            "status": "CRITICAL",    # "OK", "WARNING", "CRITICAL", "UNKNOWN"
            "last_check": "2025-10-30 14:00:00",
            "info": "Connection refused on port 80"
        },
        {
            "host_name": "DB-Server",
            "service_name": "Disk Space",
            "status": "WARNING",
            "last_check": "2025-10-30 14:05:00",
            "info": "Partition / is 85% full"
        }
    ]
    ```

---

## 3. MODULE WIRESHARK (Responsable : [Nom du Collègue])
**Fichier :** `src/core/wireshark_manager.py`
**Classe :** `WiresharkManager`

### Fonction : `start_capture(interface_name)`
* **Description :** Lance la capture en arrière-plan.
* **Retour :** `True` si succès, `False` sinon.

### Fonction : `get_live_packets(limit=10)`
* **Description :** Récupère les X derniers paquets pour l'affichage temps réel.
* **Retour attendu (Liste de Dictionnaires) :**
    ```python
    [
        {
            "time": "14:10:05",
            "source": "192.168.1.15",
            "destination": "172.217.10.1",
            "protocol": "TCP",
            "length": 64,
            "info": "Seq=1 Ack=1 Win=65535 Len=0"
        },
        ...
    ]
    ```

---

## GESTION DES ERREURS (Pour tous)
Si une fonction échoue (ex: équipement injoignable), elle NE DOIT PAS faire planter le programme.
Elle doit retourner un dictionnaire d'erreur standard :
```python
{"error": True, "message": "Délai d'attente dépassé (Timeout)"}