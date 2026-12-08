"""Stéganographie : cache un message secret dans une image, ou le ressort.

Principe : chaque pixel d'une image est fait de 3 nombres (rouge, vert, bleu),
de 0 à 255. Changer le tout dernier bit d'un nombre le modifie de 1 au maximum :
l'œil ne voit aucune différence. On range donc le message, bit par bit, dans ces
derniers bits. C'est la méthode LSB (Least Significant Bit).
"""

import argparse
import sys
import warnings

from PIL import Image

warnings.filterwarnings("ignore", category=DeprecationWarning)

MARQUE = b"STEG"   # pour reconnaître nos images et éviter de lire n'importe quoi


def en_bits(octets):
    """Transforme des octets en une suite de bits (0 et 1)."""
    for octet in octets:
        for decalage in range(7, -1, -1):
            yield (octet >> decalage) & 1


def cacher(image_entree, message, image_sortie):
    image = Image.open(image_entree).convert("RGB")
    pixels = list(image.getdata())

    donnees = message.encode("utf-8")
    # en-tête : marque (4 octets) + longueur du message (4 octets)
    entete = MARQUE + len(donnees).to_bytes(4, "big")
    bits = list(en_bits(entete + donnees))

    capacite = len(pixels) * 3
    if len(bits) > capacite:
        manque = (len(bits) - capacite + 7) // 8
        raise ValueError(f"Image trop petite : il manque de la place pour {manque} caractère(s)")

    bits += [0] * (-len(bits) % 3)   # complète pour avoir des pixels entiers
    nouveaux = []
    i = 0
    for r, v, b in pixels:
        if i < len(bits):
            r = (r & ~1) | bits[i]
            v = (v & ~1) | bits[i + 1]
            b = (b & ~1) | bits[i + 2]
            i += 3
        nouveaux.append((r, v, b))

    image.putdata(nouveaux)
    image.save(image_sortie, "PNG")   # PNG : aucune perte, sinon le message s'abîme
    return len(donnees)


def reveler(image_entree):
    image = Image.open(image_entree).convert("RGB")
    bits = []
    for pixel in image.getdata():
        bits.extend(pixel[c] & 1 for c in range(3))

    def lire_octets(debut, nombre):
        octets = bytearray()
        for k in range(nombre):
            octet = 0
            for b in bits[debut + k * 8: debut + k * 8 + 8]:
                octet = (octet << 1) | b
            octets.append(octet)
        return bytes(octets)

    if len(bits) < 64 or lire_octets(0, 4) != MARQUE:
        raise ValueError("Pas de message caché dans cette image")
    longueur = int.from_bytes(lire_octets(32, 4), "big")
    if 64 + longueur * 8 > len(bits):
        raise ValueError("Image abîmée : message incomplet")
    try:
        return lire_octets(64, longueur).decode("utf-8")
    except UnicodeDecodeError:
        raise ValueError("Image abîmée : message illisible")


def main():
    p = argparse.ArgumentParser(description="Cache un message dans une image, ou le ressort.")
    sous = p.add_subparsers(dest="action", required=True)

    c = sous.add_parser("cacher", help="cache un message dans une image")
    c.add_argument("image", help="image de départ (png, jpg...)")
    c.add_argument("message", help="le texte à cacher (entre guillemets)")
    c.add_argument("sortie", help="image à créer, en .png")

    r = sous.add_parser("reveler", help="ressort le message d'une image")
    r.add_argument("image", help="image contenant un message caché")

    args = p.parse_args()
    try:
        if args.action == "cacher":
            n = cacher(args.image, args.message, args.sortie)
            print(f"Message de {n} octet(s) caché dans {args.sortie}")
        else:
            print("Message caché :", reveler(args.image))
    except FileNotFoundError:
        sys.exit(f"Image introuvable : {args.image}")
    except ValueError as erreur:
        sys.exit(f"Erreur : {erreur}")
    except OSError:
        sys.exit(f"Impossible d'ouvrir l'image {args.image} (format non reconnu ?)")


if __name__ == "__main__":
    main()
