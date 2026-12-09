# 📸 Photo Detect IA

IA qui analyse une photo et estime **quand** et **où** elle a été prise.

## Utilisation

### Sur Colab / Kaggle (PC faible → recommandé)
Ouvre `notebook/photo_detect_colab.ipynb` dans [Google Colab](https://colab.research.google.com) et exécute les cellules dans l'ordre.

### En local (Phase 1 uniquement, CPU suffit)
```bash
pip install pillow requests folium
python main.py photo.jpg --no-ai
```

### En local avec IA (GPU ou beaucoup de patience)
```bash
pip install -r requirements.txt
python main.py photo.jpg
```

### 🌐 Site vitrine (GitHub Pages)

Le site public du projet est servi depuis `site/index.html` :
https://nilshazouard-tech.github.io/IA-image-/
(à activer si besoin : `Settings` → `Pages` → `Deploy from branch` → `main` → `/site`)

### 🖥️ Interface web (recommandé)
```bash
pip install -r requirements.txt
python app.py
```
Puis ouvre http://127.0.0.1:7860 — glisse une photo, clique sur Analyser.
Sur Colab : `python app.py --share` génère un lien public `*.gradio.live`.

## Structure

| Fichier | Rôle |
|---|---|
| `main.py` | Orchestrateur : combine tous les signaux |
| `app.py` | 🖥️ Interface web (gradio) : glisser-déposer une photo → résultats + carte |
| `photo_detect/exif_reader.py` | Phase 1 : date + GPS depuis les métadonnées |
| `photo_detect/geocode.py` | Coordonnées → adresse + carte HTML |
| `photo_detect/content_analyzer.py` | Phase 2 : scène/saison/moment via CLIP |
| `photo_detect/geolocator.py` | Phase 3 : lieu depuis les pixels via GeoCLIP |

## Méthode

1. **EXIF d'abord** : si le GPS est présent, la position est exacte.
2. **Sinon GeoCLIP** : prédiction du lieu à partir des pixels seuls.
3. **CLIP** complète avec scène, saison et moment de la journée (aide à estimer la date quand l'EXIF est absent).
4. **Score de crédibilité** (0-100) : EXIF GPS ≈ 98/100 ; IA visuelle seule : selon la netteté de la prédiction ; **bonus de cohérence** quand plusieurs photos concordent (interface multi-photos jusqu'à 10 images).

## Entraînement (PC faible)

Ne jamais entraîner en local : utiliser Kaggle Notebooks (30 h/semaine gratuites, 2 GPU T4) pour le fine-tuning de GeoCLIP sur MP-16 / IM2GPS.

## ⚖️ Légal

Respecter la vie privée (RGPD) et les quotas de l'API Nominatim (1 requête/seconde max).
