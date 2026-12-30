import getpass
import hashlib
import importlib.util
import ipaddress
import json
import math
import os
import platform
import random
import re
import secrets
import shutil
import socket
import string
import subprocess
import sys
import time
import urllib.request
from datetime import datetime
from pathlib import Path

VERSION = "7.1"

LOGO = r"""
███╗   ███╗██╗   ██╗██╗███████╗██╗ ██████╗ ███╗   ██╗
████╗ ████║██║   ██║██║██╔════╝██║██╔═══██╗████╗  ██║
██╔████╔██║██║   ██║██║███████╗██║██║   ██║██╔██╗ ██║
██║╚██╔╝██║╚██╗ ██╔╝██║╚════██║██║██║   ██║██║╚██╗██║
██║ ╚═╝ ██║ ╚████╔╝ ██║███████║██║╚██████╔╝██║ ╚████║
╚═╝     ╚═╝  ╚═══╝  ╚═╝╚══════╝╚═╝ ╚═════╝ ╚═╝  ╚═══╝
""".strip("\n").split("\n")


# ---------- STYLE : NOIR ET VIOLET ----------

def rgb(r, g, b):
    return f"\033[38;2;{r};{g};{b}m"


NOIR = "\033[48;2;0;0;0m"
FONCE = rgb(110, 40, 190)
VIOLET = rgb(170, 80, 255)
CLAIR = rgb(215, 170, 255)
BLANC = rgb(240, 225, 255)
DEGRADE = [rgb(110 + i * 22, 30 + i * 28, 200 + i * 11) for i in range(6)]
RESET = "\033[0m" + NOIR


def largeur():
    return shutil.get_terminal_size((100, 30)).columns


def effacer():
    print(NOIR + "\033[2J\033[3J\033[H", end="", flush=True)


def cacher_curseur(etat):
    print("\033[?25l" if etat else "\033[?25h", end="", flush=True)


