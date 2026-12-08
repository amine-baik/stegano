# Stéganographie — cacher un message dans une image

Outil Python qui cache un message secret à l'intérieur d'une image, de façon invisible à l'œil, puis permet de le ressortir. Utilise la méthode **LSB** (dernier bit de chaque couleur).

## Installation

```bash
pip install Pillow
```

## Utilisation

```bash
# cacher un message (le résultat doit être un .png)
python3 stegano.py cacher photo.jpg "rendez-vous à 15h" secret.png

# ressortir le message
python3 stegano.py reveler secret.png
```

## Comment ça marche

Chaque pixel contient trois couleurs (rouge, vert, bleu) notées de 0 à 255. En changeant seulement leur **dernier bit**, on modifie chaque couleur de 1 au maximum : invisible à l'œil, mais suffisant pour y ranger un message bit par bit. Un petit en-tête (une marque + la longueur) permet de savoir où s'arrêter à la lecture.

L'image de sortie est forcément en **PNG** : c'est un format sans perte. Un JPEG recompresserait l'image et détruirait le message caché.

## Tests

```bash
python3 test_stegano.py
```

## Limites

- Ce n'est **pas du chiffrement** : qui connaît la méthode peut lire le message. Pour un vrai secret, il faut chiffrer le texte avant de le cacher.
- La méthode LSB se détecte par analyse statistique (stéganalyse).
