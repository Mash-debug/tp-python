import time

import matplotlib.pyplot as plt
import requests
from IPython.display import display
from PIL import Image
from ultralytics import YOLO

model = YOLO("yolo26n.pt")

# On utilise ici les headers et on set un User Agent : le site des archives a tendance à bloquer nos requêtes
# s'ils proviennent d'un script python automatisé plutôt que dans le navigateur
session = requests.Session()
session.headers.update(
    {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    }
)

iiif_image_api_links = []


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
    except Exception as err:
        print(f"ERREUR - Le lien suivant n'a pas pu être traité: {link}")
        print(err)


def set_iiif_params(link, region, size, rotation, quality, format):
    return link + "/" + f"{region}/{size}/{rotation}/{quality}.{format}"


# On lit le fichier ligne par ligne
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
                    region="full",
                    size="max",
                    rotation="0",
                    quality="default",
                    format="jpg",
                ),
                stream=True,
            ).raw
        )
        results = model(im)

        for r in results:
            im_array = r.plot()
            im = Image.fromarray(im_array[..., ::-1])
        
        im.save(f"./img/{idx}.jpg")
        
    except Exception as err:
        print(err)