def marge(taille):
    return " " * max(0, (largeur() - taille) // 2)


def centre(texte, couleur=CLAIR):
    print(marge(len(texte)) + couleur + texte + RESET)


def dire(texte, couleur=CLAIR):
    for ligne in str(texte).splitlines():
        print(f"  {couleur}{ligne}{RESET}")


def succes(texte):
    dire(f"✔ {texte}")


def erreur(texte):
    dire(f"✖ {texte}", VIOLET)


def demander(texte):
    reponse = input(f"  {VIOLET}➤ {texte} : {CLAIR}").strip()
    print(RESET, end="")
    return reponse


def info(nom, valeur):
    print(f"  {VIOLET}{nom:<16}{CLAIR}{valeur}{RESET}")


def logo():
    if largeur() < len(LOGO[0]):
        centre("M V I S I O N", VIOLET)
        return
    for couleur, ligne in zip(DEGRADE, LOGO):
        centre(ligne, couleur)


def plein_ecran():
    if os.name == "nt":
        os.system("")
        import ctypes
        if os.environ.get("WT_SESSION"):
            ctypes.windll.user32.keybd_event(0x7A, 0, 0, 0)
            ctypes.windll.user32.keybd_event(0x7A, 0, 2, 0)
        else:
            fenetre = ctypes.windll.kernel32.GetConsoleWindow()
            ctypes.windll.user32.ShowWindow(fenetre, 3)
    else:
        print("\033[10;1t", end="")
    time.sleep(0.5)


# ---------- ANIMATIONS DE BOOT ----------

def pluie_numerique(duree=2.2):
    """Pluie façon Matrix, teintée violet, qui ralentit en se stabilisant."""
    taille = shutil.get_terminal_size((100, 30))
    hauteur, largeur_t = taille.lines - 1, taille.columns - 1
    gouttes = [random.randint(-hauteur, 0) for _ in range(0, largeur_t, 2)]
    effacer()
    cacher_curseur(True)
    fin = time.time() + duree
    while time.time() < fin:
        image = []
        for i, y in enumerate(gouttes):
            for decalage, couleur in ((0, BLANC), (1, CLAIR), (4, VIOLET), (8, FONCE), (12, None)):
                if 1 <= y - decalage <= hauteur:
                    c = random.choice("01MVISION#$%&*+=<>")
                    image.append(f"\033[{y - decalage};{i * 2 + 1}H{couleur or RESET}{c if couleur else ' '}")
            gouttes[i] = y + 1 if y - 12 < hauteur else random.randint(-14, 0)
        print("".join(image), end="", flush=True)
        time.sleep(0.035)


def scanline_glitch():
    """Balaie une ligne lumineuse sur le logo, avec des sauts de pixels façon glitch."""
    hauteur_logo = len(LOGO)
    for passage in range(2):
        for y in range(hauteur_logo):
            effacer()
            for idx, ligne in enumerate(LOGO):
                if idx == y:
                    deformee = "".join(random.choice("█▓▒░" + c) if c != " " and random.random() < 0.3 else c
                                       for c in ligne)
                    centre(deformee, BLANC)
                elif abs(idx - y) == 1:
                    centre(ligne, VIOLET)
                else:
                    centre(ligne, DEGRADE[idx % len(DEGRADE)])
            time.sleep(0.05)


def decrypter():
    """Décryptage caractère par caractère, de gauche à droite, avec bruit résiduel."""
    for etape in range(0, len(LOGO[0]) + 6, 3):
        print("\033[H", end="")
        for ligne in LOGO:
            clair_part = ligne[:etape]
            bruit = "".join(random.choice("░▒▓01⌁⎊") if c != " " else " " for c in ligne[etape:])
            print(marge(len(ligne)) + BLANC + clair_part + FONCE + bruit + RESET)
        time.sleep(0.03)
    effacer()


def frappe(texte, couleur=CLAIR, delai=0.012):
    for c in texte:
        print(couleur + c, end="", flush=True)
        time.sleep(delai)
    print(RESET)


def barre_double(etape, total, message, largeur_barre=28):
    plein = int(largeur_barre * etape / total)
    corps = "".join(random.choice("▓█") for _ in range(plein)) + "░" * (largeur_barre - plein)
    print(f"\r{marge(largeur_barre + len(message) + 10)}{VIOLET}[{corps}] {CLAIR}{message} {etape * 100 // total:3d}%",
          end="", flush=True)


def melange(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


PUPILLE_RGB = (250, 245, 255)
GLINT_RGB = (255, 255, 255)
IRIS_CLAIR_RGB = (205, 140, 250)
IRIS_FONCE_RGB = (90, 25, 170)
SCLERE_CLAIR_RGB = (225, 195, 255)
SCLERE_FONCE_RGB = (150, 100, 210)
PAUPIERE_RGB = (70, 20, 140)

GRILLE_L, GRILLE_H = 46, 36  # colonnes, demi-lignes (2 sous-pixels par ligne affichée)


def pixel_oeil(x, y, dx, dy, fermeture):
    """Couleur RGB d'un sous-pixel de l'œil, ou None si hors de l'œil."""
    cx, cy = GRILLE_L / 2, GRILLE_H / 2
    rx, ry = GRILLE_L / 2 - 1, GRILLE_H / 2 - 1
    xf, yf = x + 0.5 - cx, y + 0.5 - cy
    dist_oeil = (xf / rx) ** 2 + (yf / ry) ** 2
    if dist_oeil > 1:
        return None

    if fermeture > 0:
        bord = (y / GRILLE_H) if y < GRILLE_H / 2 else (1 - (y + 1) / GRILLE_H)
        if bord < fermeture * 0.5:
            proche_bord = 1 - (bord / max(fermeture * 0.5, 1e-6))
            return melange(PAUPIERE_RGB, (20, 5, 45), proche_bord * 0.4)

    ix, iy = cx + dx * rx * 0.4, cy + dy * ry * 0.4
    xi, yi = x + 0.5 - ix, y + 0.5 - iy
    r_pupille = min(rx, ry) * 0.24
    r_iris = min(rx, ry) * 0.62
    dist_pupille = math.hypot(xi, yi) / r_pupille
    dist_iris = math.hypot(xi, yi) / r_iris

    if dist_pupille <= 1:
        gx, gy = xi + r_pupille * 0.4, yi - r_pupille * 0.4
        if math.hypot(gx, gy) < r_pupille * 0.3:
            return GLINT_RGB
        return PUPILLE_RGB

    if dist_iris <= 1:
        bruit = random.uniform(-0.04, 0.04)
        return melange(IRIS_CLAIR_RGB, IRIS_FONCE_RGB, dist_iris + bruit)

    bord_sclere = math.sqrt(max(0.0, dist_oeil))
    bruit = random.uniform(-0.05, 0.05)
    return melange(SCLERE_CLAIR_RGB, SCLERE_FONCE_RGB, bord_sclere + bruit)


def oeil(dx=0.0, dy=0.0, fermeture=0.0):
    """Dessine l'œil, centré horizontalement et verticalement, en pleine
    couleur (double résolution verticale via demi-blocs ▀)."""
    _, hauteur_term = shutil.get_terminal_size((100, 30))
    lignes_affichees = GRILLE_H // 2
    marge_haut = max(0, (hauteur_term - lignes_affichees - 2) // 2)
    pad = marge(GRILLE_L)

    effacer()
    print("\n" * marge_haut)
    for ry in range(lignes_affichees):
        y_haut, y_bas = ry * 2, ry * 2 + 1
        morceaux = []
        for x in range(GRILLE_L):
            haut = pixel_oeil(x, y_haut, dx, dy, fermeture)
            bas = pixel_oeil(x, y_bas, dx, dy, fermeture)
            if haut is None and bas is None:
                morceaux.append(RESET + " ")
            elif haut is None:
                morceaux.append(RESET + rgb(*bas) + "▄")
            elif bas is None:
                morceaux.append(RESET + rgb(*haut) + "▀")
            else:
                morceaux.append(RESET + rgb(*haut) + f"\033[48;2;{bas[0]};{bas[1]};{bas[2]}m▀")
        print(pad + "".join(morceaux) + RESET)


def intro_oeil(duree_pupille=12.0):
    """Un œil violet, centré, dont la pupille bouge pendant `duree_pupille`
    secondes avec des clignements, avant le démarrage du système."""
    cacher_curseur(True)

    def cligner(sens):
        etapes = 6
        for i in range(etapes + 1):
            f = (i / etapes) if sens == "fermer" else (1 - i / etapes)
            oeil(0, 0, f)
            time.sleep(0.02)

    oeil(0, 0, 1.0)
    time.sleep(0.2)
    cligner("ouvrir")
    time.sleep(0.2)

    debut = time.time()
    dx_bruit = dy_bruit = 0.0
    while time.time() - debut < duree_pupille:
        t = time.time() - debut
        dx_bruit = max(-0.15, min(0.15, dx_bruit + random.uniform(-0.05, 0.05)))
        dy_bruit = max(-0.15, min(0.15, dy_bruit + random.uniform(-0.05, 0.05)))
        dx = 0.85 * math.sin(t * 1.3) + 0.2 * math.sin(t * 3.1) + dx_bruit
        dy = 0.45 * math.sin(t * 0.9 + 1.0) + dy_bruit
        oeil(dx, dy)
        time.sleep(0.045)
        if 4.0 < t % 5.0 < 4.15:
            cligner("fermer")
            cligner("ouvrir")

    oeil(0, 0)
    time.sleep(0.3)
    cligner("fermer")
    cligner("ouvrir")
    time.sleep(0.15)
    cligner("fermer")
    time.sleep(0.4)
    effacer()


def boot():
    cacher_curseur(True)
    intro_oeil()
    pluie_numerique()
    effacer()
    if largeur() >= len(LOGO[0]):
        scanline_glitch()
        decrypter()
    effacer()
    logo()
    print()
    centre("by Mvision and Zyron", VIOLET)
    print()

    etapes = ("Décryptage du noyau MVision", "Synchronisation des modules",
              "Activation du pare-feu virtuel", "Connexion sécurisée à MVision")
    for etape in etapes:
        for i in range(14):
            spin = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"[i % 10]
            print(f"\r{marge(38)}{VIOLET}{spin} {CLAIR}{etape}...", end="", flush=True)
            time.sleep(0.04)
        print(f"\r{marge(38)}{BLANC}✔ {CLAIR}{etape}{' ' * 10}{RESET}")

    print()
    for i in range(1, 41):
        barre_double(i, 40, "Lancement")
        time.sleep(0.025)
    print(RESET)
    print()
    frappe(f"{marge(28)}✦ Bienvenue {getpass.getuser()} ✦", BLANC, 0.02)
    cacher_curseur(False)
    time.sleep(0.6)


# ---------- DÉPENDANCES ----------

def present(module):
    return importlib.util.find_spec(module) is not None


def installer(nom, commande, visible=False):
    dire(f"Installation de {nom}...")
    try:
        subprocess.run(commande, check=True, timeout=600, capture_output=not visible)
        succes(f"{nom} installé.")
    except (OSError, subprocess.SubprocessError):
        erreur(f"Installation de {nom} impossible. Commande : {' '.join(commande)}")


def verifier_dependances():
    effacer()
    dire("Vérification des dépendances\n", VIOLET)
    for nom, module, paquet in (("QR Generator", "qrcode", "qrcode[pil]"),
                                ("Sherlock", "sherlock_project", "sherlock-project")):
        if present(module):
            succes(f"{nom} prêt.")
        else:
            installer(nom, [sys.executable, "-m", "pip", "install", paquet])
    if shutil.which("nmap"):
        succes("Nmap prêt.")
        return
    erreur("Nmap absent.")
    commande = None
    if os.name == "nt" and shutil.which("winget"):
        commande = ["winget", "install", "-e", "--id", "Insecure.Nmap"]
    elif shutil.which("apt-get"):
        commande = ["sudo", "apt-get", "install", "-y", "nmap"]
    if commande and demander("Installer Nmap ? (oui/non)").lower() == "oui":
        installer("Nmap", commande, visible=True)
    else:
        dire("Téléchargement : https://nmap.org/download.html")
    time.sleep(1.2)


# ---------- OUTILS RÉSEAU ----------

def lancer(commande, delai=30):
    r = subprocess.run(commande, capture_output=True, text=True, errors="replace", timeout=delai)
    dire((r.stdout or r.stderr).strip() or "Aucune sortie.")


def hote(texte):
    h = demander(texte)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.:-]*", h):
        raise ValueError("hôte invalide")
    return h


def ip_locale():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]


def ip_prive_demande(message):
    """Demande une IP et refuse tout ce qui n'est pas privé/loopback."""
    cible = demander(message)
    adresse = ipaddress.ip_address(cible)
    if not (adresse.is_private or adresse.is_loopback):
        raise ValueError("seules les adresses locales/privées sont acceptées")
    return adresse


def ip_lookup():
    cible = demander("IP ou domaine (vide = la tienne)")
    if cible:
        cible = socket.gethostbyname(cible)
        if not ipaddress.ip_address(cible).is_global:
            erreur("Adresse privée : aucune information publique.")
            return
    with urllib.request.urlopen(f"http://ip-api.com/json/{cible}", timeout=10) as r:
        data = json.load(r)
    if data["status"] != "success":
        erreur(data.get("message", "Échec"))
        return
    for nom, cle in (("IP", "query"), ("Pays", "country"), ("Région", "regionName"),
                     ("Ville", "city"), ("FAI", "isp"), ("Fuseau", "timezone")):
        info(nom, data.get(cle) or "?")


def reseau_local():
    ip = ip_locale()
    if not ipaddress.ip_address(ip).is_private:
        raise ValueError("tu n'es pas sur un réseau local")
    return str(ipaddress.ip_network(f"{ip}/24", strict=False))


def appareils_wifi():
    nmap = shutil.which("nmap")
    if not nmap:
        dire("Sans Nmap : appareils déjà connus de ce PC seulement.")
        lancer(["ip", "neigh"] if sys.platform.startswith("linux") else ["arp", "-a"])
        return
    reseau = reseau_local()
    if demander(f"{reseau} est ton réseau ou tu as l'accord ? (oui/non)").lower() == "oui":
        dire("Recherche des appareils...")
        lancer([nmap, "-sn", reseau], 120)


def audit_nmap():
    nmap = shutil.which("nmap")
    if not nmap:
        erreur("Nmap absent : https://nmap.org/download.html")
        return
    adresse = ip_prive_demande("IP privée d'un de tes appareils")
    if demander("Tu es autorisé à l'auditer ? (oui/non)").lower() == "oui":
        dire("Audit des 100 ports courants...")
        lancer([nmap, "-sT", "-sV", "--top-ports", "100", str(adresse)], 240)


def scan_vuln_nmap():
    """Scan de vulnérabilités connues (scripts NSE 'vuln'), limité au réseau local."""
    nmap = shutil.which("nmap")
    if not nmap:
        erreur("Nmap absent : https://nmap.org/download.html")
        return
    adresse = ip_prive_demande("IP privée de l'appareil à vérifier")
    dire("Ce scan teste des vulnérabilités connues et peut être lent.")
    if demander("Tu es le propriétaire ou autorisé ? (oui/non)").lower() != "oui":
        erreur("Scan annulé.")
        return
    dire("Scan de vulnérabilités en cours...")
    lancer([nmap, "-sV", "--script", "vuln", str(adresse)], 300)


def port_scanner():
    """Scanne une plage de ports sur une IP privée/loopback, sans Nmap."""
    adresse = ip_prive_demande("IP privée ou localhost")
    debut = int(demander("Port de début (vide = 1)") or 1)
    fin = int(demander("Port de fin (vide = 1024)") or 1024)
    if not (1 <= debut <= fin <= 65535) or fin - debut > 5000:
        raise ValueError("plage invalide ou trop large (max 5000 ports)")
    ouverts = []
    for port in range(debut, fin + 1):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.settimeout(0.3)
            if s.connect_ex((str(adresse), port)) == 0:
                ouverts.append(port)
        if port % 50 == 0 or port == fin:
            barre_double(port - debut + 1, fin - debut + 1, "Scan de ports")
    print(RESET)
    if ouverts:
        for p in ouverts:
            info("Port ouvert", p)
    else:
        dire("Aucun port ouvert trouvé dans cette plage.")


def traceroute():
    h = hote("Adresse ou nom d'hôte")
    commande = ["tracert", h] if os.name == "nt" else ["traceroute", h]
    if not shutil.which(commande[0]):
        erreur(f"Commande '{commande[0]}' introuvable sur ce système.")
        return
    lancer(commande, 60)


def ping_test():
    h = hote("Adresse ou nom d'hôte")
    lancer(["ping", "-n" if os.name == "nt" else "-c", "4", h])


def dns_lookup():
    h = hote("Domaine")
    for adresse in sorted({x[4][0] for x in socket.getaddrinfo(h, None)}):
        info("Adresse IP", adresse)


# ---------- OUTILS WEB ----------

def sherlock():
    if not present("sherlock_project"):
        erreur("Sherlock absent : python -m pip install sherlock-project")
        return
    pseudo = demander("Ton pseudo (ou compte avec autorisation)")
    if not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9._-]{0,63}", pseudo):
        erreur("Pseudo invalide.")
        return
    dire("Recherche en cours, Ctrl+C pour arrêter.\n")
    env = dict(os.environ, PYTHONUNBUFFERED="1", PYTHONIOENCODING="utf-8")
    commande = [sys.executable, "-m", "sherlock_project", pseudo,
                "--print-found", "--timeout", "10", "--no-color"]
    with subprocess.Popen(commande, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                          text=True, encoding="utf-8", errors="replace", env=env) as p:
        try:
            for ligne in p.stdout:
                dire(ligne.rstrip())
        finally:
            if p.poll() is None:
                p.terminate()


