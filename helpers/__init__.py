import time
import uuid
from pathlib import Path

from PIL import Image


# Fonction qui permet d'extraire le lien qui mène au serveur d'image IIIF via le lien du manifest
def get_iiif_image_api_link(link, session):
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

# On récupère les deux meilleures détections d'une image
def get_highest_confidence_stats(boxes):
    sorted_boxes = sorted(boxes, key=lambda box: float(box.conf[0]), reverse=True)
    return sorted_boxes[:2]

def get_best_detection_from_iiif(link, best_detection, r, session, quality, rotation):

    cls_name = r.names[int(best_detection.cls[0])]
    conf = str(best_detection.conf[0])


    # Récupérer les coins de la boîte et convertir en entiers
    x1, y1, x2, y2 = best_detection.xyxy[0].tolist()
    x = int(x1)
    y = int(y1)
    w = int(x2 - x1)
    h = int(y2 - y1)

    region_str = f"{x},{y},{w},{h}"

    time.sleep(2)
    best_d_img = Image.open(
        session.get(
            set_iiif_params(
                link=link,
                region=region_str,
                size="max",
                rotation=rotation,
                quality=quality,
                format="jpg",
            ),
            stream=True,
        ).raw
    )
    print(f"Classe: {cls_name}\nCoordonnées: {region_str}\nScore de confiance: {conf}\nQualité: {quality}")
    
    chemin = Path(f"best_detections/{uuid.uuid4()}_{cls_name}_{quality}.jpg")
    chemin.parent.mkdir(parents=True, exist_ok=True)
    best_d_img.save(chemin)