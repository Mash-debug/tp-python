# Pipeline IIIF & Détection d'objets (YOLO)

Ce dépôt documente le pipeline Python mis en place pour collecter des images d'archives via le protocole **IIIF**, appliquer un modèle **YOLO** (`yolo26n.pt`) sur un corpus dédié au football, et organiser les sorties de traitement ainsi que les annotations manuelles.

---

## Prérequis et installation

1. Créer un environnement virtuel au préalable (voir à cette adresse : [Installing using pip and virtual environments](https://packaging.python.org/en/latest/guides/installing-using-pip-and-virtual-environments/)).
2. Installer toutes les dépendances avec cette commande :

```bash
pip install -r requirements.txt
```

---

## Processus de travail

- On sélectionne un corpus de 12 images, provenant du site gouvernemental [FranceArchives](https://francearchives.gouv.fr). Ce site gouvernemental recense des archives provenant de différents dépôts à travers la France. Nous avons effectué un mix comprenant des photographies issues des archives d'Outre-Mer, mais aussi des archives de la Ville de Marseille et des archives départementales de la Charente. Ces photographies ont été prises pendant des manifestations sportives entre 1947 et 1950. Les manifest IIIF de chacune de ces images peut être retrouvé dans le fichier `dataset.txt`
- Pour chaque image, on récupère le manifest JSON et on les met dans un fichier `.txt`.
  - On récupère le lien du serveur d’image associé de manière automatisée en lisant le fichier `.txt` ligne par ligne, en faisant la requête auprès du manifest et on extrait le lien du serveur d’image dans le JSON. On stocke ces liens dynamiquement dans un tableau.
- Une fois qu’on a tous les liens de tous les serveurs d’image, on peut commencer à travailler sur les images : rotation, taille, etc.
- On charge les images via le code Python en faisant une requête vers le serveur d’image, en formattant la donnée binaire dans un objet, et on applique le modèle YOLO dessus, image par image. 
- On cherche les 2 meilleures détections sur chaque image traitée.
- On crop les meilleures détections une à une en fonction de leurs coordonnées.
- On compare les détections et on voit si le modèle a bien traité l'information.

---

## Organisation des dossiers

- Les images avant-traitement du modèle se trouvent dans `corpus`
- Les images post-traitement du modèle YOLO nano se trouvent dans `treated-corpus`.
- Les images post-traitement du modèle YOLO small se trouvent dans `treated-corpus-yolo26s`.
- Les images annotées à la main se trouvent dans `annotated/img`.
- Les images détectées comme étant les meilleures détections sur chaque image du corpus se retrouvera dans un dossier nommé `best_detections`, avec comme nom de fichier : la classe, la qualité de l'image et un identifiant unique. 
- Les fonctions qui aident aux requêtes et au formattage se trouveront dans `helpers`

---

## Utilisation IA

- Certaines syntaxes/fonctions Python/mettre en place l’environnement.
- Chercher la propriété menant au lien d’Image API IIIF (nous avons cherché pdt 15mn sans succès, puis nous nous sommes aiguillés avec l’IA).
- Résolution d'un problème au niveau du crop des meilleures détections
- Formattage propre de ce `README.md`.