def webhook():
    url = demander("URL de ton webhook Discord")
    message = demander("Message")
    if not url.startswith("https://discord.com/api/webhooks/") or not message:
        erreur("URL ou message invalide.")
        return
    requete = urllib.request.Request(
        url, data=json.dumps({"content": message[:2000]}).encode(),
        headers={"Content-Type": "application/json", "User-Agent": "MVisionTool/7.0"})
    with urllib.request.urlopen(requete, timeout=10):
        succes("Message envoyé.")


def qr_generator():
    if not present("qrcode"):
        erreur('Module absent : python -m pip install "qrcode[pil]"')
        return
    import qrcode
    texte = demander("Texte ou URL")
    if not texte:
        return
    nom = demander("Nom du fichier (vide = mvision_qr)") or "mvision_qr"
    chemin = Path(nom).with_suffix(".png").resolve()
    if chemin.exists() and demander("Le fichier existe, remplacer ? (oui/non)").lower() != "oui":
        return
    qrcode.make(texte).save(chemin)
    succes(f"QR enregistré : {chemin}")


def en_tetes():
    url = demander("URL (https://...)")
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    requete = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "MVisionTool/7.0"})
    with urllib.request.urlopen(requete, timeout=8) as r:
        info("Statut", r.status)
        for cle, valeur in r.headers.items():
            dire(f"{cle}: {valeur}")


