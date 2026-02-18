# Plateforme de Supervision Réseau (Projet 2025)

(NETVISION PRO)Application de supervision réseau intégrant **SNMP**, **Nagios** et **Wireshark** dans une interface graphique unifiée développée en Python/PyQt5.

## 📦 Installation et Démarrage

1. **Cloner le projet :**
   ```bash
   git clone <votre_lien_git>
   cd projet_supervision(fait)

   2. Installer les dépendances Python : 
# Il est impératif d'utiliser les mêmes versions que l'équipe.

     pip install -r requirements.txt

3. Répartition des Tâches et Responsabilités

 # Pour garantir l'intégration finale, chaque membre doit respecter strictement son périmètre et le Pacte de Données (voir INTERFACE_CONTRACT.md).


1. Pôle Infrastructure (Pré-requis Système)

Ces tâches consistent à installer les logiciels nécessaires sur les machines de test.

   # Responsable SNMP (Ubuntu/Linux) :

        Installer snmpd sur la machine cible.

        Configurer /etc/snmp/snmpd.conf pour accepter la communauté public 
        
        (**Configuration (L'étape critique) : Par défaut, SNMP est bloqué pour n'écouter que sur l'interface locale et refuse les connexions externes. Il faut le modifier. Editez le fichier de config :


        sudo nano/gedit /etc/snmp/snmpd.conf

    Modifiez l'écoute : Cherchez la ligne agentAddress udp:127.0.0.1:161 et commentez-la (ajoutez # devant). Ajoutez en dessous : agentAddress udp:161,udp6:[::1]:161 (pour écouter sur toutes les interfaces).

    Ajoutez la communauté : Ajoutez cette ligne à la fin du fichier : ** rocommunity public ** (Cela définit le mot de passe "public" en lecture seule).

   Sauvegardez (Ctrl+O, Enter) et quittez (Ctrl+X).**) (si vous utiliser nano au lieu de gedit !!!).

        Test de validation : La commande :  " snmpwalk -v 2c -c public <IP_CIBLE> (<IP_CIBLE> : C'est l'adresse de la machine que tu veux interroger.)" doit renvoyer des données.

# Responsable Nagios :

    Avoir un serveur Nagios Core fonctionnel (VM ou Docker).

    S'assurer que l'interface Web est accessible.

    Identifier l'URL ou le chemin d'accès aux données (ex: fichier status.dat ou API JSON) pour que le script Python puisse lire les alertes.
      
      
      ### Tache : Configuration des cibles : Éditer les fichiers .cfg de Nagios pour lui dire de surveiller vos machines (ping, espace disque).
# Comment configurer les cibles (fichiers .cfg) ?
    
     Il ouvre le terminal et va dans le dossier de config : cd /usr/local/nagios/etc/objects/

     Il crée ou modifie un fichier (ex: windows.cfg).

     Il écrit dedans avec un éditeur de texte (nano ou gedit)




  Exposition : S'assurer que l'interface web de Nagios est accessible via une URL (ex: http://192.168.1.50/nagios).

    API/CGI : Vérifier que votre script Python pourra récupérer les données (souvent via le fichier status.dat ou une API JSON si installée).
      

# Responsable Wireshark :

    Installer Wireshark ET TShark sur la machine qui exécutera le code.

    Vérifier les permissions : L'utilisateur courant doit pouvoir capturer des paquets sans sudo (ajouter l'utilisateur au groupe wireshark).

    ### Tache : Installation : Installer Wireshark sur la machine qui fera tourner l'application Python.

    TShark : Lors de l'installation, assurez-vous de cocher la case pour installer TShark (la version ligne de commande). C'est TShark que Python pilote, pas l'interface graphique Wireshark.

    Droits Admin : Sur Linux, il faut souvent donner des droits spéciaux à l'utilisateur pour capturer des paquets sans être root (commande usermod -aG wireshark $USER).(Traduction : Ajoute l'utilisateur courant ($USER) au groupe (-G) wireshark). Ensuite, il doit redémarrer son PC pour que ce soit pris en compte.


2. Pôle Développement Backend (Modules Python)

Ces tâches concernent l'écriture des fichiers dans src/core/.

# Module snmp_manager.py :

        Utiliser la librairie pysnmp.

        Implémenter la fonction get_resources(ip) qui retourne CPU/RAM en %.

        Contrainte : Doit retourner un Dictionnaire conforme au contrat d'interface.

# Module nagios_manager.py :

        Utiliser la librairie requests pour interroger le serveur Nagios.

        Parser (analyser) la réponse pour extraire uniquement : Nom de l'hôte, Service, Statut (CRITICAL/OK).

        Contrainte : Doit gérer les timeouts (si le serveur Nagios ne répond pas, ne pas faire planter l'appli).

# Module wireshark_manager.py :

        Utiliser pyshark.

        Créer une capture "Live" sur une interface donnée (ex: eth0).

        Contrainte : Ne pas stocker tous les paquets en mémoire (risque de saturation), mais fournir un flux continu pour l'affichage.


3. Pôle Intégration & UI (Chef de Projet / Intégrateur)

Responsable de l'assemblage dans src/ui/.

    Architecture GUI :

        Développement de la MainWindow et du système d'onglets (tabs/).

        Mise en place du Threading (QThread) : Les appels aux modules (SNMP/Nagios) doivent se faire en arrière-plan pour ne pas figer l'interface.

    Dashboard :

        Récupération des données agrégées des 3 modules.

        Affichage des graphiques temps réel (matplotlib).

    Respect du Contrat :

        L'interface est codée pour lire les formats définis dans INTERFACE_CONTRACT.md. Tout changement de format doit être discuté en équipe AVANT modification.


# Est-ce que toute l'équipe doit avoir tout installé ?

Réponse courte : NON. Ce serait une perte de temps énorme.

Voici comment nous allons nous organiser efficacement :

    Le responsable SNMP : Doit activer le service SNMP sur SON ordinateur pour tester son code.

    Le responsable Wireshark : Doit avoir Wireshark/TShark installé sur SON ordinateur.

    Le responsable Nagios : C'est le seul qui a besoin d'installer le serveur Nagios (lourd). Il peut le faire sur une Machine Virtuelle (VM).

    L'intégrateur :

        Vous avez besoin de Wireshark (pour tester l'onglet Wireshark).

        Vous avez besoin d'activer SNMP sur votre PC (pour tester l'onglet SNMP).

        Pour Nagios : Vous n'installez PAS le serveur. Votre collègue Nagios doit juste s'assurer que sa VM est joignable par le réseau (ping). Votre application Python se connectera à SA machine à distance.



# Règles de Collaboration

    Ne modifiez pas requirements.txt sans en parler à l'équipe.

    Lisez INTERFACE_CONTRACT.md avant de commencer votre module.

    Si un module n'est pas prêt, l'intégrateur utilisera des données fictives (Mocks) pour avancer sur l'interface.

# IMPORTANT !!!
chacun crée sa branche avant de faire des modifications 