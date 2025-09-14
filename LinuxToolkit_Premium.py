# LinuxToolkit Premium v1.2.0 — Documentation complète

## 📌 Introduction
**LinuxToolkit Premium** est une boîte à outils graphique et CLI pour administrateurs système/réseau sous Linux. L’application fournit des diagnostics, des outils de dépannage, et des fonctions de sécurité, avec une interface Tkinter multi-onglets et un mode CLI optionnel.

Version : **1.2.0 (14/09/2025)**

---

## ⚙️ Architecture
- **Langage** : Python 3
- **Interface** : Tkinter + ttk (Treeview, Notebook)
- **Threads** : ThreadPoolExecutor pour exécution non bloquante
- **Élévation** : `pkexec` (fallback sudo ou message d’erreur)
- **Config persistante** : `~/.config/LinuxToolkit/config.json`
- **Export** : ZIP avec logs + `quickdiag.json`
- **Compatibilité** : Debian/Ubuntu, Fedora, CentOS, Arch, openSUSE, Alpine

---

## 🖥️ Onglet **Système**
### Fonctions :
- **Infos système** : nom d’hôte, noyau, distribution, CPU %, mémoire %, disque % (via psutil)
- **Adresses IP** : locale (via socket UDP) et publique (via API ou curl/dig)

### Boutons :
- `Infos système`
- `Adresses IP`
- `Effacer`

---

## 🔋 Onglet **Énergie**
### Fonctions :
- Détection batterie via `upower -e`
- Infos détaillées avec `upower -i`

### Boutons :
- `État batterie`
- `Effacer`

---

## 🌐 Onglet **Réseau**
### Fonctions :
- **Ping** (8.8.8.8, 1.1.1.1)
- **DNS** : lecture `/etc/resolv.conf`
- **Speedtest (stream)** : sortie en direct de `speedtest-cli`
- **Tableau des ports** : `ss -tunlp` ou fallback `netstat -tulnp`

### Boutons :
- `Ping 8.8.8.8`
- `Ping 1.1.1.1`
- `DNS`
- `Speedtest (stream)`
- `Rafraîchir ports`
- `Effacer`

---

## 🧩 Onglet **Services**
### Fonctions :
- **Liste des services** : parsing JSON de `systemctl` (fallback texte)
- **Redémarrage service** (via pkexec systemctl restart)

### Boutons :
- `Rafraîchir`
- `Redémarrer`

### Tableau :
- Colonnes : `Unit`, `State`
- Tri par colonne

---

## 💾 Onglet **Stockage**
### Fonctions :
- `df -h` (espace disque)
- `lsblk` (liste périphériques)
- `smartctl -H` sur le disque racine détecté dynamiquement

### Boutons :
- `DF`
- `LSBLK`
- `SMART`
- `Effacer`

---

## 📝 Onglet **Logs**
### Fonctions :
- `journalctl -n 50` (logs récents)
- `dmesg --ctime` (dernier kernel log)
- Export complet des logs en ZIP avec quickdiag.json

### Boutons :
- `Journalctl`
- `Dmesg`
- `Exporter`
- `Effacer`

---

## 🛡️ Onglet **Sécurité**
### Fonctions :
- **UFW** : état via `ufw status`
- **Scan antivirus** : `clamscan -r --infected` (streaming)
- **Ports ouverts** : reprend tableau de l’onglet Réseau

### Boutons :
- `UFW`
- `Ports ouverts → tableau`
- `Scan ClamAV (stream)`
- `Effacer`

---

## 🔧 Onglet **Outils**
### Fonctions :
- **apt update/upgrade** (pkexec apt-get)
- **Flush cache mémoire** : `sync; echo 3 > /proc/sys/vm/drop_caches`
- **Redémarrage réseau** : détecte pile réseau (NetworkManager, systemd-networkd, ifupdown)

### Boutons :
- `apt update`
- `apt upgrade`
- `Flush cache`
- `Restart Network`
- `Effacer`

---

## 📦 Onglet **Dépendances**
### Fonctions :
- Vérifie présence de : curl, upower, smartctl, speedtest-cli, clamscan, ufw, lsblk, dig, ss/netstat
- Installe les manquants via gestionnaire de paquets détecté (apt, dnf, pacman, zypper, apk)

### Boutons :
- `Vérifier`
- `Installer manquants`
- `Effacer`

---

## ⚡ Onglet **Diag rapide**
### Fonctions :
- Ping internet (8.8.8.8)
- CPU/Mem/Disk usage
- Services en échec (`systemctl --failed`)
- UFW status
- Statut global : OK / AVERTISSEMENT

### Boutons :
- `Exécuter`
- `Effacer`

---

## 📂 Export des logs
Crée un ZIP avec :
- `about.txt` (version + OS)
- `quickdiag.json`
- `df -h`, `lsblk`
- `journalctl`, `dmesg`
- `ip a`, `ip route`, `resolv.conf`
- `ss -tuln`, services échoués, `ufw status`

---

## 🔧 Mode CLI
Usage :
```bash
python3 linuxtoolkit.py --diag
```
Renvoie JSON minimal : IP publique, IP locale, CPU %

---

## 🖌️ Fonctionnalités UX
- **Streaming output** : speedtest, clamscan
- **Annulation** : menu Application → “Annuler la tâche en cours”
- **Persistance** : thème, taille fenêtre, onglet actif
- **Tri colonnes** : services et ports
- **Raccourcis** : Ctrl+E = export logs, F5 = refresh services
- **Bandeau environnement** : avertit si WSL ou container détecté

---

## 🚀 Idées futures
- Bouton Annuler contextuel par action
- Journalctl en Treeview filtrable
- Assistant diag réseau guidé (gateway, DNS, MTU, traceroute)
- Internationalisation (EN/PT)
- Packaging AppImage ou .deb

---

# ✅ Conclusion
LinuxToolkit Premium v1.2.0 fournit une interface complète et réactive pour administrer, diagnostiquer et sécuriser un poste Linux, avec gestion multi-distro, export de logs, et confort d’usage moderne.