# ---------- OUTILS PC ----------

def system_info():
    disque = shutil.disk_usage(Path.home())
    info("Utilisateur", getpass.getuser())
    info("PC", platform.node())
    info("Système", f"{platform.system()} {platform.release()}")
    info("Processeur", platform.processor() or platform.machine())
    info("Cœurs", os.cpu_count())
    info("Disque libre", f"{disque.free / 1024**3:.1f} / {disque.total / 1024**3:.1f} Go")


def show_hwid():
    if os.name == "nt":
        lancer(["powershell", "-NoProfile", "-Command",
                "(Get-CimInstance Win32_ComputerSystemProduct).UUID"])
    elif sys.platform == "darwin":
        lancer(["ioreg", "-rd1", "-c", "IOPlatformExpertDevice"])
    else:
        info("HWID", Path("/etc/machine-id").read_text().strip())


def mot_de_passe():
    n = int(demander("Longueur (8-128, vide = 16)") or 16)
    if not 8 <= n <= 128:
        raise ValueError("longueur hors limites")
    groupes = (string.ascii_lowercase, string.ascii_uppercase, string.digits, "!@#$%&*?-_")
    lettres = [secrets.choice(g) for g in groupes]
    lettres += [secrets.choice("".join(groupes)) for _ in range(n - 4)]
    secrets.SystemRandom().shuffle(lettres)
    info("Mot de passe", "".join(lettres))


