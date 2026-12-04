import time

import requests
from PIL import Image
from ultralytics import YOLO

# Configuration des options IIIF
IIIF_REGION = "full"
IIIF_SIZE = "max"
IIIF_ROTATION = "0"
IIIF_QUALITY = "color"
IIIF_FORMAT = "jpg"

# On charge le modèle YOLO
model = YOLO("yolo26n.pt")

# On utilise ici les headers et on set un User Agent : le site des archives a tendance à bloquer nos requêtes
# s'ils proviennent d'un script python automatisé plutôt que dans le navigateur
session = requests.Session()
session.headers.update(
    {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    }
)

# On va stocker tous nos liens de serveur d'image ici
iiif_image_api_links = []

# Fonction qui permet d'extraire le lien qui mène au serveur d'image IIIF via le lien du manifest
def get_iiif_image_api_link(link):
    try:
        link = (
            link.strip()
        )  # On enlève les sauts de ligne à la fin, sinon ça peut déclencher l'anti-bot
        response = session.get(link)
        body = response.json()
        time.sleep(2)  # Pour éviter de se faire détecter par les sécurités anti-bot
        return body["sequences"][0]["canvases"][0]["images"][0]["resource"]["service"][
            "@id"
        ]
    except Exception as err:  # noqa: BLE001
        print(f"ERREUR - Le lien suivant n'a pas pu être traité: {link}")
        print(err)

# Fonction qui permet de formater les options d'une requête Image API IIIF pour plus de simplicité
def set_iiif_params(link, region, size, rotation, quality, format):
    return link + "/" + f"{region}/{size}/{rotation}/{quality}.{format}"


# On lit le fichier ligne par ligne, et on utilise les fonctions au dessus
print("Chargement des liens...")
with open("dataset.txt", "r", encoding="utf-8") as dataset:
    for link in dataset:
        iiif_image_api_links.append(get_iiif_image_api_link(link))
print("Chargement terminé!")
print(iiif_image_api_links)

# On applique le modèle sur chacune des images et on les enregistre dans le dossier img
for idx, link in enumerate(iiif_image_api_links):
    try:
        time.sleep(2)
        im = Image.open(
            session.get(
                set_iiif_params(
                    link=link,
                    region=IIIF_REGION,
                    size=IIIF_SIZE,
                    rotation=IIIF_ROTATION,
                    quality=IIIF_QUALITY,
                    format="jpg",
                ),
                stream=True,
            ).raw
        )
        results = model(im)

        for r in results:
            im_array = r.plot()
            im = Image.fromarray(im_array[..., ::-1])
        
        im.save(f"./img/{idx}.{IIIF_FORMAT}")
        
    except Exception as err:  # noqa: BLE001
        print(err)
