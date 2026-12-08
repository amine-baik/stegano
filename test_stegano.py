import os
import tempfile
import unittest

from PIL import Image

from stegano import cacher, reveler


class TestStegano(unittest.TestCase):
    def setUp(self):
        self.dossier = tempfile.mkdtemp()
        self.image = os.path.join(self.dossier, "base.png")
        self.sortie = os.path.join(self.dossier, "secret.png")
        Image.new("RGB", (100, 100), (120, 200, 60)).save(self.image)

    def chemin(self, nom):
        return os.path.join(self.dossier, nom)

    def test_cacher_puis_reveler(self):
        cacher(self.image, "Bonjour Amine !", self.sortie)
        self.assertEqual(reveler(self.sortie), "Bonjour Amine !")

    def test_message_avec_accents_et_emoji(self):
        secret = "Clé secrète : été 2027 🔐"
        cacher(self.image, secret, self.sortie)
        self.assertEqual(reveler(self.sortie), secret)

    def test_message_vide(self):
        cacher(self.image, "", self.sortie)
        self.assertEqual(reveler(self.sortie), "")

    def test_image_sans_message(self):
        with self.assertRaises(ValueError):
            reveler(self.image)

    def test_image_trop_petite(self):
        petite = self.chemin("petite.png")
        Image.new("RGB", (2, 2), (0, 0, 0)).save(petite)
        with self.assertRaises(ValueError):
            cacher(petite, "message beaucoup trop long pour 4 pixels", self.sortie)

    def test_image_presque_identique(self):
        # vérifie que l'image modifiée reste quasi la même (chaque couleur change de 1 max)
        cacher(self.image, "test", self.sortie)
        avant = list(Image.open(self.image).convert("RGB").getdata())
        apres = list(Image.open(self.sortie).convert("RGB").getdata())
        ecart = max(abs(a - b) for pa, pb in zip(avant, apres) for a, b in zip(pa, pb))
        self.assertLessEqual(ecart, 1)


if __name__ == "__main__":
    unittest.main()
