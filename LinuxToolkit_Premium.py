#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
LinuxToolkit Premium
====================

Cette application Tkinter regroupe différentes commandes d’administration Linux dans une interface graphique organisée en onglets.  
Elle vise à simplifier le diagnostic et le dépannage d’une machine en proposant des actions courantes (consultation de l’état du système, tests réseau, gestion des services, lecture des journaux, etc.) dans une même fenêtre.

Le programme n’impose pas de dépendances système particulières : lorsqu’un outil est manquant (par exemple `speedtest-cli` ou `smartctl`), la fonctionnalité associée indique simplement que la commande n’est pas disponible.  
Certaines actions requièrent des privilèges d’administration et ne fonctionneront correctement que si l’utilisateur a la possibilité d’utiliser `sudo`.
"""

import os
import platform
import socket
import subprocess
import datetime
import shutil
import zipfile

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog

try:
    import psutil  # type: ignore
except ImportError:
    psutil = None


def run_cmd(command: str, timeout: int = 30) -> str:
    """Execute une commande shell et retourne sa sortie ou un message d’erreur.

    Args:
        command: la commande à exécuter
        timeout: temps maximum en secondes avant abandon

    Returns:
        Le texte renvoyé par la commande. Si la commande échoue, retourne l’erreur.
    """
    try:
        result = subprocess.check_output(command, shell=True, stderr=subprocess.STDOUT, text=True, timeout=timeout)
        return result.strip()
    except subprocess.CalledProcessError as e:
        return e.output.strip() or str(e)
    except Exception as exc:
        return str(exc)


class LinuxToolkitApp:
    """Application principale Tkinter."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("LinuxToolkit Premium")
        self.root.geometry("960x640")
        # Utilisation de thèmes ttk standards
        self.style = ttk.Style(self.root)
        if 'clam' in self.style.theme_names():
            self.style.theme_use('clam')

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Création des onglets
        self.create_system_tab()
        self.create_energy_tab()
        self.create_network_tab()
        self.create_services_tab()
        self.create_storage_tab()
        self.create_logs_tab()
        self.create_security_tab()
        self.create_tools_tab()
        self.create_dependencies_tab()
        self.create_quickdiag_tab()

    # ------------------------------------------------------------------
    # Onglet System
    def create_system_tab(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Système")
        # Zone d’affichage
        self.sys_text = scrolledtext.ScrolledText(frame, wrap=tk.WORD)
        self.sys_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        # Boutons
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="Infos système", command=self.show_system_info).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Adresses IP", command=self.show_ip_info).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Effacer", command=lambda: self.sys_text.delete('1.0', tk.END)).pack(side=tk.LEFT, padx=2)

    def show_system_info(self) -> None:
        """Affiche les informations générales du système."""
        lines: list[str] = []
        lines.append(f"OS : {platform.platform()}")
        lines.append(f"Nom d’hôte : {socket.gethostname()}")
        lines.append(f"Noyau : {platform.release()}")
        # CPU et mémoire via psutil si disponible
        if psutil:
            try:
                cpu = psutil.cpu_percent(interval=1)
                lines.append(f"Utilisation CPU : {cpu}%")
            except Exception:
                lines.append("Utilisation CPU : impossible à déterminer")
            try:
                mem = psutil.virtual_memory()
                lines.append(f"Mémoire : {mem.percent}% utilisé sur {round(mem.total / (1024**3), 2)} Go")
            except Exception:
                lines.append("Mémoire : impossible à déterminer")
            try:
                disk = psutil.disk_usage('/')
                lines.append(f"Disque : {disk.percent}% utilisé sur {round(disk.total / (1024**3), 2)} Go")
            except Exception:
                lines.append("Disque : impossible à déterminer")
        else:
            lines.append("psutil n’est pas installé (pip install psutil)")
        self._append_text(self.sys_text, "\n".join(lines) + "\n")

    def show_ip_info(self) -> None:
        """Affiche les adresses IP locale et publique."""
        lines: list[str] = []
        # IP locale
        try:
            hostname = socket.gethostname()
            local_ip = socket.gethostbyname(hostname)
            lines.append(f"IP locale : {local_ip}")
        except Exception:
            lines.append("IP locale : indisponible")
        # IP publique via curl ou dig
        public_ip = None
        # Essayons via curl
        if shutil.which('curl'):
            output = run_cmd('curl -s ifconfig.me', timeout=10)
            if output:
                public_ip = output.strip()
        if not public_ip and shutil.which('dig'):
            # utilisation de dig avec OpenDNS
            out = run_cmd("dig +short myip.opendns.com @resolver1.opendns.com", timeout=10)
            if out:
                public_ip = out.strip()
        if public_ip:
            lines.append(f"IP publique : {public_ip}")
        else:
            lines.append("IP publique : impossible à déterminer (curl ou dig manquant)")
        self._append_text(self.sys_text, "\n".join(lines) + "\n")

    # ------------------------------------------------------------------
    # Onglet Énergie
    def create_energy_tab(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Énergie")
        self.energy_text = scrolledtext.ScrolledText(frame, wrap=tk.WORD)
        self.energy_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="État batterie", command=self.show_energy_info).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Effacer", command=lambda: self.energy_text.delete('1.0', tk.END)).pack(side=tk.LEFT, padx=2)

    def show_energy_info(self) -> None:
        """Affiche l’état de la batterie via upower."""
        if not shutil.which('upower'):
            self._append_text(self.energy_text, "upower n’est pas installé ou indisponible.\n")
            return
        # Identifier une batterie
        devices = run_cmd("upower -e")
        battery = None
        for line in devices.splitlines():
            if 'battery' in line.lower():
                battery = line.strip()
                break
        if not battery:
            self._append_text(self.energy_text, "Aucune batterie détectée.\n")
            return
        out = run_cmd(f"upower -i {battery}")
        self._append_text(self.energy_text, out + "\n")

    # ------------------------------------------------------------------
    # Onglet Réseau
    def create_network_tab(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Réseau")
        self.net_text = scrolledtext.ScrolledText(frame, wrap=tk.WORD)
        self.net_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="Ping 8.8.8.8", command=self.net_ping).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="DNS", command=self.net_dns).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Ports ouverts", command=self.net_ports).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Speedtest", command=self.net_speedtest).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Effacer", command=lambda: self.net_text.delete('1.0', tk.END)).pack(side=tk.LEFT, padx=2)

    def net_ping(self) -> None:
        """Effectue un ping vers 8.8.8.8."""
        out = run_cmd('ping -c 4 8.8.8.8', timeout=20)
        self._append_text(self.net_text, out + "\n")

    def net_dns(self) -> None:
        """Affiche la configuration DNS /etc/resolv.conf."""
        try:
            with open('/etc/resolv.conf', 'r', encoding='utf-8', errors='ignore') as f:
                data = f.read()
            self._append_text(self.net_text, data + "\n")
        except Exception as exc:
            self._append_text(self.net_text, f"Erreur de lecture /etc/resolv.conf : {exc}\n")

    def net_ports(self) -> None:
        """Affiche les ports ouverts via ss ou netstat."""
        if shutil.which('ss'):
            out = run_cmd('ss -tuln')
        elif shutil.which('netstat'):
            out = run_cmd('netstat -tuln')
        else:
            out = "Aucun utilitaire ss/netstat n’est disponible."
        self._append_text(self.net_text, out + "\n")

    def net_speedtest(self) -> None:
        """Lance un test de bande passante si speedtest-cli est installé."""
        if not shutil.which('speedtest-cli'):
            self._append_text(self.net_text, "speedtest-cli n’est pas installé. pip install speedtest-cli\n")
            return
        self._append_text(self.net_text, "Lancement du test de vitesse… (cela peut prendre quelques secondes)\n")
        out = run_cmd('speedtest-cli --simple', timeout=120)
        self._append_text(self.net_text, out + "\n")

    # ------------------------------------------------------------------
    # Onglet Services
    def create_services_tab(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Services")
        # Listbox pour les services
        self.service_listbox = tk.Listbox(frame)
        self.service_listbox.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="Rafraîchir", command=self.refresh_services).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Redémarrer", command=self.restart_selected_service).pack(side=tk.LEFT, padx=2)
        # Chargement initial
        self.refresh_services()

    def refresh_services(self) -> None:
        """Met à jour la liste des services systemd."""
        self.service_listbox.delete(0, tk.END)
        if not shutil.which('systemctl'):
            self.service_listbox.insert(tk.END, "systemctl n’est pas disponible")
            return
        out = run_cmd('systemctl list-units --type=service --no-legend --all')
        for line in out.splitlines():
            parts = line.split()
            if not parts:
                continue
            name = parts[0]
            state = parts[3] if len(parts) > 3 else ''
            self.service_listbox.insert(tk.END, f"{name} : {state}")

    def restart_selected_service(self) -> None:
        """Redémarre le service sélectionné via systemctl."""
        selection = self.service_listbox.curselection()
        if not selection:
            messagebox.showinfo("Services", "Veuillez sélectionner un service.")
            return
        entry = self.service_listbox.get(selection[0])
        service_name = entry.split()[0]
        if not shutil.which('systemctl'):
            messagebox.showerror("Erreur", "systemctl n’est pas disponible.")
            return
        out = run_cmd(f"sudo systemctl restart {service_name}")
        messagebox.showinfo("Redémarrage", f"Commande exécutée pour {service_name}.\nRésultat :\n{out}")
        # Rafraîchir après tentative
        self.refresh_services()

    # ------------------------------------------------------------------
    # Onglet Stockage
    def create_storage_tab(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Stockage")
        self.storage_text = scrolledtext.ScrolledText(frame, wrap=tk.WORD)
        self.storage_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="DF", command=self.show_df).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="LSBLK", command=self.show_lsblk).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="SMART", command=self.show_smart).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Effacer", command=lambda: self.storage_text.delete('1.0', tk.END)).pack(side=tk.LEFT, padx=2)

    def show_df(self) -> None:
        out = run_cmd('df -h')
        self._append_text(self.storage_text, out + "\n")

    def show_lsblk(self) -> None:
        if shutil.which('lsblk'):
            out = run_cmd('lsblk -o NAME,SIZE,TYPE,MOUNTPOINT')
        else:
            out = "lsblk n’est pas installé."
        self._append_text(self.storage_text, out + "\n")

    def show_smart(self) -> None:
        """Affiche l’état SMART du premier disque (/dev/sda par défaut)."""
        if not shutil.which('smartctl'):
            self._append_text(self.storage_text, "smartctl n’est pas installé.\n")
            return
        out = run_cmd('sudo smartctl -H /dev/sda')
        self._append_text(self.storage_text, out + "\n")

    # ------------------------------------------------------------------
    # Onglet Logs
    def create_logs_tab(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Logs")
        self.logs_text = scrolledtext.ScrolledText(frame, wrap=tk.WORD)
        self.logs_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="Journalctl", command=self.show_journal).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Dmesg", command=self.show_dmesg).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Exporter", command=self.export_logs).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Effacer", command=lambda: self.logs_text.delete('1.0', tk.END)).pack(side=tk.LEFT, padx=2)

    def show_journal(self) -> None:
        if not shutil.which('journalctl'):
            self._append_text(self.logs_text, "journalctl n’est pas disponible.\n")
            return
        out = run_cmd('journalctl -n 50 --no-pager')
        self._append_text(self.logs_text, out + "\n")

    def show_dmesg(self) -> None:
        out = run_cmd('dmesg | tail -n 50')
        self._append_text(self.logs_text, out + "\n")

    def export_logs(self) -> None:
        """Exporte des informations dans une archive ZIP dans un dossier choisi par l’utilisateur."""
        dest_dir = filedialog.askdirectory(title="Choisir le dossier de destination des logs")
        if not dest_dir:
            return
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        out_dir = os.path.join(dest_dir, "LinuxToolkit_Exports")
        os.makedirs(out_dir, exist_ok=True)
        zip_path = os.path.join(out_dir, f"logs_{timestamp}.zip")
        try:
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
                # journalctl et dmesg
                journal = run_cmd('journalctl -n 200 --no-pager') if shutil.which('journalctl') else "journalctl non disponible"
                zf.writestr('journalctl.txt', journal)
                dmesg = run_cmd('dmesg')
                zf.writestr('dmesg.txt', dmesg)
                # df et lsblk
                zf.writestr('df_h.txt', run_cmd('df -h'))
                zf.writestr('lsblk.txt', run_cmd('lsblk -o NAME,SIZE,TYPE,MOUNTPOINT') if shutil.which('lsblk') else 'lsblk non disponible')
                # services échoués
                if shutil.which('systemctl'):
                    zf.writestr('failed_services.txt', run_cmd('systemctl --failed --no-legend'))
                # UFW status
                if shutil.which('ufw'):
                    zf.writestr('ufw_status.txt', run_cmd('ufw status'))
            messagebox.showinfo("Export", f"Logs exportés dans {zip_path}")
        except Exception as exc:
            messagebox.showerror("Erreur", f"Impossible d’exporter les logs : {exc}")

    # ------------------------------------------------------------------
    # Onglet Sécurité
    def create_security_tab(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Sécurité")
        self.sec_text = scrolledtext.ScrolledText(frame, wrap=tk.WORD)
        self.sec_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="UFW", command=self.show_ufw).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Ports ouverts", command=self.show_ports).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Scan ClamAV", command=self.clamav_scan).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Effacer", command=lambda: self.sec_text.delete('1.0', tk.END)).pack(side=tk.LEFT, padx=2)

    def show_ufw(self) -> None:
        if not shutil.which('ufw'):
            self._append_text(self.sec_text, "ufw n’est pas installé.\n")
            return
        out = run_cmd('ufw status')
        self._append_text(self.sec_text, out + "\n")

    def show_ports(self) -> None:
        if shutil.which('ss'):
            out = run_cmd('ss -tuln')
        elif shutil.which('netstat'):
            out = run_cmd('netstat -tuln')
        else:
            out = "Aucun utilitaire pour lister les ports ouverts."
        self._append_text(self.sec_text, out + "\n")

    def clamav_scan(self) -> None:
        """Lance un scan ClamAV sur le répertoire personnel."""
        if not shutil.which('clamscan'):
            self._append_text(self.sec_text, "clamscan n’est pas disponible.\n")
            return
        home = os.path.expanduser('~')
        self._append_text(self.sec_text, f"Scan ClamAV du dossier {home}…\n")
        # Limiter le temps car le scan complet peut être long
        out = run_cmd(f'clamscan -r --infected --no-summary {home}', timeout=300)
        self._append_text(self.sec_text, out + "\n")

    # ------------------------------------------------------------------
    # Onglet Outils
    def create_tools_tab(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Outils")
        self.tools_text = scrolledtext.ScrolledText(frame, wrap=tk.WORD)
        self.tools_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="apt update", command=self.apt_update).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="apt upgrade", command=self.apt_upgrade).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Flush cache", command=self.flush_cache).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Restart Network", command=self.restart_network).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Effacer", command=lambda: self.tools_text.delete('1.0', tk.END)).pack(side=tk.LEFT, padx=2)

    def apt_update(self) -> None:
        out = run_cmd('sudo apt-get update')
        self._append_text(self.tools_text, out + "\n")

    def apt_upgrade(self) -> None:
        out = run_cmd('sudo apt-get upgrade -y')
        self._append_text(self.tools_text, out + "\n")

    def flush_cache(self) -> None:
        # Vide le cache de pagecache
        out = run_cmd('sudo sh -c "sync; echo 3 > /proc/sys/vm/drop_caches"')
        self._append_text(self.tools_text, f"Pagecache vidé (résultat : {out})\n")

    def restart_network(self) -> None:
        out = run_cmd('sudo systemctl restart NetworkManager')
        self._append_text(self.tools_text, out + "\n")

    # ------------------------------------------------------------------
    # Onglet Dépendances
    def create_dependencies_tab(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Dépendances")
        self.dep_text = scrolledtext.ScrolledText(frame, wrap=tk.WORD)
        self.dep_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="Vérifier", command=self.check_dependencies).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Installer manquants", command=self.install_dependencies).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Effacer", command=lambda: self.dep_text.delete('1.0', tk.END)).pack(side=tk.LEFT, padx=2)
        # Liste des dépendances système (commande: description)
        self.dependencies: dict[str, str] = {
            'curl': 'curl',
            'upower': 'upower',
            'smartctl': 'smartctl',
            'speedtest-cli': 'speedtest-cli',
            'clamscan': 'clamscan',
            'ufw': 'ufw',
            'lspci': 'lspci'
        }

    def check_dependencies(self) -> None:
        """Affiche l’état d’installation des dépendances définies."""
        lines: list[str] = []
        for name, cmd in self.dependencies.items():
            status = "installé" if shutil.which(cmd) else "absent"
            lines.append(f"{name:15} : {status}")
        self._append_text(self.dep_text, "\n".join(lines) + "\n")

    def install_dependencies(self) -> None:
        """Installe les dépendances manquantes via apt-get."""
        missing = [cmd for cmd in self.dependencies.values() if not shutil.which(cmd)]
        if not missing:
            messagebox.showinfo("Dépendances", "Aucune dépendance manquante.")
            return
        pkg_list = " ".join(missing)
        confirm = messagebox.askyesno("Installer", f"Installer les paquets suivants ?\n{pkg_list}")
        if not confirm:
            return
        out = run_cmd(f"sudo apt-get install -y {pkg_list}")
        self._append_text(self.dep_text, out + "\n")

    # ------------------------------------------------------------------
    # Onglet Diag rapide
    def create_quickdiag_tab(self) -> None:
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Diag rapide")
        self.qdiag_text = scrolledtext.ScrolledText(frame, wrap=tk.WORD)
        self.qdiag_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, padx=5, pady=5)
        ttk.Button(btn_frame, text="Exécuter", command=self.run_quickdiag).pack(side=tk.LEFT, padx=2)
        ttk.Button(btn_frame, text="Effacer", command=lambda: self.qdiag_text.delete('1.0', tk.END)).pack(side=tk.LEFT, padx=2)

    def run_quickdiag(self) -> None:
        """Exécute une série de tests rapides et affiche un rapport."""
        lines: list[str] = []
        # Connectivité
        ping_result = run_cmd('ping -c1 8.8.8.8', timeout=10)
        if '1 received' in ping_result or ', 0% packet loss' in ping_result:
            lines.append("Connectivité internet : OK")
        else:
            lines.append("Connectivité internet : échec")
        # CPU et mémoire
        if psutil:
            lines.append(f"CPU : {psutil.cpu_percent()}% d’utilisation")
            mem = psutil.virtual_memory()
            lines.append(f"Mémoire : {mem.percent}% utilisé")
        # Disque
        try:
            disk = psutil.disk_usage('/') if psutil else None
            if disk:
                lines.append(f"Disque : {disk.percent}% utilisé")
        except Exception:
            pass
        # Services en échec
        if shutil.which('systemctl'):
            failed = run_cmd('systemctl --failed --no-legend')
            if failed:
                nb = len([l for l in failed.splitlines() if l.strip()])
                lines.append(f"Services en échec : {nb}")
            else:
                lines.append("Services en échec : 0")
        # UFW
        if shutil.which('ufw'):
            ufw_status = run_cmd('ufw status')
            lines.append(f"Pare-feu UFW : {ufw_status.splitlines()[0] if ufw_status else 'indéterminé'}")
        self._append_text(self.qdiag_text, "\n".join(lines) + "\n")

    # ------------------------------------------------------------------
    # Utilitaire d’insertion de texte
    def _append_text(self, widget: scrolledtext.ScrolledText, content: str) -> None:
        widget.insert(tk.END, content)
        widget.see(tk.END)


def main() -> None:
    root = tk.Tk()
    app = LinuxToolkitApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()