def robustesse_mdp():
    mdp = getpass.getpass("  Mot de passe (saisie masquée, non enregistré) : ")
    criteres = (len(mdp) >= 12, any(c.islower() for c in mdp), any(c.isupper() for c in mdp),
                any(c.isdigit() for c in mdp), any(not c.isalnum() for c in mdp), len(mdp) >= 16)
    score = sum(criteres)
    labels = ("Très faible", "Faible", "Moyen", "Correct", "Bon", "Fort", "Très fort")
    info("Longueur", len(mdp))
    info("Évaluation", labels[score])
    if score < 4:
        dire("Ajoute majuscules, chiffres, symboles et de la longueur.")


def hash_fichier():
    chemin = Path(demander("Chemin du fichier").strip('"')).expanduser()
    empreinte = hashlib.sha256()
    with chemin.open("rb") as f:
        for bloc in iter(lambda: f.read(1024 * 1024), b""):
            empreinte.update(bloc)
    info("SHA-256", empreinte.hexdigest())


def gros_fichiers():
    racine = Path(demander("Dossier (vide = courant)") or ".").expanduser()
    if not racine.is_dir():
        erreur("Dossier introuvable.")
        return
    trouves = []
    for base, _, fichiers in os.walk(racine):
        for nom in fichiers:
            chemin = os.path.join(base, nom)
            try:
                trouves.append((os.path.getsize(chemin), chemin))
            except OSError:
                pass
    for taille, chemin in sorted(trouves, reverse=True)[:15]:
        dire(f"{taille / 1024**2:9.1f} Mo  {chemin}")


