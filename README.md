# LinuxToolkit

**LinuxToolkit** est une boîte à outils graphique, développée en Python avec Tkinter, destinée aux administrateurs systèmes et aux techniciens réseaux souhaitant diagnostiquer et dépanner rapidement une machine Linux.

Cet outil regroupe plusieurs fonctionnalités habituellement dispersées en un seul programme :

- **Système :** affichage des informations générales (version de l’OS, nom d’hôte), utilisation du processeur, de la mémoire et de l’espace disque.
- **Énergie :** lecture de l’état de la batterie via `upower` lorsqu’il est disponible.
- **Réseau :** tests de connectivité (ping vers 8.8.8.8), consultation du fichier DNS (`/etc/resolv.conf`), liste des ports ouverts via `ss` ou `netstat`, et test de bande passante avec `speedtest‑cli` (si installé).
- **Services :** visualisation des services systemd actifs et en échec et, lorsque c’est possible, redémarrage d’un service sélectionné.
- **Stockage :** affichage des systèmes de fichiers montés (`df -h`), des périphériques (`lsblk`), et vérification S.M.A.R.T. avec `smartctl` si présent.
- **Logs :** consultation rapide des journaux système (`journalctl`, `dmesg`) et exportation des logs dans une archive ZIP.
- **Sécurité :** statut du pare‑feu UFW, listes de ports ouverts, et option de lancer un scan antivirus avec ClamAV (si disponible).
- **Outils :** commandes d’administration courante : mise à jour/upgrade APT, vidage du cache mémoire, redémarrage du réseau.
- **Dépendances :** vérifie la présence des outils nécessaires (curl, upower, smartctl, speedtest‑cli, clamscan, ufw, lspci…) et propose de les installer via APT.
- **Diag rapide :** exécute une série de tests (connectivité, charge CPU/RAM, usage disque, services en échec) et présente un rapport succinct.

Les actions nécessitant des privilèges élevés (redémarrage de services, installation de paquets, flush du cache, etc.) demanderont l’intervention de `sudo`. Le programme détecte automatiquement la disponibilité des outils et dégrade proprement ses fonctionnalités lorsqu’un composant est absent.

## Installation

Clonez ce dépôt puis installez les dépendances Python :

```bash
git clone https://github.com/<votre_user>/LinuxToolkit.git
cd LinuxToolkit
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Lancement

Exécutez simplement :

```bash
python3 LinuxToolkit_Premium.py
```

Le programme s’ouvre dans une fenêtre Tkinter avec plusieurs onglets. Cliquez sur les boutons pour déclencher les actions souhaitées. Certaines actions nécessitent des privilèges administrateur et peuvent ne pas aboutir si elles sont lancées sans `sudo`.

## Dépendances

- **Python >= 3.8**
- **psutil** : récupération des informations système.
- **speedtest‑cli** (optionnel) : test de bande passante.

Les autres utilitaires (`curl`, `upower`, `smartctl`, `clamscan`, `ufw`, etc.) ne sont pas des bibliothèques Python ; ils sont appelés via la ligne de commande et doivent être installés via votre gestionnaire de paquets (APT sur Debian/Ubuntu).

## Licence

Ce projet est distribué sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.