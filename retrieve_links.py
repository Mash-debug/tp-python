import time

import requests
from PIL import Image
from ultralytics import YOLO

from helpers import (
    get_best_detection_from_iiif,
    get_highest_confidence_stats,
    get_iiif_image_api_link,
    set_iiif_params,
)

# Configuration des options IIIF
IIIF_REGION = "full"
IIIF_SIZE = "max"
IIIF_ROTATION = "0"
IIIF_QUALITY = "color"
IIIF_FORMAT = "jpg"
MODEL_VERSION = "yolo26n.pt"

# On charge le modèle YOLO
model = YOLO(MODEL_VERSION)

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





# On lit le fichier ligne par ligne, et on utilise les fonctions au dessus
print("Chargement des liens...")
with open("dataset.txt", "r", encoding="utf-8") as dataset:
    for link in dataset:
        iiif_image_api_links.append(get_iiif_image_api_link(link, session))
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
        
        
        # On récupère les résultats du modèle
        results = model(im)
        r = results[0]
        
        
        # On crop les 2 meilleures détections de chaque image en faisant une requête
        # au serveur d'image IIIF

        print("Deux meilleures détections: ")
        best_detections = get_highest_confidence_stats(r.boxes)
        
        for best_detection in best_detections:
            get_best_detection_from_iiif(link, best_detection, r, session, "color", "0")
            get_best_detection_from_iiif(link, best_detection, r, session, "gray", "0")

    except Exception as err:  # noqa: BLE001
        print(err)