# ---------- MENU 3 COLONNES ----------

COLONNES = {
    "RÉSEAU": [("IP Lookup", ip_lookup), ("Appareils WiFi", appareils_wifi),
               ("Audit Nmap", audit_nmap), ("Scan Vuln (Nmap)", scan_vuln_nmap),
               ("Port Scanner", port_scanner), ("Traceroute", traceroute),
               ("Ping", ping_test), ("DNS Lookup", dns_lookup)],
    "WEB": [("Sherlock", sherlock), ("Webhook Sender", webhook), ("QR Generator", qr_generator),
            ("En-têtes HTTP", en_tetes)],
    "SYSTÈME": [("Infos PC", system_info), ("Show HWID", show_hwid),
                ("Mot de passe", mot_de_passe), ("Robustesse MDP", robustesse_mdp),
                ("Hash SHA-256", hash_fichier), ("Gros fichiers", gros_fichiers)],
}
OUTILS = {str(i): outil for i, outil in enumerate((o for c in COLONNES.values() for o in c), 1)}


def menu():
    effacer()
    logo()
    centre(f"by Mvision and Zyron  •  v{VERSION}", VIOLET)
    print("\n")
    col = 26
    noms = list(COLONNES)
    debut = marge(col * len(noms))
    print(debut + VIOLET + "".join(f"{nom:<{col}}" for nom in noms) + RESET + "\n")

    indices = {}
    compteur = 1
    for nom in noms:
        indices[nom] = []
        for _ in COLONNES[nom]:
            indices[nom].append(compteur)
            compteur += 1

    lignes_max = max(len(v) for v in COLONNES.values())
    for ligne in range(lignes_max):
        texte = ""
        for nom in noms:
            outils = COLONNES[nom]
            if ligne < len(outils):
                numero = indices[nom][ligne]
                texte += f"{VIOLET}[{numero:02}] {CLAIR}{outils[ligne][0]:<{col - 5}}"
            else:
                texte += " " * col
        print(debut + texte + RESET)
    print()
    centre("[00] Quitter", VIOLET)
    print()


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print("\033]0;MVision Tool\a", end="")
    plein_ecran()
    verifier_dependances()
    boot()
    while True:
        menu()
        choix = demander("Option").lstrip("0")
        if not choix:
            break
        if choix in OUTILS:
            nom, action = OUTILS[choix]
            effacer()
            logo()
            print()
            centre(nom.upper(), VIOLET)
            print()
            try:
                action()
            except KeyboardInterrupt:
                erreur("Interrompu.")
            except Exception as e:
                erreur(f"Erreur : {e}")
        else:
            erreur("Option invalide.")
        input(f"\n  {FONCE}Entrée pour revenir...{RESET}")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        cacher_curseur(False)
        print("\033[0m\033[2J\033[H", end="")
